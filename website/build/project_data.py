"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/extension-run1"
SAVED_CASE = {"task_id": 260, "seed": 2}
COMPARE_CASE = {"task_id": 62, "seed": 0}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_records():
    with open(os.path.join(PKG, RUN, "records.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def project_cases(records):
    """One row per record: task id, draw (seed), agreement share, single-sample accuracy, winner pass, winner mean log probability."""
    rows = [[r["task_id"], r["seed"], round(r["share"], 4), round(r["sample"], 4), int(r["mbr_exec"]), round(r["mbr_avg_logprob"], 4)] for r in records]
    return sorted(rows, key=lambda x: (x[0], x[1]))


def roc(records, key):
    """ROC points for predicting a passing winner from one score; tied scores move as one step."""
    pos = sum(1 for r in records if r["mbr_exec"] == 1)
    neg = len(records) - pos
    by_score = {}
    for r in records:
        tp_fp = by_score.setdefault(r[key], [0, 0])
        tp_fp[0 if r["mbr_exec"] == 1 else 1] += 1
    points, tp, fp = [[0.0, 0.0]], 0, 0
    for score in sorted(by_score, reverse=True):
        tp += by_score[score][0]
        fp += by_score[score][1]
        points.append([round(fp / neg, 4), round(tp / pos, 4)])
    return points


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    records = load_records()
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "evidence", "display_values")} for c in claims],
        "source": RUN + "/records.jsonl",
        "case_fields": ["task_id", "seed", "share", "sample", "mbr_exec", "avg_logprob"],
        "cases": project_cases(records),
        "rerun_differs_task_ids": sorted(p + 11 for p in rerun["problems_with_outcome_flips"]),
        "roc": {"share": roc(records, "share"), "avg_logprob": roc(records, "mbr_avg_logprob")},
        "saved_case": SAVED_CASE,
        "compare_case": COMPARE_CASE,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
