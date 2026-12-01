import os
import pickle
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import mbr  # noqa: E402
import run_extension  # noqa: E402

PROBLEM = {"test_list": ["assert add(1, 2) == 3", "assert add(0, 0) == 0", "assert add(-1, 1) == 0"],
           "test_setup_code": ""}


def test_matches_requires_both_ran_and_equal():
    assert mbr.matches((0, 3, True), (0, 3, False)) == 1
    assert mbr.matches((0, 3, True), (0, 4, True)) == 0
    assert mbr.matches((1, None, False), (1, None, False)) == 0


def test_mbr_exec_picks_majority_then_logprob():
    rows = {"a": {"code": "a", "sum_logprob": -1.0, "avg_logprob": -0.1},
            "b": {"code": "b", "sum_logprob": -5.0, "avg_logprob": -0.5},
            "c": {"code": "c", "sum_logprob": -3.0, "avg_logprob": -0.3}}
    ex = {"a": (0, 1, False), "b": (0, 2, True), "c": (0, 2, True)}
    assert mbr.select(list(rows), rows, ex.get, "mbr_exec") == "c"
    assert mbr.select(list(rows), rows, ex.get, "ml") == "a"
    assert mbr.class_share("c", list(rows), rows, ex.get) == pytest.approx(2 / 3)


def test_auroc_known_values():
    assert mbr.auroc([0.9, 0.8, 0.1], [1, 1, 0]) == 1.0
    assert mbr.auroc([0.5, 0.5], [1, 0]) == 0.5
    assert mbr.auroc([1, 2], [1, 1]) is None


def test_decode_roundtrip_types():
    assert mbr.decode(["tuple", [["a", 1], ["f", "2.5"]]]) == (1, 2.5)
    assert mbr.decode(["big", str(2 ** 70)]) == 2 ** 70


def test_safe_pickle_refuses_classes(tmp_path):
    p = tmp_path / "x.pkl"
    p.write_bytes(pickle.dumps([(0, True)]))
    assert mbr.safe_load_pickle(str(p)) == [(0, True)]
    p.write_bytes(pickle.dumps(os.path.join))
    with pytest.raises(pickle.UnpicklingError):
        mbr.safe_load_pickle(str(p))


def test_execute_candidate_pass_fail_and_no_network():
    assert mbr.execute_candidate("def add(a, b):\n    return a + b", PROBLEM, timeout=10) == (0, 3, True)
    st, _, ok = mbr.execute_candidate("def add(a, b):\n    return a - b", PROBLEM, timeout=10)
    assert st == 0 and not ok
    net = "import socket\nsocket.create_connection(('1.1.1.1', 80), 3)\ndef add(a, b):\n    return a + b"
    assert mbr.execute_candidate(net, PROBLEM, timeout=10)[0] != 0


def test_verdict_bands():
    assert run_extension.verdict(0.01, 0.10) == "supported"
    assert run_extension.verdict(-0.05, 0.05) == "tie"
    assert run_extension.verdict(-0.10, -0.01) == "refuted"
    assert run_extension.verdict(-0.05, 0.08) == "inconclusive"


def test_cluster_bootstrap_shapes():
    recs = [{"problem": p, "mbr_exec": p % 2, "share": p % 2 + 0.1 * d, "mbr_avg_logprob": -d}
            for p in range(20) for d in range(5)]
    lo, hi, kept, share_ci = run_extension.cluster_bootstrap(recs, n=200, seed=1)
    assert kept == 200 and lo <= hi and share_ci[0] > 0.5


def test_extension_refuses_without_seal_or_on_existing_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: x"])
    with pytest.raises(SystemExit):
        run_extension.main(str(tmp_path), str(tmp_path / "out"))
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: [])
    (tmp_path / "out").mkdir()
    with pytest.raises(SystemExit, match="refusing"):
        run_extension.main(str(tmp_path), str(tmp_path / "out"))
