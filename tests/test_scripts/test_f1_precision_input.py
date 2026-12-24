"""Feature 1 precision input (10.19 §8): restriction to tasks with a site and the post-pilot projection."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import f1_precision_input as fp  # noqa: E402


def draft(with_site, without_site):
    tasks = {t: {"sites": [{"kind": "call"}, {"kind": "py_expr"}], "draws": {"primary": ["a", "b", "c"]}} for t in with_site}
    tasks |= {t: {"sites": [{"kind": "py_expr"}], "draws": {"primary": []}} for t in without_site}
    return {"tasks": tasks}


@pytest.fixture
def fake_rq1(monkeypatch):
    """One population; per task a W and an O group with given kill verdicts."""
    monkeypatch.setattr(fp.arw, "POPULATIONS", {"all": lambda g, sup: True})
    monkeypatch.setattr(fp.arw, "sources_of", lambda g: [g["source"]])
    monkeypatch.setattr(fp.arw, "stored_or_p", lambda t, g, pv: g["killed"])

    def results(spec):
        return [{"task": t, "support": {"supported": True},
                 "groups": [{"source": "llm_whole", "killed": k} for k in w] + [{"source": "operator", "killed": k} for k in o]}
                for t, (w, o) in spec.items()]
    return results


def test_tasks_without_a_site_are_counted_apart(fake_rq1):
    spec = {f"S{i}": ([i % 2 == 0, False], [True, True]) for i in range(10)}      # W - O = -0.5 or -1.0
    spec |= {f"N{i}": ([True], [True]) for i in range(4)}                          # W - O = 0 (no site)
    res = fp.analyse(fake_rq1(spec), {}, draft([f"S{i}" for i in range(10)], [f"N{i}" for i in range(4)]))
    assert res["draft_tasks"] == 14 and res["draft_tasks_with_site"] == 10 and res["witness_tasks_with_site"] == 10
    d = res["populations"]["all"]
    assert d["paired_tasks"] == 14 and d["with_site"]["paired_tasks"] == 10
    assert d["without_site"] == {"paired_tasks": 4, "mean_w_minus_o": 0.0}
    assert d["with_site"]["mean_w_minus_o"] == pytest.approx(-0.75)
    hw = d["with_site"]["projected_half_width_90"]["c1.0_g12"]
    assert d["with_site"]["max_abs_estimate_for_equivalence_c1_g12"] == pytest.approx(max(fp.DELTA - hw, 0), abs=1e-4)


def test_expected_primary_tasks_from_pilot_yield(fake_rq1):
    spec = {f"S{i}": ([i % 2 == 0, False], [True, i % 3 == 0]) for i in range(40)}
    dr = draft([f"S{i}" for i in range(40)], [])
    res = fp.analyse(fake_rq1(spec), {}, dr, site_yield=[1.0], confirm=1.0, s=2)
    e = res["populations"]["all"]["expected_primary"]
    assert e["expected_tasks"] == 40.0 and e["s"] == 2                           # every unit yields: every task counts
    res = fp.analyse(fake_rq1(spec), {}, dr, site_yield=[0.5, 0.5], confirm=0.5, s=2)
    e = res["populations"]["all"]["expected_primary"]
    assert e["expected_tasks"] == pytest.approx(40 * (1 - 0.75 ** 4), abs=0.05)
    full = res["populations"]["all"]["with_site"]["projected_half_width_90"]["c1.0_g12"]
    assert e["projected_half_width_90"]["c1.0_g12"] > full                      # fewer tasks, wider interval


def test_expected_tasks_formula():
    assert fp.expected_tasks([1, 12], [0.5], 1.0) == pytest.approx(0.5 + 1 - 0.5 ** 12)
    assert fp.expected_tasks([0], [0.9], 1.0) == 0.0                             # a task without a site never counts
