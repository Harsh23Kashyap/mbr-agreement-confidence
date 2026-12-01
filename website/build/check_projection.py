"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

PKG = project_data.PKG
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def auc(points):
    return sum((x2 - x1) * (y1 + y2) / 2 for (x1, y1), (x2, y2) in zip(points, points[1:]))


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "evidence", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    records = project_data.load_records()
    if data["cases"] != project_data.project_cases(records):
        problems.append("cases differ from records.jsonl")
    for key, field in (("share", "share"), ("avg_logprob", "mbr_avg_logprob")):
        if data["roc"][key] != project_data.roc(records, field):
            problems.append(f"roc {key} differs from records.jsonl")
    summary = json.load(open(os.path.join(PKG, project_data.RUN, "summary.json")))
    for key, field in (("share", "auroc_share"), ("avg_logprob", "auroc_avg_logprob")):
        if abs(auc(data["roc"][key]) - summary[field]) > 1e-3:
            problems.append(f"area under the {key} curve does not match summary.json {field}")
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    if data["rerun_differs_task_ids"] != sorted(p + 11 for p in rerun["problems_with_outcome_flips"]):
        problems.append("rerun task ids differ from results/rerun.json")
    keys = {(c[0], c[1]) for c in data["cases"]}
    for name in ("saved_case", "compare_case"):
        if (data[name]["task_id"], data[name]["seed"]) not in keys:
            problems.append(f"{name} is not a record")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
