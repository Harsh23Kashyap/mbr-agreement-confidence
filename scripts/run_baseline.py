"""Development-slice baseline: re-execute released MBPP samples, check against the released pass labels, score methods.

Usage: run_baseline.py <data_dir> <out_dir> [n_problems]
Uses test problems 0..n-1 (task_id 11..10+n) only. Refuses to write into an existing out_dir.
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import mbr  # noqa: E402
from prt import integrity  # noqa: E402


def released_pass(release_dir, problems):
    """{(seed, j, i): bool or None} from execfullpass.pkl, loaded with class references refused."""
    out = {}
    for seed, j in mbr.pool_keys():
        path = os.path.join(release_dir, f"seed-{seed}", "3-shot", "sample-0.3", f"test-{j}.execfullpass.pkl")
        try:
            data = mbr.safe_load_pickle(path)
        except Exception:
            data = None
        for i in problems:
            out[seed, j, i] = None if data is None else all(x[1] is True for x in data[i])
    return out


def main(data_dir, out_dir, n):
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    problems = list(range(n))
    release = os.path.join(data_dir, "release")
    mbpp = mbr.load_mbpp(os.path.join(data_dir, "mbpp.jsonl"))
    t0 = time.time()
    pool = mbr.load_pool(release, problems)
    log = lambda k, tot: integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"done": k, "of": tot, "s": round(time.time() - t0, 1)})
    results = mbr.execute_pool(pool, mbpp, workers=int(os.environ.get("WORKERS", "8")), progress=log)
    exec_s = time.time() - t0
    with integrity.open_new(os.path.join(out_dir, "exec.jsonl")) as f:
        for (i, code), (st, val, ok) in sorted(results.items()):
            f.write(json.dumps({"problem": i, "code": code, "status": st, "value": repr(val), "passed": ok}) + "\n")
    rel = released_pass(release, problems)
    agree = disagree = missing = 0
    diffs = []
    for (seed, j, i), lab in rel.items():
        ours = results[i, pool[seed, j][i]["code"]][2]
        if lab is None:
            missing += 1
        elif lab == ours:
            agree += 1
        else:
            disagree += 1
            diffs.append({"seed": seed, "j": j, "problem": i, "released": lab, "ours": ours})
    records = mbr.evaluate(pool, results, problems)
    with integrity.open_new(os.path.join(out_dir, "records.jsonl")) as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    summary = mbr.summarize(records)
    summary.update({"problems": [problems[0], problems[-1]], "distinct_programs_executed": len(results),
                    "exec_seconds": round(exec_s, 1), "python": sys.version.split()[0],
                    "fidelity": {"candidates_compared": agree + disagree, "agree": agree, "disagree": disagree,
                                 "released_unreadable": missing}})
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    with integrity.open_new(os.path.join(out_dir, "fidelity-diffs.json")) as f:
        json.dump(diffs, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 50)
