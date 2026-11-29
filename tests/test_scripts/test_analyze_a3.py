"""A3 v1 vs v2 analysis (scripts/analyze_a3.py, decisions 10.6): populations, draws, detection, pass@1."""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import analyze_a3 as a3  # noqa: E402


def mem(model, p, rel="original"):
    return {"relation": rel, "model": model, "index": 0, "stored_p_pass": p}


S5 = {("T", "g1"): {"h_pass": True, "members": [mem("a", True)]},
      ("T", "g2"): {"h_pass": False, "members": [mem("b", True)]},      # fails A2: never in N_v
      ("T", "g3"): {"h_pass": True, "members": [mem("b", True), mem("a", False)]},
      ("U", "g4"): {"h_pass": True, "members": [mem("a", True)]}}
A3 = {("T", "g1"): {"p_pass": True, "h_pass": False, "failing": ["test_h_5"], "members": [mem("a", True)], "models": ["a"]},
      ("T", "g2"): {"p_pass": True, "h_pass": False, "failing": ["test_h_5"], "members": [mem("b", True)], "models": ["b"]},
      ("T", "g3"): {"p_pass": None, "h_pass": False, "failing": ["test_h_6"], "members": [], "models": ["a", "b"]},
      ("U", "g4"): {"p_pass": True, "h_pass": True, "failing": [], "members": [mem("a", True)], "models": ["a"]}}
TESTS = {"T": {"test_h_5": {"model": "a", "target": "x", "code": "open('/etc/passwd')"},
               "test_h_6": {"model": "b", "target": "y", "code": ""}}}


def test_primary_population_and_draw():
    pop = a3.primary_population(S5, A3)
    assert [p["program"] for p in pop] == ["T/g1"]               # passes P and A2, fails an A3 test
    ids = [f"T/g{i}" for i in range(40)]
    assert a3.draw(ids, 20261126) == random.Random(20261126).sample(sorted(ids), 30)
    assert a3.draw(ids[:4], 1) == random.Random(1).sample(sorted(ids[:4]), 4)


def test_estimate_fallbacks():
    assert "undefined" in a3.primary_estimate([], [])["note"]
    pop = [{"completions": 2}] * 5
    items = [{"verdict": v, "completions": "2"} for v in ("erroneous rejection", "unclear", "true fault", "true fault",
                                                          "erroneous rejection")]
    e = a3.primary_estimate(pop, items)
    assert e["lower"]["k"] == 2 and e["upper"]["k"] == 3 and e["estimated_erroneous_programs"]["lower"][0] == 2.0
    assert "N < 10" in e["note"]
    assert a3.primary_estimate(pop, items[:2] + [{"verdict": "", "completions": "1"}])["note"] == "verdicts missing"


def test_detection_beyond_a2_and_arms():
    a2 = {("T", "h1"): {"p_killed": False, "h_detected": False}, ("T", "h2"): {"p_killed": True, "h_detected": False},
          ("U", "h3"): {"p_killed": False, "h_detected": True}}
    a3_det = {("T", "h1"): {"h_detected": True}, ("U", "h3"): {"h_detected": True}}
    d = a3.detection(a2, a3_det)
    assert d["beyond_p_a2"] == {"groups": 1, "tasks": 1, "list": ["T/h1"]}
    assert d["p"]["groups"] == 1 and d["p_a2"]["groups"] == 2 and d["p_a2_a3"]["groups"] == 3


def test_pass_at_1_leave_own_model_out():
    full = a3.pass_at_1(S5, A3, TESTS, ["a", "b"], loo=False)
    loo = a3.pass_at_1(S5, A3, TESTS, ["a", "b"], loo=True)
    # model a: T = {g1 passes P and A2 but fails a's own test_h_5; g3 fails P} -> 0.5 / 0; U = {g4 passes} -> 1
    assert full["a"]["p_a2"] == 0.75 and full["a"]["p_a2_a3"] == 0.5
    assert loo["a"]["p_a2_a3"] == 0.75                                      # a's own test_h_5 is left out
    # model b (task T only): g2 fails A2; g3 passes P and A2 and fails b's own test_h_6
    assert full["b"]["p_a2"] == 0.5 and full["b"]["p_a2_a3"] == 0.0 and loo["b"]["p_a2_a3"] == 0.5


def test_environment_tags():
    assert a3.env_tags("import os.path\nfrom datetime import date\nx = open('f')\n") == ["datetime", "open", "os"]
    assert a3.env_tags("import math\n") == []
    assert a3.ABS_PATH.findall(TESTS["T"]["test_h_5"]["code"]) == ["'/etc/passwd'"]
