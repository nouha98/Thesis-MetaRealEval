"""RQ5 precision simulation (decisions 10.17 §9): calibration, estimator, design rule."""

import sys
from pathlib import Path

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import rq5_precision_sim as ps  # noqa: E402


def test_calibration_hits_the_marginal_rate():
    sd = 1.8
    a = ps.calibrate(0.3, sd)
    assert abs(ps.marginal_rate(a, sd) - 0.3) < 1e-8
    rng = np.random.default_rng(0)
    z = rng.normal(0, sd, 400_000)
    g = rng.choice(ps.GAMMA, 400_000)
    assert abs(expit(a + g + z).mean() - 0.3) < 0.005          # Monte Carlo agrees with the quadrature


def _boot(n_tasks, b=500, seed=1):
    return np.random.default_rng(seed).multinomial(n_tasks, np.full(n_tasks, 1 / n_tasks), size=b)


def test_simulate_unbiased_under_null_and_more_runs_narrow_the_interval():
    counts = [1] * 60 + [2] * 20
    boot = _boot(len(counts))
    args = dict(p1=0.5, qb=0.3, delta=0.0, sd_task=1.0, sd_inst=0.5, boot=boot, n_rep=300)
    hw2, est2 = ps.simulate(counts, 2, rng=np.random.default_rng(2), **args)
    hw4, _ = ps.simulate(counts, 4, rng=np.random.default_rng(3), **args)
    assert abs(est2.mean()) < 0.005
    assert np.median(hw4) < np.median(hw2)
    # without random effects the truth is known in closed form. p1 = 0.5, qB = 0.3, qA = 0.4: a run differs by
    # +1 w.p. 0.5 * 0.4 * 0.7 = 0.14 and by -1 w.p. 0.5 * 0.6 * 0.3 = 0.09, so mean 0.05 and variance 0.2275.
    # A task mean averages 9 n runs (3 models x R = 3); the mean of the 80 task means has
    # variance (60 * 0.2275 / 9 + 20 * 0.2275 / 18) / 80^2, so the 90% half-width is about 1.645 * 0.016628.
    hw, est = ps.simulate(counts, 3, 0.5, 0.3, 0.10, 1e-9, 1e-9, np.random.default_rng(4), boot, 300)
    assert abs(est.mean() - 0.05) < 0.005
    assert abs(np.median(hw) / (1.645 * 0.016628) - 1) < 0.1


def test_counts_from_matrix_and_design_rule(monkeypatch):
    matrix = {"tasks": [
        {"C1": True, "C4": True, "projected_main_m1": 2, "projected_main_m2": 3},
        {"C1": True, "C4": False, "projected_main_m1": 0, "projected_main_m2": 0},
        {"C1": False, "C4": True, "projected_main_m1": 0, "projected_main_m2": 0},
        {"C1": True, "C4": True, "projected_main_m1": 1, "projected_main_m2": 1}]}
    assert ps.main_tier_counts(matrix) == {1: [2, 1], 2: [3, 1]}
    # a tiny grid: with many tasks the start design meets a loose target; with an impossible target none does
    for name, val in (("P1", (0.5,)), ("QB", (0.3,)), ("DELTA", (0.05,)), ("SD_TASK", (1.0,)), ("SD_INST", (0.5,))):
        monkeypatch.setattr(ps, name, val)
    counts = {1: [1] * 150, 2: [2] * 150}
    monkeypatch.setattr(ps, "TARGET", 0.5)
    res = ps.run_grid(counts, n_rep=20)
    assert res["rule_design"] == {"m": 1, "R": 3} and len(res["designs"]) == 6
    monkeypatch.setattr(ps, "TARGET", 1e-6)
    assert ps.run_grid(counts, n_rep=20)["rule_design"] is None
