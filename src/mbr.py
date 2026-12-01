"""Re-execution and selection for the MBR-EXEC MBPP result, written fresh from the paper and the MIT reference code.

Release pickles are never unpickled with the full unpickler. The executor runs each generated program in a
subprocess under macOS sandbox-exec (network denied, writes limited to a temp dir) with a stripped environment.
"""
import collections
import json
import math
import os
import pickle
import pickletools
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

N_SEEDS, N_PER_SEED, N_TEST = 25, 5, 500
TIMEOUT = 10
SANDBOX = ("(version 1)(allow default)(deny network*)(deny file-write*)"
           "(allow file-write* (subpath \"{tmp}\") (literal \"/dev/null\"))")

# Child harness: run the program, call the first assertion's left side, print a tagged JSON form of the value.
FIRST_CALL_HARNESS = r'''
import json, sys
def enc(v, d=0):
    if d > 50: raise TypeError("deep")
    if v is None or isinstance(v, (bool, int, str)): return ["a", v] if not isinstance(v, int) or isinstance(v, bool) or abs(v) < 2**53 else ["big", str(v)]
    if isinstance(v, float): return ["f", repr(v)]
    if isinstance(v, (list, tuple, set, frozenset)): return [type(v).__name__, [enc(x, d + 1) for x in v]]
    if isinstance(v, dict): return ["dict", [[enc(k, d + 1), enc(x, d + 1)] for k, x in v.items()]]
    return ["repr", type(v).__name__, repr(v)]
exec(compile(open(sys.argv[1]).read(), "prog", "exec"), globals())
result = eval(open(sys.argv[2]).read())
with open(sys.argv[3], "w") as f:
    json.dump(enc(result), f)
'''


def decode(v):
    """Rebuild a value from the child's tagged JSON so that equality follows Python ==, as in the reference code."""
    tag = v[0]
    if tag == "a":
        return v[1]
    if tag == "big":
        return int(v[1])
    if tag == "f":
        return float(v[1])
    if tag in ("list", "tuple", "set", "frozenset"):
        items = [decode(x) for x in v[1]]
        try:
            return {"list": list, "tuple": tuple, "set": set, "frozenset": frozenset}[tag](items)
        except TypeError:
            return ("unhashable", tag, repr(items))
    if tag == "dict":
        try:
            return {decode(k): decode(x) for k, x in v[1]}
        except TypeError:
            return ("unhashable", "dict", repr(v[1]))
    return ("repr", v[1], v[2])


class _NoGlobals(pickle.Unpickler):
    def find_class(self, module, name):
        raise pickle.UnpicklingError(f"refused global {module}.{name}")


def safe_load_pickle(path):
    """Load a release pickle only if it holds builtin containers and scalars; any class reference is refused."""
    with open(path, "rb") as f:
        return _NoGlobals(f).load()


def end_template(configs_pkl):
    """Read the end_template string from configs.pkl by walking opcodes; nothing is constructed."""
    strings = [arg for op, arg, _ in pickletools.genops(open(configs_pkl, "rb").read()) if isinstance(arg, str)]
    return strings[strings.index("end_template") + 1]


def load_mbpp(path):
    rows = sorted((json.loads(x) for x in open(path)), key=lambda r: r["task_id"])
    assert [r["task_id"] for r in rows] == list(range(1, len(rows) + 1))
    return rows[10:510]


def first_call(assertion):
    return re.match(r"assert (.+)==.+", assertion).group(1)


def pool_keys():
    """Candidate keys in the reference code's order: glob paths sorted as strings, then sample index."""
    seeds = sorted(f"seed-{s}" for s in range(N_SEEDS))
    return [(int(s.split("-")[1]), j) for s in seeds for j in range(N_PER_SEED)]


def logprob_stats(item, stop):
    pos = None
    seq = ""
    for i, tok in enumerate(item["tokens"]):
        seq += tok
        if item["trg_prediction"] in seq and stop in seq:
            pos = i + 1
            break
    lps = [x for x in (item["logprobs"][:pos] if pos is not None else item["logprobs"]) if x < 0]
    if not lps:
        return 0.0, 0.0
    return sum(lps) / len(lps), sum(lps)


def load_pool(release_dir, problems):
    """pool[(seed, j)][i] = {'code', 'avg_logprob', 'sum_logprob'} for test problem index i in `problems`."""
    want = set(problems)
    pool = {}
    for seed, j in pool_keys():
        folder = os.path.join(release_dir, f"seed-{seed}", "3-shot", "sample-0.3")
        stop = end_template(os.path.join(folder, "configs.pkl")) if os.path.exists(os.path.join(folder, "configs.pkl")) else "</code>"
        rows = {}
        with open(os.path.join(folder, f"test-{j}.jsonl")) as f:
            for i, line in enumerate(f):
                if i in want:
                    item = json.loads(line)
                    try:
                        avg, tot = logprob_stats(item, stop)
                    except (KeyError, TypeError):
                        avg = tot = 0.0
                    rows[i] = {"code": item["trg_prediction"], "avg_logprob": avg, "sum_logprob": tot}
        pool[seed, j] = rows
    return pool


def _run(args, tmp, timeout):
    env = {"PATH": "/usr/bin:/bin", "HOME": tmp, "TMPDIR": tmp, "PYTHONDONTWRITEBYTECODE": "1"}
    cmd = ["/usr/bin/sandbox-exec", "-p", SANDBOX.format(tmp=os.path.realpath(tmp)), sys.executable, "-I", *args]
    try:
        p = subprocess.run(cmd, cwd=tmp, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=timeout, start_new_session=True)
        return p.returncode
    except subprocess.TimeoutExpired:
        return "timeout"


def execute_candidate(code, problem, timeout=TIMEOUT):
    """Return (first_status, first_value, passed). first_status 0 means the first-input call returned."""
    with tempfile.TemporaryDirectory() as tmp:
        prog, call, out, harness = (os.path.join(tmp, n) for n in ("prog.py", "call.txt", "out.json", "h.py"))
        open(prog, "w").write(code)
        open(call, "w").write(first_call(problem["test_list"][0]))
        open(harness, "w").write(FIRST_CALL_HARNESS)
        status = _run([harness, prog, call, out], tmp, timeout)
        value = None
        if status == 0:
            try:
                value = decode(json.load(open(out)))
            except (OSError, ValueError, TypeError, IndexError, RecursionError):
                status, value = "unreadable", None
        full = os.path.join(tmp, "full.py")
        with open(full, "w") as f:
            print(code, file=f)
            print(problem.get("test_setup_code", ""), file=f)
            for case in problem["test_list"]:
                print(case, file=f)
        passed = _run([full], tmp, timeout) == 0
    return status, value, passed


def execute_pool(pool, mbpp, workers=8, timeout=TIMEOUT, progress=None):
    """Execute each distinct (problem, program) once. Returns {(i, code): (status, value, passed)}."""
    jobs = sorted({(i, row["code"]) for rows in pool.values() for i, row in rows.items()})
    results = {}

    def work(job):
        i, code = job
        return job, execute_candidate(code, mbpp[i], timeout)

    with ThreadPoolExecutor(workers) as ex:
        for n, (job, res) in enumerate(ex.map(work, jobs), 1):
            results[job] = res
            if progress and n % 500 == 0:
                progress(n, len(jobs))
    return results


def matches(a, b):
    """Loss 0 between two candidates: both returned on the first input and the values are equal."""
    if a[0] != 0 or b[0] != 0:
        return 0
    try:
        return int(bool(a[1] == b[1]))
    except Exception:
        return 0


def select(ids, rows_by_id, exec_of, criterion):
    """Pick one candidate key among `ids` for one problem."""
    if criterion == "ml":
        return max(ids, key=lambda k: rows_by_id[k]["sum_logprob"])
    if criterion == "mall":
        return max(ids, key=lambda k: rows_by_id[k]["avg_logprob"])
    if criterion == "mbr_exec":
        ex = {k: exec_of(rows_by_id[k]["code"]) for k in ids}
        return max(ids, key=lambda k: (sum(matches(ex[k], ex[g]) for g in ids), rows_by_id[k]["sum_logprob"]))
    raise ValueError(criterion)


def class_share(chosen, ids, rows_by_id, exec_of):
    """Fraction of the candidates whose first-input output equals the chosen one's (the agreement signal)."""
    ex = {k: exec_of(rows_by_id[k]["code"]) for k in ids}
    return sum(matches(ex[chosen], ex[g]) for g in ids) / len(ids)


def draw(seed, n=25):
    random.seed(seed)
    return random.sample(pool_keys(), n)


def evaluate(pool, results, problems, seeds=range(5), n=25):
    """Per-seed, per-problem records for every method."""
    out = []
    for seed in seeds:
        ids = draw(seed, n)
        for i in problems:
            rows = {k: pool[k][i] for k in ids}
            exec_of = lambda code, i=i: results[i, code]
            rec = {"seed": seed, "problem": i, "task_id": i + 11,
                   "sample": sum(results[i, rows[k]["code"]][2] for k in ids) / len(ids)}
            for crit in ("ml", "mall", "mbr_exec"):
                k = select(ids, rows, exec_of, crit)
                rec[crit] = int(results[i, rows[k]["code"]][2])
                if crit == "mbr_exec":
                    rec["share"] = class_share(k, ids, rows, exec_of)
                    rec["mbr_avg_logprob"] = rows[k]["avg_logprob"]
                    rec["mbr_sum_logprob"] = rows[k]["sum_logprob"]
            out.append(rec)
    return out


def auroc(scores, labels):
    """Mann-Whitney AUROC with ties counted as one half; None if a class is empty."""
    pos = [s for s, y in zip(scores, labels) if y]
    neg = [s for s, y in zip(scores, labels) if not y]
    if not pos or not neg:
        return None
    ranked = sorted((s, y) for s, y in zip(scores, labels))
    rank_sum, idx = 0.0, 0
    while idx < len(ranked):
        end = idx
        while end + 1 < len(ranked) and ranked[end + 1][0] == ranked[idx][0]:
            end += 1
        avg_rank = (idx + end) / 2 + 1
        rank_sum += avg_rank * sum(1 for t in range(idx, end + 1) if ranked[t][1])
        idx = end + 1
    return (rank_sum - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def summarize(records):
    by_seed = collections.defaultdict(list)
    for r in records:
        by_seed[r["seed"]].append(r)
    acc = {m: [100 * sum(r[m] for r in rs) / len(rs) for rs in by_seed.values()] for m in ("sample", "ml", "mall", "mbr_exec")}
    mean = {m: sum(v) / len(v) for m, v in acc.items()}
    sd = {m: math.sqrt(sum((x - mean[m]) ** 2 for x in v) / max(1, len(v) - 1)) for m, v in acc.items()}
    return {"n_problems": len(next(iter(by_seed.values()))), "n_seeds": len(by_seed), "mean": mean, "sd_over_seeds": sd}
