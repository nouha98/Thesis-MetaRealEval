"""Feature 1 analysis and joint-evaluation helpers on synthetic data with known answers (10.19 §6-7)."""

import json
import sys
from argparse import Namespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import analyze_rq1_sites as ar  # noqa: E402
import evaluate_fault_populations as ef  # noqa: E402

from meta_real_eval.benchmarks.base import SuiteResult  # noqa: E402
from meta_real_eval.benchmarks.outcomes import TestOutcome  # noqa: E402

WIT = {"outcome": "distinguished", "level": "api_visible", "domain": "valid", "replay": {"confirmed": True}}


def grp(gid, members, killed, **kw):
    return {"group_id": gid, "sources": sorted({m["source"] for m in members}), "members": members,
            "p": {"killed": killed, "missing_reason": None if killed is not None else "whole_suite_timeout"},
            "equivalence": "diverged", "witness": WIT, "flags": {}, **kw}


def op(i):
    return {"record_id": f"AOR_{i}", "source": "operator"}


def whole(i, attempt=1):
    return {"record_id": f"LLM-m-{i}", "source": "llm_whole", "attempt": attempt}


def site(arm, sid, attempt=1):
    return {"record_id": f"SITE-{arm}-{sid}", "source": "llm_site", "arm": arm, "site_id": sid, "attempt": attempt}


def synthetic(n=30):
    evals, tasks = [], {}
    for i in range(n):
        t = f"T{i}"
        gs = [grp(f"o{j}", [op(j)], j < 3) for j in range(4)]                       # O = 0.75
        gs += [grp("w0", [whole(0)], True, edit_kind="call"), grp("w1", [whole(1, attempt=2)], False, edit_kind="other")]
        gs += [grp("s2a", [site("S2", "a")], True), grp("s2b", [site("S2", "a")], False)]   # S2 = 0.5 at site a
        gs += [grp("s1a", [site("S1", "a")], True), grp("s1b", [site("S1", "a")], True)]    # S1 = 1.0 at site a
        gs += [grp("nov", [site("S2", "a")], None)]                                         # no P verdict
        gs += [grp("ext", [site("S2", "x")], False)]                                        # extension site only
        evals.append({"task": t, "support": {"supported": True}, "groups": gs})
        tasks[t] = {"draws": {"primary": ["a", "b"], "extension": ["x"], "enriched": []},
                    "sites": [{"site_id": "a", "kind": "call", "start": 0, "end": 5},
                              {"site_id": "x", "kind": "py_expr", "start": 6, "end": 9}]}
    return evals, {"tasks": tasks}


def test_primary_secondary_and_readings_on_known_data():
    evals, draft = synthetic()
    res = ar.analyse(evals, draft, s=6)
    c = res["populations"]["confirmed"]
    assert c["groups_without_p_verdict"] == {"whole_suite_timeout": 30}
    p = c["primary"]
    assert p["estimate"] == 0.0 and p["n_tasks"] == 30 and p["reading"] == "practically equivalent"
    s = c["secondary"]
    assert s["S1-S2_by_site"]["estimate"] == 0.5 and s["S1-S2_by_site"]["reading"] == "materially different"
    assert s["S1-O"]["estimate"] == 0.25 and s["S2-O"]["estimate"] == -0.25 and s["S1-W"]["estimate"] == 0.5
    assert s["S1-O"]["p_text"] == "< 0.0005" and s["S1-O"]["holm"] is not None
    assert c["reference_W-O_same_tasks"]["estimate"] == -0.25
    lad = res["ladder"]                                     # every population: S2 − W = 0 exactly
    assert lad["headline"]["population"] == "confirmed" and lad["headline"]["reading"] == "practically equivalent"
    assert lad["agreement"] == "no direction" and lad["directional_conclusion"] is None
    assert lad["directions"] == {"confirmed": 0, "all_filtered": 0, "all_unfiltered": 0}


def test_sensitivities_change_membership_as_specified():
    evals, draft = synthetic()
    sens = ar.analyse(evals, draft, s=6)["populations"]["confirmed"]["sensitivities"]
    assert sens["w_first_attempt"]["estimate"] == -0.5          # W keeps only w0 (killed): S2 0.5 - W 1.0
    assert sens["w_kind_matched"]["estimate"] == -0.5           # only w0 lies in a call site
    assert sens["plus_py_expr"]["estimate"] < 0                 # the extension site's group (not killed) joins S2


def test_population_ladder_excludes_unconfirmed_and_equivalent_groups():
    evals, draft = synthetic()
    for e in evals:
        for g in e["groups"]:
            if g["group_id"] == "s2a":
                g["witness"] = {"outcome": "unresolved"}
                g["equivalence"] = "no_divergence"
    res = ar.analyse(evals, draft, s=6)
    assert res["populations"]["confirmed"]["primary"]["estimate"] == -0.5      # S2 = s2b only (0)
    assert res["populations"]["all_filtered"]["primary"]["estimate"] == -0.5
    assert res["populations"]["all_unfiltered"]["primary"]["estimate"] == 0.0
    # the unfiltered population shows no direction: it does not contradict the other two
    assert res["ladder"]["directions"] == {"confirmed": -1, "all_filtered": -1, "all_unfiltered": 0}
    assert res["ladder"]["agreement"] == "consistent" and res["ladder"]["directional_conclusion"] == -1


def pop(est, ci95, ci90, delta=ar.DELTA):
    b = {"estimate": est, "ci95": ci95, "ci90": ci90, "n_tasks": 50, "p_text": "x", "contrast": "S2 - W"}
    b["reading"] = ar.reading(b, delta)
    return {"primary": b}


def test_headline_stays_confirmed_and_other_readings_are_secondary():
    pops = {"confirmed": pop(0.03, [-0.08, 0.14], [-0.06, 0.12]),          # inconclusive
            "all_filtered": pop(0.005, [-0.03, 0.04], [-0.025, 0.035]),    # practically equivalent
            "all_unfiltered": pop(0.004, [-0.028, 0.036], [-0.02, 0.03])}
    lad = ar.ladder(pops)
    assert lad["headline"]["reading"] == "inconclusive" and lad["headline"]["population"] == "confirmed"
    assert lad["secondary_readings"] == {"all_filtered": "practically equivalent", "all_unfiltered": "practically equivalent"}
    assert lad["agreement"] == "no direction" and lad["directional_conclusion"] is None


def test_ladder_opposite_directions_and_a_direction_only_off_the_headline():
    pops = {"confirmed": pop(-0.12, [-0.2, -0.04], [-0.19, -0.05]),
            "all_filtered": pop(0.08, [0.02, 0.14], [0.03, 0.13]),
            "all_unfiltered": pop(0.01, [-0.03, 0.05], [-0.02, 0.04])}
    lad = ar.ladder(pops)
    assert lad["agreement"] == "population-dependent" and lad["directional_conclusion"] is None
    pops["confirmed"] = pop(-0.05, [-0.15, 0.05], [-0.13, 0.03])            # headline inconclusive, all_filtered directional
    pops["all_filtered"] = pop(-0.04, [-0.07, -0.01], [-0.065, -0.015])
    lad = ar.ladder(pops)
    assert lad["agreement"] == "consistent" and lad["directional_conclusion"] is None   # no direction on the headline
    assert lad["secondary_readings"]["all_filtered"] == "different but small"


def test_an_equivalence_error_is_not_a_verdict():
    assert ar.filter_nonequivalent({"equivalence": "diverged"}, {})
    assert ar.filter_nonequivalent({"equivalence": "suite_kills"}, {})
    assert not ar.filter_nonequivalent({"equivalence": "error: ManifestMissing"}, {})
    assert not ar.filter_nonequivalent({"equivalence": None}, {})
    assert not ar.filter_nonequivalent({"equivalence": "no_divergence"}, {})


def test_tasks_whose_reference_fails_p_are_left_out():
    evals, draft = synthetic()
    evals[0]["reference_p"] = {"killed": True}
    evals[1]["reference_p"] = {"killed": None, "missing_reason": "whole_suite_timeout"}
    for e in evals[2:]:
        e["reference_p"] = {"killed": False}
    res = ar.analyse(evals, draft, s=6)
    assert res["tasks_excluded_reference_fails_p"] == ["T0", "T1"] and res["tasks"] == 28
    assert res["populations"]["confirmed"]["primary"]["n_tasks"] == 28


def test_reading_at_the_20_percent_margin_is_reported_next_to_the_main_one():
    b = {"estimate": 0.05, "ci95": [0.01, 0.09], "ci90": [0.015, 0.085]}
    assert ar.reading(b) == "different but small"                            # |0.05| < 0.0575
    assert ar.reading(b, ar.DELTA_20) == "materially different"              # |0.05| > 0.046
    res = ar.analyse(*synthetic(), s=6)
    assert res["delta_20pct"] == 0.046
    assert res["populations"]["confirmed"]["primary"]["reading_20pct"] == "practically equivalent"
    assert "reading at δ = 0.046" in ar.report_lines(res)[4]


def test_kill_description_counts_universal_failures_and_exceptions():
    evals, draft = synthetic(n=4)
    for e in evals:
        for g in e["groups"]:
            if g["group_id"] == "s1a":
                g["p"].update(fails_every_test=True, failure_types={"exception": 2})
            elif g["group_id"] == "s1b":
                g["p"].update(fails_every_test=False, failure_types={"assertion": 1})
            elif g["p"].get("killed"):
                g["p"].update(fails_every_test=False, failure_types={"assertion": 1})
    kd = ar.analyse(evals, draft, s=6)["populations"]["confirmed"]["kill_description_on_analysis_tasks"]
    assert kd["S1"]["killed"] == 8 and kd["S1"]["share_fails_every_test"] == 0.5 and kd["S1"]["share_some_exception"] == 0.5
    assert kd["O"]["killed"] == 12 and kd["O"]["share_fails_every_test"] == 0.0 and kd["O"]["no_failure_types"] == 0
    assert not any("crash" in k for v in kd.values() for k in v)


def test_reading_rules():
    assert ar.reading({"estimate": 0.01, "ci95": [-0.03, 0.05], "ci90": [-0.02, 0.04]}) == "practically equivalent"
    assert ar.reading({"estimate": 0.12, "ci95": [0.05, 0.19], "ci90": [0.06, 0.18]}) == "materially different"
    assert ar.reading({"estimate": 0.05, "ci95": [-0.03, 0.13], "ci90": [-0.02, 0.12]}) == "inconclusive"
    assert ar.reading({"estimate": 0.04, "ci95": [0.01, 0.07], "ci90": [0.015, 0.065]}) == "different but small"
    # both practically equivalent and different but small: practically equivalent (10.17 §20)
    assert ar.reading({"estimate": 0.02, "ci95": [0.005, 0.035], "ci90": [0.008, 0.032]}) == "practically equivalent"
    # strict comparisons with ±δ: an estimate exactly at δ is not "outside"
    assert ar.reading({"estimate": ar.DELTA, "ci95": [0.03, 0.09], "ci90": [0.035, 0.085]}) == "different but small"
    assert ar.reading({"estimate": -0.07, "ci95": [-0.12, -0.02], "ci90": [-0.11, -0.03]}) == "materially different"


class FakeBench:
    """Returns the benchmark's real result types (``SuiteResult`` of ``TestOutcome``), so that the
    script reads the same attributes as on freia. A test is ``outcome`` or ``(outcome, exc_type)``."""

    def __init__(self, runs):
        self.runs = list(runs)

    def run_suite(self, task, code, timeout_s):
        tests = [t if isinstance(t, tuple) else (t, None) for t in self.runs.pop(0)]
        outcomes = {f"t{i}": TestOutcome(f"t{i}", o, exc_type=e) for i, (o, e) in enumerate(tests)}
        passed = bool(tests) and all(o in ef.PASS_KINDS for o, _ in tests)
        return SuiteResult(outcomes=outcomes, scores={"primary": None, "passed_all": 1.0 if passed else 0.0})


AE, TE = "builtins.AssertionError", "builtins.TypeError"


def test_p_verdict_rule():
    v = ef.p_verdict(FakeBench([["ordinary_pass", ("ordinary_fail", AE)]]), None, "", 30)
    assert v["killed"] is True and not v["fails_every_test"] and v["n_failing"] == 1
    assert v["failure_types"] == {"assertion": 1} and v["exception_types"] == [] and not v["reran"]
    v = ef.p_verdict(FakeBench([["error", "error"]]), None, "", 30)
    assert v["killed"] is True and v["fails_every_test"] and v["failure_types"] == {"error": 2}
    v = ef.p_verdict(FakeBench([["timeout"], ["timeout"]]), None, "", 30)
    assert v["killed"] is None and v["missing_reason"] == "whole_suite_timeout" and v["reran"]
    v = ef.p_verdict(FakeBench([["timeout"], ["ordinary_pass"]]), None, "", 30)
    assert v["killed"] is False and v["reran"]
    v = ef.p_verdict(FakeBench([[]]), None, "", 30)
    assert v["killed"] is None and v["missing_reason"] == "no_p_tests"


def test_p_verdict_single_timeout_is_a_kill_as_in_10_16():
    """10.16: a test that times out counts as a kill; only a run where EVERY test timed out has no
    verdict. (The benchmark's own suite_timed_out is true on any timeout, so it is not used.)"""
    v = ef.p_verdict(FakeBench([["ordinary_pass", "timeout"]]), None, "", 30)
    assert v["killed"] is True and v["timeout_involved"] and not v["reran"] and v["missing_reason"] is None


def test_p_verdict_records_failure_types_not_a_crash_label():
    v = ef.p_verdict(FakeBench([[("ordinary_fail", TE), ("ordinary_fail", AE), ("ordinary_fail", "_pytest.outcomes.Failed"),
                                 "unexpected_pass", ("ordinary_fail", None)]]), None, "", 30)
    assert v["fails_every_test"] and v["killed"]
    assert v["failure_types"] == {"assertion": 2, "exception": 1, "unexpected_pass": 1, "unknown": 1}
    assert v["exception_types"] == [TE]
    assert not any("crash" in k for k in v)


def test_compare_runs(tmp_path, capsys):
    for run in ("a", "b"):
        d = tmp_path / run / "T0"
        d.mkdir(parents=True)
        g = {"group_id": "g", "p": {"killed": True}, "equivalence": "diverged", "witness_key": {"outcome": "x"}}
        (d / "evaluation.json").write_text(json.dumps({"groups": [g]}), encoding="utf-8")
    assert ef.compare(Namespace(a=tmp_path / "a", b=tmp_path / "b")) == 0
    p = tmp_path / "b" / "T0" / "evaluation.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    doc["groups"][0]["p"]["killed"] = False
    p.write_text(json.dumps(doc), encoding="utf-8")
    assert ef.compare(Namespace(a=tmp_path / "a", b=tmp_path / "b")) == 1
    assert "p differs" in capsys.readouterr().out


def test_group_meta_gives_edit_kind_to_mixed_groups():
    """A whole-source (or operator) mutant that is the same program as a site mutant shares its group; the group
    still gets the kind and spans of the edit, so the kind-matched and enriched comparisons can count it."""
    from meta_real_eval.rq1 import location_mutator as lm
    from meta_real_eval.rq1.mutation_sites import enumerate_sites
    from tests.test_rq1.test_mutation_sites import SRC, box_scope
    sites = enumerate_sites(SRC, box_scope)
    w = next(x for x in sites if x.subkind == "while_test")
    code = lm.validate(SRC, w, "s >= 100")["code"]
    records = {"W1": {"code": code, "runnable": True},
               "S1": {"code": code, "runnable": True, "flags": {"unbound_name": [], "unknown_self_attr": []}}}
    mixed = {"source": "mixed", "sources": ["llm_site", "llm_whole"],
             "members": [{"record_id": "W1", "source": "llm_whole", "attempt": 1},
                         {"record_id": "S1", "source": "llm_site", "arm": "S2", "site_id": w.site_id, "kind": "cond",
                          "attempt": 1, "draws": ["primary"]}]}
    meta, rep = ef.group_meta("g1", mixed, records, SRC, sites)
    assert meta["edit_kind"] == "cond" and meta["edit_spans"] and meta["flags"] == records["S1"]["flags"]
    site_only = {"source": "llm_site", "sources": ["llm_site"], "members": [mixed["members"][1]]}
    meta2, _ = ef.group_meta("g2", site_only, records, SRC, sites)
    assert "edit_kind" not in meta2
