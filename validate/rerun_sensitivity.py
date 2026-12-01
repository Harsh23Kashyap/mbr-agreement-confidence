"""PROTOCOL.md rerun tolerance: repeat the primary analysis on both runs with the outcome-flip problems removed.

Usage: rerun_sensitivity.py <run_dir> <rerun_dir> <rerun_json> <out_json>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402  (this validator, not producer code)


def analyse(run_dir, drop):
    with open(os.path.join(run_dir, "records.jsonl")) as f:
        recs = [r for r in map(json.loads, f) if r["problem"] not in drop]
    a, b = v.endpoint(recs)
    ci, kept, share_ci = v.bootstrap(recs)
    return {"records": len(recs), "problems": len({r["problem"] for r in recs}), "auroc_share": a, "auroc_avg_logprob": b,
            "diff": a - b, "ci95": ci, "boot_kept": kept, "verdict": v.decide(*ci),
            "mechanism_share_auroc_ci95": share_ci, "mechanism_pass": share_ci[0] > 0.5}


def main(run_dir, rerun_dir, rerun_json, out_json):
    with open(rerun_json) as f:
        drop = set(json.load(f)["problems_with_outcome_flips"])
    first, second = analyse(run_dir, drop), analyse(rerun_dir, drop)
    same = all(abs(first[k] - second[k]) <= v.TOL for k in ("auroc_share", "auroc_avg_logprob", "diff")) and \
        all(abs(x - y) <= v.TOL for k in ("ci95", "mechanism_share_auroc_ci95") for x, y in zip(first[k], second[k]))
    out = {"label": "rerun sensitivity, outcome-flip problems removed", "removed_problems": sorted(drop),
           "run": first, "rerun": second, "matched_within_1e-9": same}
    with os.fdopen(os.open(out_json, os.O_WRONLY | os.O_CREAT | os.O_EXCL), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"matched": same, "run": [first["diff"], first["ci95"]], "rerun": [second["diff"], second["ci95"]]}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
