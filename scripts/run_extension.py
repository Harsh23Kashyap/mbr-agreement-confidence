"""Sealed extension run: agreement share vs mean log probability as a confidence for the MBR-EXEC winner.

Usage: run_extension.py <data_dir> <out_dir>
Evaluation cohort is fixed in PROTOCOL.md (test index 50 to 499). Refuses to start if the seal is broken
or out_dir exists.
"""
import json
import os
import random
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import mbr  # noqa: E402
from prt import integrity  # noqa: E402

COHORT = list(range(50, 500))
BOOT, BOOT_SEED, MARGIN = 2000, 20261201, 0.06


def auroc_pair(records):
    labels = [r["mbr_exec"] for r in records]
    return (mbr.auroc([r["share"] for r in records], labels),
            mbr.auroc([r["mbr_avg_logprob"] for r in records], labels))


def cluster_bootstrap(records, n=BOOT, seed=BOOT_SEED):
    """Resample problems with replacement; all 5 draws of a problem move together.

    Returns the 95% interval of the AUROC difference, its count, and the 95% interval of the share AUROC alone.
    """
    by_p = {}
    for r in records:
        by_p.setdefault(r["problem"], []).append(r)
    keys = sorted(by_p)
    rng = random.Random(seed)
    diffs, shares = [], []
    for _ in range(n):
        sample = [r for k in (rng.choice(keys) for _ in keys) for r in by_p[k]]
        a, b = auroc_pair(sample)
        if a is not None and b is not None:
            diffs.append(a - b)
            shares.append(a)
    diffs.sort()
    shares.sort()
    q = lambda v, p: v[min(len(v) - 1, int(p * len(v)))]
    return q(diffs, 0.025), q(diffs, 0.975), len(diffs), (q(shares, 0.025), q(shares, 0.975))


def verdict(lo, hi, margin=MARGIN):
    if lo > 0:
        return "supported"
    if hi < 0:
        return "refuted"
    if lo >= -margin and hi <= margin:
        return "tie"
    return "inconclusive"


def main(data_dir, out_dir):
    broken = integrity.check_seal(PKG)
    if broken:
        sys.exit(f"seal check failed: {broken}")
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    release = os.path.join(data_dir, "release")
    mbpp = mbr.load_mbpp(os.path.join(data_dir, "mbpp.jsonl"))
    t0 = time.time()
    pool = mbr.load_pool(release, COHORT)
    log = lambda k, tot: integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"done": k, "of": tot, "s": round(time.time() - t0, 1)})
    results = mbr.execute_pool(pool, mbpp, workers=int(os.environ.get("WORKERS", "8")), progress=log)
    records = mbr.evaluate(pool, results, COHORT)
    with integrity.open_new(os.path.join(out_dir, "records.jsonl")) as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    a_share, a_lp = auroc_pair(records)
    lo, hi, kept, share_ci = cluster_bootstrap(records)
    summary = mbr.summarize(records)
    summary.update({"auroc_share": a_share, "auroc_avg_logprob": a_lp, "diff": a_share - a_lp,
                    "ci95": [lo, hi], "boot_kept": kept, "margin": MARGIN, "verdict": verdict(lo, hi),
                    "mechanism_share_auroc_ci95": list(share_ci), "mechanism_pass": share_ci[0] > 0.5,
                    "distinct_programs_executed": len(results), "seconds": round(time.time() - t0, 1)})
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
