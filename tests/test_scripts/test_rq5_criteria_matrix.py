"""RQ5 Phase 2 eligibility audit (decisions 10.17 §2, §11): units, skeletons, killers, tiers, funnel, checks."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import rq5_criteria_matrix as cm  # noqa: E402

BEH, EXC = "valid_behavioural", "valid_exception_oracle"

TESTS = '''import pytest
import mod as module_0

def test_a():
    c = module_0.C(1)
    assert c.f(2) == 3

def test_a_copy():
    c = module_0.C(1)
    assert c.f(2) == 3

def test_a_literals():
    c = module_0.C(7)
    assert c.f(8) == 9

def test_b():
    c = module_0.C(1)
    assert c.g() == 'x'

@pytest.mark.xfail(strict=True)
def test_e():
    module_0.C(None).f(0)
'''
VALID = {"test_a": BEH, "test_a_copy": BEH, "test_a_literals": BEH, "test_b": BEH, "test_e": EXC}


def test_units_merge_identical_bodies_and_skeletons_abstract_literals():
    unit_of, skel_of, missing = cm.test_units(TESTS, sorted(VALID) + ["test_absent"])
    assert unit_of["test_a"] == unit_of["test_a_copy"]                       # identical body -> one unit
    assert unit_of["test_a"] != unit_of["test_a_literals"]                   # other literals -> other unit
    assert skel_of[unit_of["test_a"]] == skel_of[unit_of["test_a_literals"]]  # ... but the same call skeleton
    assert skel_of[unit_of["test_a"]] != skel_of[unit_of["test_b"]]          # other calls -> other skeleton
    assert missing == ["test_absent"]


def test_killer_rule():
    outs = {"test_a": "ordinary_fail", "test_a_copy": "ordinary_pass", "test_a_literals": "timeout",
            "test_b": "error", "test_e": "expected_exception"}
    kill, timeouts, missing = cm.killers(outs, VALID)
    assert kill == {"test_a", "test_b"} and timeouts == 1 and missing == 0  # timeout never kills; exc oracle passed
    kill, _, _ = cm.killers({**outs, "test_e": "ordinary_pass"}, VALID)
    assert "test_e" in kill                                                  # exception oracle without the exception
    assert cm.killers({"test_a": "ordinary_fail"}, VALID)[2] == 4


def _prog(gid, passed, outs):
    return {"kind": "mutant", "id": gid, "p_passed_all": passed, "p_outcomes": outs}


ALLPASS = {"test_a": "ordinary_pass", "test_a_copy": "ordinary_pass", "test_a_literals": "ordinary_pass",
           "test_b": "ordinary_pass", "test_e": "expected_exception"}


def _fixture():
    info = {t: {"valid": VALID, "test_code": TESTS, "reference": "class C:\n    def f(self):\n        pass\n",
                "valid_test_sources": ["x" * 30]} for t in ("RCE_csn_snippet_1", "RCE_post_snippet_2", "RCE_post_snippet_3")}
    g = lambda src: {"source": src, "members": [{"record_id": "r", "model": "m1"} if src != "operator" else {"record_id": "r"}]}  # noqa: E731
    groups = {"RCE_csn_snippet_1": {"g_main": g("operator"), "g_single": g("llm_whole"), "g_mixed": g("mixed")},
              "RCE_post_snippet_2": {"g_main2": g("operator")},
              "RCE_post_snippet_3": {"g_to": g("operator"), "g_type": g("llm_whole"), "g_wst": g("operator"),
                                     "g_none": g("llm_whole")}}
    split = {t: {gid: "held_out" for gid in gs} for t, gs in groups.items()}
    ref = {"kind": "reference", "id": "reference", "p_passed_all": True}
    coupling = {
        "RCE_csn_snippet_1": {"programs": [ref,
            _prog("g_main", False, {**ALLPASS, "test_a": "ordinary_fail", "test_a_literals": "ordinary_fail",
                                    "test_b": "ordinary_fail"}),                                   # 3 units, 2 skeletons
            _prog("g_single", False, {**ALLPASS, "test_a": "ordinary_fail", "test_a_copy": "ordinary_fail"}),  # 1 unit
            _prog("g_mixed", False, {**ALLPASS, "test_a": "ordinary_fail", "test_b": "ordinary_fail"})]},
        "RCE_post_snippet_2": {"programs": [{**ref, "p_passed_all": False},
            _prog("g_main2", False, {**ALLPASS, "test_a": "ordinary_fail",
                                     "test_a_literals": "ordinary_fail"})]},                      # 2 units, 1 skeleton
        "RCE_post_snippet_3": {"programs": [ref,
            _prog("g_to", False, {**ALLPASS, "test_b": "timeout"}),                                # timeout only
            _prog("g_type", False, ALLPASS),                                                     # exception-type kill
            _prog("g_wst", False, {n: "timeout" for n in VALID}),                                # whole-suite timeout
            {"kind": "mutant", "id": "g_none", "p_passed_all": None, "p_outcomes": None, "p_error": "x"}]}}
    witness = {"RCE_csn_snippet_1": {"support": {"supported": True}, "groups": []},
               "RCE_post_snippet_2": {"support": {"supported": False}, "groups": []},
               "RCE_post_snippet_3": {"support": {"supported": False}, "groups": []}}
    return sorted(info), info, groups, split, coupling, witness


def test_audit_tiers_funnel_overlap_and_projection():
    tasks, info, groups, split, coupling, witness = _fixture()
    res = cm.audit(tasks, info, groups, split, coupling, witness, {t: 0.1 for t in tasks})
    rows = {r["task"]: r for r in res["tasks"]}
    g1 = {g["group_id"]: g for g in rows["RCE_csn_snippet_1"]["groups"]}
    assert (g1["g_main"]["tier"], g1["g_main"]["killer_units"], g1["g_main"]["killer_skeletons"]) == ("main", 3, 2)
    assert (g1["g_single"]["tier"], g1["g_single"]["killer_units"]) == ("single", 1)   # identical tests = one unit
    assert g1["g_mixed"]["tier"] is None
    g3 = {g["group_id"]: g for g in rows["RCE_post_snippet_3"]["groups"]}
    assert g3["g_to"]["tier"] == "none" and g3["g_to"]["timeout_tests"] == 1 and not g3["g_to"]["type_only_kill"]
    assert g3["g_type"]["tier"] == "none" and g3["g_type"]["type_only_kill"]
    assert g3["g_wst"]["verdict"] == "whole_suite_timeout" and g3["g_none"]["verdict"] == "no_p_outcome"
    assert rows["RCE_post_snippet_3"]["depth"] == "no_killed_group"
    assert rows["RCE_post_snippet_2"]["C1"] is False and rows["RCE_post_snippet_2"]["C4"] is True  # no short-circuit
    g2 = rows["RCE_post_snippet_2"]["groups"][0]
    assert (g2["tier"], g2["killer_units"], g2["killer_skeletons"]) == ("main", 2, 1)          # near-duplicate killers
    s = res["summary"]
    assert [(f["criterion"], f["tasks_left"]) for f in s["funnel"]] == [("C1", 2), ("C2", 2), ("C3", 1), ("C4", 1)]
    assert {(o["reference"], o["depth"]): o["tasks"] for o in s["overlap"]} == {
        ("clean", "main_tier"): 1, ("fails P", "main_tier"): 1, ("clean", "no_killed_group"): 1}
    assert s["projected_instances"] == {"main_m1": 1, "main_m2": 1, "single_m1": 1, "main_tasks_supported": 1}
    op = s["fault_level"]["operator"]
    assert (op["groups"], op["runnable"], op["whole_suite_timeout"], op["killed"], op["two_plus_killer_units"],
            op["main_with_two_plus_skeletons"], op["timeout_only"]) == (4, 4, 1, 2, 2, 1, 1)
    assert s["fault_level"]["llm_whole"]["type_only_kill"] == 1
    assert s["covariates"]["main_tier"]["tasks"] == 1 and s["covariates"]["other"]["tasks"] == 2
    lines = "\n".join(cm.report_lines(res, {"authoritative": True}))
    assert "| C4 | >=1 group with >=2 killer units (main tier) | 1 | 0 |" in lines
    sheet = "\n".join(cm.evidence_lines(res, info, coupling))
    assert "## RCE_csn_snippet_1" in sheet and "test_a=ordinary_fail" in sheet


def test_audit_stops_on_failed_checks():
    tasks, info, groups, split, coupling, witness = _fixture()
    bad = {**coupling, "RCE_post_snippet_2": {"programs": [_prog("g_main2", True, {**ALLPASS, "test_a": "ordinary_fail"})]}}
    with pytest.raises(SystemExit, match="p_passed_all is true"):
        cm.audit(tasks, info, groups, split, bad, witness, {})
    lost = {**coupling, "RCE_post_snippet_2": {"programs": []}}
    with pytest.raises(SystemExit, match="without a coupling record"):
        cm.audit(tasks, info, groups, split, lost, witness, {})
    extra = {**coupling, "RCE_post_snippet_2": {"programs": coupling["RCE_post_snippet_2"]["programs"] +
                                                [_prog("g_other", True, ALLPASS)]}}
    with pytest.raises(SystemExit, match="not in fault_split_v1.json"):
        cm.audit(tasks, info, groups, split, extra, witness, {})
    with pytest.raises(SystemExit, match="without witness.json"):
        cm.audit(tasks, info, groups, split, coupling, {}, {})
    with pytest.raises(SystemExit, match="without gate data"):
        cm.audit(tasks + ["RCE_csn_snippet_9"], info, groups, split, coupling, witness, {})
