"""Compare the clean rerun with the first extension run under the PROTOCOL.md rerun tolerance.

Exact: every pass label (sample, ml, mall, mbr_exec), every agreement share, the winner's log probabilities,
the record keys and the program count. Within 1e-9: accuracies, AUROC values, the difference and both intervals.
Excluded: wall-clock seconds. Imports nothing from src/ or scripts/.

Usage: compare_rerun.py <run_dir> <rerun_dir> <out_json> <command used for the rerun>
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXACT_RECORD = ("task_id", "sample", "ml", "mall", "mbr_exec", "share", "mbr_avg_logprob", "mbr_sum_logprob")
TOL = 1e-9


def load(d):
    with open(os.path.join(d, "records.jsonl")) as f:
        recs = {(r["seed"], r["problem"]): r for r in map(json.loads, f) if r}
    with open(os.path.join(d, "summary.json")) as f:
        return recs, json.load(f)


def flat(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from flat(v, f"{prefix}{k}.")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from flat(v, f"{prefix}{i}.")
    else:
        yield prefix.rstrip("."), obj


def main(run_dir, rerun_dir, out_json, command):
    a_recs, a_sum = load(run_dir)
    b_recs, b_sum = load(rerun_dir)
    diffs = []
    for key in sorted(set(a_recs) | set(b_recs)):
        if key not in a_recs or key not in b_recs:
            diffs.append({"field": f"records[{key}]", "run": key in a_recs, "rerun": key in b_recs})
            continue
        for f in EXACT_RECORD:
            if a_recs[key][f] != b_recs[key][f]:
                diffs.append({"field": f"records[seed={key[0]},problem={key[1]}].{f}", "run": a_recs[key][f], "rerun": b_recs[key][f]})
    fa, fb = dict(flat(a_sum)), dict(flat(b_sum))
    compared_summary = []
    for k in sorted(set(fa) | set(fb)):
        if k == "seconds":
            continue
        compared_summary.append(k)
        va, vb = fa.get(k), fb.get(k)
        if isinstance(va, float) or isinstance(vb, float):
            ok = isinstance(va, (int, float)) and isinstance(vb, (int, float)) and abs(va - vb) <= TOL
        else:
            ok = va == vb
        if not ok:
            diffs.append({"field": f"summary.{k}", "run": va, "rerun": vb})
    flipped = sorted({int(d["field"].split("problem=")[1].split("]")[0]) for d in diffs if "problem=" in d["field"]})
    rel = lambda p: os.path.relpath(p, PKG)
    out = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from environment/uv.lock, no rebuild); python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory so no existing .pyc was read, "
                          "PYTHONNOUSERSITE=1; new output directory; the run keeps no execution cache between runs",
           "commands": [command],
           "run": rel(run_dir), "rerun": rel(rerun_dir),
           "compared": [f"records.jsonl[{len(a_recs)} records].{f}" for f in EXACT_RECORD] + [f"summary.{k}" for k in compared_summary],
           "excluded_fields": ["summary.seconds", "progress.jsonl timings"],
           "tolerances": {"records.*": "exact", "summary integer and string fields": "exact", "summary float fields": TOL},
           "matched": not diffs, "differences": diffs, "problems_with_outcome_flips": flipped}
    with os.fdopen(os.open(out_json, os.O_WRONLY | os.O_CREAT | os.O_EXCL), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"matched": out["matched"], "differences": len(diffs), "records": len(a_recs), "summary_fields": len(compared_summary)}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
