"""Feature 1 analysis and joint-evaluation helpers on synthetic data with known answers (10.19 §6-7)."""

import json
import sys
from argparse import Namespace
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import analyze_rq1_sites as ar  # noqa: E402
import evaluate_fault_populations as ef  # noqa: E402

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
    assert res["ladder"]["agreement"] == "consistent" or res["ladder"]["signs"]["confirmed"] == 0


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
    assert res["ladder"]["agreement"] == "population-dependent"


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


def test_reading_rules():
    assert ar.reading({"estimate": 0.01, "ci95": [-0.03, 0.05], "ci90": [-0.02, 0.04]}) == "practically equivalent"
    assert ar.reading({"estimate": 0.12, "ci95": [0.05, 0.19], "ci90": [0.06, 0.18]}) == "materially different"
    assert ar.reading({"estimate": 0.05, "ci95": [-0.03, 0.13], "ci90": [-0.02, 0.12]}) == "inconclusive"
    assert ar.reading({"estimate": 0.04, "ci95": [0.01, 0.07], "ci90": [0.015, 0.065]}) == "inconclusive"


class FakeBench:
    def __init__(self, runs):
        self.runs = list(runs)

    def run_suite(self, task, code, timeout_s):
        kinds = self.runs.pop(0)
        return SimpleNamespace(outcomes={f"t{i}": SimpleNamespace(kind=k) for i, k in enumerate(kinds)},
                               passed_all=all(k in ef.PASS_KINDS for k in kinds) and bool(kinds), timed=("timeout" in kinds))

    def suite_timed_out(self, res):
        return all(o.kind == "timeout" for o in res.outcomes.values()) and bool(res.outcomes)


def test_p_verdict_rule():
    v = ef.p_verdict(FakeBench([["ordinary_pass", "ordinary_fail"]]), None, "", 30)
    assert v["killed"] is True and not v["fails_every_test"] and v["n_failing"] == 1
    v = ef.p_verdict(FakeBench([["error", "error"]]), None, "", 30)
    assert v["killed"] is True and v["fails_every_test"]
    v = ef.p_verdict(FakeBench([["timeout"], ["timeout"]]), None, "", 30)
    assert v["killed"] is None and v["missing_reason"] == "whole_suite_timeout" and v["reran"]
    v = ef.p_verdict(FakeBench([["timeout"], ["ordinary_pass"]]), None, "", 30)
    assert v["killed"] is False and v["reran"]
    v = ef.p_verdict(FakeBench([[]]), None, "", 30)
    assert v["killed"] is None and v["missing_reason"] == "no_p_tests"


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
