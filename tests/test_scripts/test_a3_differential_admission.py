"""Cross-model compatibility filter (scripts/a3_differential_admission.py, decisions 10.13)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import a3_differential_admission as da  # noqa: E402


def mem(model):
    return {"relation": "original", "model": model, "index": 0, "stored_p_pass": True}


# Stage 5 programs (passing P and A2 unless stated); g3 is shared by models a and b
S5 = {("T", "g1"): {"p_pass": True, "h_pass": True, "members": [mem("a")]},
      ("T", "g2"): {"p_pass": True, "h_pass": True, "members": [mem("b"), mem("b")]},
      ("T", "g3"): {"p_pass": True, "h_pass": True, "members": [mem("a"), mem("b")]},
      ("T", "g4"): {"p_pass": True, "h_pass": False, "members": [mem("c")]},          # fails A2: not in the pool
      ("U", "g5"): {"p_pass": True, "h_pass": True, "members": [mem("c")]}}
NAMES = {"T": {"t1", "t2", "t3"}, "U": {"u1"}}
GRADING = {("T", "g1"): {"h_outcomes": {"t1": "assertion_error"}},
           ("T", "g2"): {"h_outcomes": {"t2": "timeout"}},
           ("T", "g3"): {"h_outcomes": {"t3": "assertion_error", "a2_x": "assertion_error"}},
           ("T", "g4"): {"h_outcomes": {"t1": "assertion_error"}},
           ("U", "g5"): {"h_outcomes": {}}}


def setup():
    pa2 = da.p_a2_programs(S5)
    failures, unknown = da.a3_failures(pa2, GRADING, NAMES)
    return pa2, failures, unknown


def test_outcome_rules_are_separate():
    assert da.fails_for_filter("timeout") and da.fails_for_filter("assertion_error")
    assert not da.fails_for_filter("ordinary_pass")
    assert not da.detects_fault("timeout") and not da.detects_fault("ordinary_pass")
    assert da.detects_fault("assertion_error")


def test_pool_and_failures():
    pa2, failures, unknown = setup()
    assert set(pa2) == {("T", "g1"), ("T", "g2"), ("T", "g3"), ("U", "g5")}
    assert failures[("T", "g3")] == {"t3": "assertion_error"} and unknown == 1      # the A2 name is left out
    with pytest.raises(SystemExit):
        da.a3_failures(pa2, {}, NAMES)


def test_leave_one_model_out_excludes_own_completions():
    pa2, failures, _ = setup()
    # model a: g1 holds only a's completion -> never in a's pool; g3 enters through b's completion
    assert da.pool(pa2, "a") == {("T", "g2"), ("T", "g3"), ("U", "g5")}
    assert da.pool(pa2, "b") == {("T", "g1"), ("T", "g3"), ("U", "g5")}
    assert da.removed_by(failures, da.pool(pa2, "a")) == {("T", "t2"), ("T", "t3")}
    # t1 fails only on a's own program, so it stays and still rejects g1
    assert da.rejected(failures, da.removed_by(failures, da.pool(pa2, "a"))) == {("T", "g1")}


def test_strict_pool_leaves_out_programs_the_model_also_wrote():
    pa2, failures, _ = setup()
    # g3 is written by a and b: in a's pre-registered pool (through b) but not in a's strict pool
    assert da.pool(pa2, "a", strict=True) == {("T", "g2"), ("U", "g5")}
    removed = da.removed_by(failures, da.pool(pa2, "a", strict=True))
    assert removed == {("T", "t2")}                          # t3 fails only on the shared g3, so it stays
    assert da.rejected(failures, removed) == {("T", "g1"), ("T", "g3")}
    f = da.fold("a", pa2, failures, {}, {}, set(), {}, strict=True)
    assert f["protected_through_shared_program"] == {"programs": 0, "completions": 0}
    assert (f["rejected_completions_original"], f["rejected_completions_filtered"]) == (2, 2)


def test_full_pool_rejects_nothing():
    pa2, failures, _ = setup()
    assert da.rejected(failures, da.removed_by(failures, da.pool(pa2))) == set()


def test_timeout_removes_but_never_detects():
    a2_rows = {("T", "h1"): {"p_killed": False, "h_detected": False},
               ("T", "h2"): {"p_killed": False, "h_detected": False},
               ("T", "h3"): {"p_killed": True, "h_detected": False}}
    a3_rows = {("T", "h1"): {"h_outcomes": {"t2": "timeout", "t1": "ordinary_pass"}},
               ("T", "h2"): {"h_outcomes": {"t3": "assertion_error"}},
               ("T", "h3"): {"h_outcomes": {"t1": "assertion_error"}}}
    assert da.gain(a2_rows, a3_rows, set()) == [("T", "h2")]                  # h1: timeout only; h3: P kills it
    assert da.gain(a2_rows, a3_rows, {("T", "t3")}) == []
    pa2, failures, _ = setup()
    only = da.removed_only_by(failures, {("T", "g2")}, {("T", "t2")}, {})
    assert only["only_timeout"] == ["T/t2"]


def test_fold_denominators_and_reviewed_programs():
    pa2, failures, _ = setup()
    a2_rows = {("T", "h1"): {"p_killed": False, "h_detected": False}}
    a3_rows = {("T", "h1"): {"h_outcomes": {"t1": "assertion_error", "t3": "assertion_error"}}}
    verdicts = {("T", "g1"): "erroneous rejection", ("T", "g3"): "true fault"}
    f = da.fold("a", pa2, failures, a2_rows, a3_rows, {"T/h1"}, verdicts)
    # a's completions passing P and A2: g1 (1) + g3 (1); both rejected before, only g1 after
    assert f["completions_p_a2"] == 2
    assert (f["rejected_completions_original"], f["rejected_completions_filtered"]) == (2, 1)
    assert f["protected_through_shared_program"] == {"programs": 1, "completions": 1}      # g3, through b
    assert (f["gain_original"], f["gain_filtered"], f["documented_original"], f["documented_filtered"]) == (1, 1, 1, 1)
    assert f["reviewed_programs"] == [{"verdict": "erroneous rejection", "still_rejected": True, "programs": 1},
                                      {"verdict": "true fault", "still_rejected": False, "programs": 1}]
    assert f["only_reviewed_true_fault"] == ["T/t3"] and f["tests_removed"] == 2
    # same denominator on the other side: b's completions are g2 (2) + g3 (1)
    assert da.fold("b", pa2, failures, a2_rows, a3_rows, set(), verdicts)["completions_p_a2"] == 3


def test_check_reports_mismatches():
    assert da.check({"x": 1, "y": 2}, {"x": 1, "y": 3}, "v1") == ["v1 y: got 2, expected 3"]
