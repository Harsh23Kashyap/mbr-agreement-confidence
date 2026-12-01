"""Check a case card exported from the site against the saved records and claims.

Usage: python3 website/tools/check_export.py <export.json>   (run from the package folder)
Exit 0 when every field matches; exit 1 and print each mismatch otherwise.
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FIELDS = ["task_id", "seed", "share", "sample", "mbr_exec", "avg_logprob"]


def main(path):
    card = json.load(open(path))
    problems = []
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "cases", "source"):
        if key not in card:
            problems.append(f"missing {key}")
    if problems:
        return problems
    data_path = os.path.join(PKG, "website", "public", "data.json")
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("website/public/data.json does not match its own sha256")
    if card["data_sha256"] != data["data_sha256"]:
        problems.append("data_sha256 differs from website/public/data.json")
    if card["package_version"] != data["package_version"]:
        problems.append("package_version differs")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems += [f"unknown claim id {c}" for c in card["claim_ids"] if c not in claim_ids]
    if card["source"] != data["source"]:
        problems.append("source differs")
    records = {}
    with open(os.path.join(PKG, data["source"])) as f:
        for line in f:
            r = json.loads(line)
            records[(r["task_id"], r["seed"])] = r
    if not 1 <= len(card["cases"]) <= 2:
        problems.append("a card holds one or two cases")
    for case in card["cases"]:
        r = records.get((case.get("task_id"), case.get("seed")))
        if r is None:
            problems.append(f"no record for task {case.get('task_id')} seed {case.get('seed')}")
            continue
        want = {"task_id": r["task_id"], "seed": r["seed"], "share": round(r["share"], 4), "sample": round(r["sample"], 4),
                "mbr_exec": int(r["mbr_exec"]), "avg_logprob": round(r["mbr_avg_logprob"], 4)}
        for k in FIELDS:
            if case.get(k) != want[k]:
                problems.append(f"task {r['task_id']} seed {r['seed']} {k}: card {case.get(k)} record {want[k]}")
    return problems


if __name__ == "__main__":
    found = main(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
