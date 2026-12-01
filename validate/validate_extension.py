"""Independent validator for one extension run directory.

Written from PROTOCOL.md and the raw run outputs only; it imports nothing from src/ or scripts/.
Recomputes the primary endpoint (AUROC of agreement share minus AUROC of mean log probability, problem-level
cluster bootstrap), the mechanism check, every per-method accuracy count, and checks record identities,
cohort membership, ordering and the seal hashes. Planted corruptions must each be rejected.

Usage: validate_extension.py <run_dir> <out_json>
"""
import copy
import hashlib
import json
import math
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COHORT = list(range(50, 500))       # PROTOCOL.md, Evaluation cohort
SEEDS = list(range(5))              # PROTOCOL.md, Methods
N_CAND = 25
BOOT, BOOT_SEED, MARGIN = 2000, 20261201, 0.06
METHODS = ("sample", "ml", "mall", "mbr_exec")
TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def auc(scores, labels):
    """Mann-Whitney AUROC: P(score_pos > score_neg) + 0.5 P(equal). Counted by grouping equal scores."""
    groups = {}
    for s, y in zip(scores, labels):
        g = groups.setdefault(s, [0, 0])
        g[1 if y else 0] += 1
    n_pos = sum(g[1] for g in groups.values())
    n_neg = sum(g[0] for g in groups.values())
    if n_pos == 0 or n_neg == 0:
        return None
    wins, neg_below = 0.0, 0
    for s in sorted(groups):
        neg, pos = groups[s]
        wins += pos * (neg_below + 0.5 * neg)
        neg_below += neg
    return wins / (n_pos * n_neg)


def endpoint(recs):
    y = [r["mbr_exec"] for r in recs]
    a = auc([r["share"] for r in recs], y)
    b = auc([r["mbr_avg_logprob"] for r in recs], y)
    return a, b


def bootstrap(recs):
    by_p = {}
    for r in recs:
        by_p.setdefault(r["problem"], []).append(r)
    keys = sorted(by_p)
    rng = random.Random(BOOT_SEED)
    diffs, shares = [], []
    for _ in range(BOOT):
        picked = [rng.choice(keys) for _ in keys]
        sample = [r for k in picked for r in by_p[k]]
        a, b = endpoint(sample)
        if a is not None and b is not None:
            diffs.append(a - b)
            shares.append(a)
    diffs.sort()
    shares.sort()
    pct = lambda v, p: v[min(len(v) - 1, int(p * len(v)))]
    return [pct(diffs, 0.025), pct(diffs, 0.975)], len(diffs), [pct(shares, 0.025), pct(shares, 0.975)]


def decide(lo, hi):
    if lo > 0:
        return "supported"
    if hi < 0:
        return "refuted"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie"
    return "inconclusive"


def close(a, b):
    return a is not None and b is not None and abs(a - b) <= TOL


def check_all(recs, summary, run_bootstrap=True):
    checks = []
    add = lambda name, ok, detail="": checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # Identities, membership and order
    want_keys = [(s, p) for s in SEEDS for p in COHORT]
    got_keys = [(r.get("seed"), r.get("problem")) for r in recs]
    add("record count is 450 problems by 5 draws", len(recs) == len(want_keys), f"{len(recs)} of {len(want_keys)}")
    add("cohort membership equals test indices 50 to 499 for every draw", sorted(got_keys) == sorted(want_keys),
        f"{len(set(got_keys) ^ set(want_keys))} keys differ")
    add("no development index 0 to 49 in the records", all(r.get("problem", -1) >= 50 for r in recs))
    add("records in seed-major, problem-ascending order", got_keys == want_keys)
    add("task_id equals problem index plus 11", all(r.get("task_id") == r.get("problem", 0) + 11 for r in recs))
    bin_ok = all(r.get(m) in (0, 1) for r in recs for m in ("ml", "mall", "mbr_exec"))
    add("ml, mall, mbr_exec labels are 0 or 1", bin_ok)
    grid = lambda v: isinstance(v, (int, float)) and 0 <= v <= 1 and abs(v * N_CAND - round(v * N_CAND)) < 1e-9
    add("sample accuracy is a multiple of 1/25 in [0, 1]", all(grid(r.get("sample")) for r in recs))
    add("agreement share is a multiple of 1/25 in [0, 1]", all(grid(r.get("share")) for r in recs))
    # A winner whose first-input run raised or timed out matches no candidate, itself included, so share 0
    # is possible; it can only happen when that winner fails, and then no candidate can have passed.
    zero = [r for r in recs if r["share"] == 0]
    add("share 0 only with a failing winner and 0 of 25 passing",
        all(r["mbr_exec"] == 0 and r["sample"] == 0 for r in zero),
        f"{len(zero)} of {len(recs)} records have share 0, on {len({r['problem'] for r in zero})} problems")
    add("all 25 pass implies every selector passes",
        all(r["ml"] == r["mall"] == r["mbr_exec"] == 1 for r in recs if r["sample"] == 1.0))
    add("none of 25 pass implies every selector fails",
        all(r["ml"] == r["mall"] == r["mbr_exec"] == 0 for r in recs if r["sample"] == 0.0))
    add("winner log probabilities are finite and not positive, sum at or below mean",
        all(math.isfinite(r["mbr_avg_logprob"]) and r["mbr_avg_logprob"] <= 0 and r["mbr_sum_logprob"] <= r["mbr_avg_logprob"] + 1e-12
            for r in recs))

    # Every reported count
    n_prob = len({r["problem"] for r in recs})
    add("n_problems", summary.get("n_problems") == n_prob, f"{n_prob} vs {summary.get('n_problems')}")
    add("n_seeds", summary.get("n_seeds") == len({r["seed"] for r in recs}))
    for m in METHODS:
        per_seed = []
        for s in SEEDS:
            rs = [r[m] for r in recs if r["seed"] == s]
            per_seed.append(100 * sum(rs) / len(rs) if rs else float("nan"))
        mean = sum(per_seed) / len(per_seed)
        sd = math.sqrt(sum((x - mean) ** 2 for x in per_seed) / (len(per_seed) - 1))
        add(f"mean accuracy {m}", close(mean, summary["mean"][m]), f"{mean} vs {summary['mean'][m]}")
        add(f"sd over draws {m}", close(sd, summary["sd_over_seeds"][m]), f"{sd} vs {summary['sd_over_seeds'][m]}")

    # Primary endpoint
    a, b = endpoint(recs)
    recomputed = {"auroc_share": a, "auroc_avg_logprob": b, "primary_endpoint": None if a is None or b is None else a - b}
    add("AUROC agreement share", close(a, summary.get("auroc_share")), f"{a} vs {summary.get('auroc_share')}")
    add("AUROC mean log probability", close(b, summary.get("auroc_avg_logprob")), f"{b} vs {summary.get('auroc_avg_logprob')}")
    add("primary endpoint difference", close(recomputed["primary_endpoint"], summary.get("diff")),
        f"{recomputed['primary_endpoint']} vs {summary.get('diff')}")
    if run_bootstrap:
        ci, kept, share_ci = bootstrap(recs)
        recomputed.update({"ci95": ci, "boot_kept": kept, "mechanism_share_auroc_ci95": share_ci,
                           "verdict": decide(*ci), "mechanism_pass": share_ci[0] > 0.5})
        add("bootstrap 95% interval", all(close(x, y) for x, y in zip(ci, summary.get("ci95", []))), f"{ci} vs {summary.get('ci95')}")
        add("bootstrap resamples kept", kept == summary.get("boot_kept") == BOOT, f"{kept}")
        add("mechanism interval", all(close(x, y) for x, y in zip(share_ci, summary.get("mechanism_share_auroc_ci95", []))))
        add("verdict follows the decision rule", recomputed["verdict"] == summary.get("verdict"), recomputed["verdict"])
        add("mechanism verdict", recomputed["mechanism_pass"] == summary.get("mechanism_pass"))
    add("margin is the sealed 0.06", summary.get("margin") == MARGIN)
    return checks, recomputed


def corruptions(recs):
    """Each returns a corrupted copy of the records; the validator must reject every one."""
    def reorder(r):
        r = copy.deepcopy(r); r[0], r[1] = r[1], r[0]; return r

    def score_change(r):
        r = copy.deepcopy(r)
        i = next(k for k, x in enumerate(r) if x["mbr_exec"] == 0 and x["share"] < 1.0)
        r[i]["share"] = 1.0
        return r

    def swap_scores(r):
        r = copy.deepcopy(r)
        i = next(k for k, x in enumerate(r) if x["mbr_exec"] == 1)
        j = next(k for k, x in enumerate(r) if x["mbr_exec"] == 0 and x["mbr_avg_logprob"] != r[i]["mbr_avg_logprob"])
        r[i]["mbr_avg_logprob"], r[j]["mbr_avg_logprob"] = r[j]["mbr_avg_logprob"], r[i]["mbr_avg_logprob"]
        return r

    def membership(r):
        r = copy.deepcopy(r)
        for x in r:
            if x["problem"] == 499:
                x["problem"], x["task_id"] = 10, 21
        return r

    def drop_problem(r):
        return [x for x in copy.deepcopy(r) if x["problem"] != 250]

    def label_flip(r):
        r = copy.deepcopy(r)
        i = next(k for k, x in enumerate(r) if 0 < x["sample"] < 1)
        r[i]["mbr_exec"] = 1 - r[i]["mbr_exec"]
        return r

    return [("reorder two records", reorder), ("score change: one failing winner's share set to 1.0", score_change),
            ("swap log probabilities of a passing and a failing record", swap_scores),
            ("membership change: problem 499 relabelled as development problem 10", membership),
            ("membership change: drop problem 250", drop_problem), ("label flip on one mbr_exec label", label_flip)]


def main(run_dir, out_json):
    rec_path = os.path.join(run_dir, "records.jsonl")
    sum_path = os.path.join(run_dir, "summary.json")
    with open(rec_path) as f:
        recs = [json.loads(line) for line in f if line.strip()]
    with open(sum_path) as f:
        summary = json.load(f)
    checks, recomputed = check_all(recs, summary)

    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)["files"]
    bad = [p for p, h in seal.items() if sha256(os.path.join(PKG, p)) != h]
    checks.append({"name": "seal hashes match results/freeze.json", "ok": not bad,
                   "detail": f"{len(seal) - len(bad)} of {len(seal)} match" + (f"; differ: {bad}" if bad else "")})

    ctests = []
    for name, fn in corruptions(recs):
        # The bootstrap is skipped for corrupted copies: any point-estimate or identity failure already rejects.
        c, _ = check_all(fn(recs), summary, run_bootstrap=False)
        failed = [x["name"] for x in c if not x["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    rel = lambda p: os.path.relpath(p, PKG)
    out = {"validator": "validate/validate_extension.py",
           "inputs": {rel(rec_path): sha256(rec_path), rel(sum_path): sha256(sum_path)},
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests),
           "checks": checks, "corruption_tests": ctests, "recomputed": recomputed}
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    with os.fdopen(os.open(out_json, flags), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "checks_ok": sum(c["ok"] for c in checks), "checks": len(checks),
                      "rejected": sum(t["rejected"] for t in ctests), "corruptions": len(ctests)}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
