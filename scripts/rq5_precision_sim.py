"""RQ5 precision simulation (decisions 10.17 §9; after Phase 2, before the pilot; no repair outcome is used).

    python scripts/rq5_precision_sim.py --matrix results_tier2_ext/rq5/criteria_matrix.json \
        --out results_tier2_ext/rq5/precision

Simulates the primary endpoint (A - B in restoration pass on main-tier instances) on the real main-tier tasks and
their instance counts, over the grid of 10.17 §9, and reports the 90% CI half-width for each design m (groups per
source per task) in {1, 2} and R (runs) in {2, 3, 4}. The CI is the task-cluster percentile bootstrap of the
analysis (10.17 §8): task means over instances, models and runs, then the mean over tasks.

Data model per instance-run, on the logit scale: eta = u_task + v_instance + gamma_model, with u ~ N(0, sd_task^2),
v ~ N(0, sd_inst^2) and fixed model effects GAMMA. The shared call 1 passes with logistic(a1 + eta). If it fails,
B passes in calls 2-5 with logistic(aB + eta) and A with logistic(aA + eta), independently given eta. The intercepts
are calibrated so that the marginal rates equal the grid values: p1, qB and qB + delta. Y = call 1 passes or the
arm passes later. The Phase 2 counts are not final (10.17 §14): Phase 3 can add exception-type kills and drop kills
that do not reproduce, so the decision is re-checked if the main tier changes beyond the margin.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit

from meta_real_eval.core.provenance import write_run_manifest

P1 = (0.3, 0.5, 0.7)              # marginal pass rate of the shared call 1
QB = (0.2, 0.4)                   # B's later success, given call 1 fails
DELTA = (0.0, 0.05, 0.10)         # A minus B in later success, given call 1 fails
SD_TASK = (0.5, 1.0, 1.5)
SD_INST = (0.5, 1.0)
M, R = (1, 2), (2, 3, 4)
START, ESCALATION = (1, 3), ((2, 3), (2, 4))   # 10.17 §9 rule: m first, then R
GAMMA = (-0.5, 0.0, 0.5)          # three panel models (fixed effects; a choice, stated in the report)
TARGET, LEVEL, B_BOOT, N_REP, SEED = 0.04, 0.90, 2000, 200, 20261218

_GH_X, _GH_W = np.polynomial.hermite_e.hermegauss(80)   # nodes for E over N(0, 1)
_GH_W = _GH_W / _GH_W.sum()


def marginal_rate(alpha: float, sd: float) -> float:
    """Mean of logistic(alpha + gamma + Z), Z ~ N(0, sd^2), over the models."""
    return float(np.mean([np.sum(_GH_W * expit(alpha + g + sd * _GH_X)) for g in GAMMA]))


def calibrate(rate: float, sd: float) -> float:
    return brentq(lambda a: marginal_rate(a, sd) - rate, -40.0, 40.0, xtol=1e-10)


def main_tier_counts(matrix: dict) -> dict[int, list[int]]:
    """Instances per main-tier task (C1 and C4) for each m, from the Phase 2 projections."""
    tasks = [r for r in matrix["tasks"] if r["C1"] and r["C4"]]
    return {1: [r["projected_main_m1"] for r in tasks], 2: [r["projected_main_m2"] for r in tasks]}


def simulate(counts: list[int], runs: int, p1: float, qb: float, delta: float, sd_task: float, sd_inst: float,
             rng: np.random.Generator, boot: np.ndarray, n_rep: int) -> tuple[np.ndarray, np.ndarray]:
    """Half-widths and point estimates of A - B for n_rep simulated studies (one value per study)."""
    counts = np.asarray(counts)
    n_tasks, n_models = len(counts), len(GAMMA)
    task_of_inst = np.repeat(np.arange(n_tasks), counts)
    per_inst = n_models * runs
    inst = np.repeat(np.arange(task_of_inst.size), per_inst)            # sorted by task
    gamma = np.tile(np.repeat(np.asarray(GAMMA), runs), task_of_inst.size)
    sd = math.hypot(sd_task, sd_inst)
    a1, ab, aa = calibrate(p1, sd), calibrate(qb, sd), calibrate(qb + delta, sd)
    eta = (rng.normal(0.0, sd_task, (n_rep, n_tasks))[:, task_of_inst[inst]]
           + rng.normal(0.0, sd_inst, (n_rep, task_of_inst.size))[:, inst] + gamma)
    call1 = rng.random(eta.shape) < expit(a1 + eta)
    y_b = call1 | (rng.random(eta.shape) < expit(ab + eta))
    y_a = call1 | (rng.random(eta.shape) < expit(aa + eta))
    diff = y_a.astype(float) - y_b.astype(float)
    starts = np.concatenate(([0], np.cumsum(counts * per_inst)[:-1]))
    task_means = np.add.reduceat(diff, starts, axis=1) / (counts * per_inst)  # (n_rep, n_tasks)
    boot_means = task_means @ boot.T / n_tasks                              # (n_rep, B)
    tail = (1.0 - LEVEL) / 2 * 100
    lo, hi = np.percentile(boot_means, [tail, 100 - tail], axis=1)
    return (hi - lo) / 2, task_means.mean(axis=1)


def run_grid(counts_by_m: dict[int, list[int]], n_rep: int = N_REP, seed: int = SEED) -> dict:
    n_tasks = len(counts_by_m[1])
    boot = np.random.default_rng(seed).multinomial(n_tasks, np.full(n_tasks, 1.0 / n_tasks), size=B_BOOT)
    cells = []
    grid = list(itertools.product(P1, QB, DELTA, SD_TASK, SD_INST))
    for (i, (p1, qb, d, st, si)), (j, (m, r)) in itertools.product(enumerate(grid),
                                                                   enumerate(itertools.product(M, R))):
        rng = np.random.default_rng([seed, i, j])
        hw, est = simulate(counts_by_m[m], r, p1, qb, d, st, si, rng, boot, n_rep)
        cells.append({"p1": p1, "qB": qb, "delta": d, "sd_task": st, "sd_inst": si, "m": m, "R": r,
                      "median_half_width": float(np.median(hw)), "p90_half_width": float(np.quantile(hw, 0.9)),
                      "mean_estimate": float(est.mean())})
    designs = []
    for m, r in itertools.product(M, R):
        hws = [c["median_half_width"] for c in cells if c["m"] == m and c["R"] == r]
        worst = max((c for c in cells if c["m"] == m and c["R"] == r), key=lambda c: c["median_half_width"])
        designs.append({"m": m, "R": r, "instances": int(sum(counts_by_m[m])), "instance_runs": int(sum(counts_by_m[m]) * len(GAMMA) * r),
                        "median_over_grid": float(np.median(hws)), "max_over_grid": float(max(hws)),
                        "share_cells_meeting_target": sum(h <= TARGET for h in hws) / len(hws),
                        "worst_cell": {k: worst[k] for k in ("p1", "qB", "delta", "sd_task", "sd_inst")}})
    by = {(d["m"], d["R"]): d for d in designs}
    chosen = next((dz for dz in (START, *ESCALATION) if by[dz]["median_over_grid"] <= TARGET), None)
    return {"tasks": n_tasks, "cells": cells, "designs": designs,
            "rule_design": None if chosen is None else {"m": chosen[0], "R": chosen[1]},
            "rule_note": ("first design in the order (1,3) -> (2,3) -> (2,4) whose median half-width over the grid "
                          "meets the target; the cost ceiling is checked after the pilot (10.17 §9, G5c)")}


def report_lines(res: dict) -> list[str]:
    lines = [f"# RQ5 precision simulation (decisions 10.17 §9)", "",
             f"*{res['tasks']} main-tier tasks (Phase 2 counts, not final); {N_REP} simulated studies per cell; "
             f"{LEVEL:.0%} task-cluster percentile bootstrap, B = {B_BOOT}; seed {SEED}; model effects {GAMMA} "
             f"(logit); target half-width <= {TARGET}.*", "",
             f"Grid: p1 {P1}, qB {QB}, delta {DELTA}, task SD {SD_TASK}, instance SD {SD_INST} "
             f"({len(P1) * len(QB) * len(DELTA) * len(SD_TASK) * len(SD_INST)} cells).", "",
             "| m | R | instances | instance-runs | median half-width over grid | max over grid | cells meeting target |",
             "|---|---|---|---|---|---|---|"]
    for d in res["designs"]:
        lines.append(f"| {d['m']} | {d['R']} | {d['instances']} | {d['instance_runs']} | {d['median_over_grid']:.4f} | "
                     f"{d['max_over_grid']:.4f} | {d['share_cells_meeting_target']:.0%} |")
    w = next(d for d in res["designs"] if (d["m"], d["R"]) == START)["worst_cell"]
    rd = res["rule_design"]
    verdict = ("none (pre-declared fallback: estimates without confirmatory claims)" if rd is None
               else "m = {m}, R = {R}".format(**rd))
    lines += ["", f"Worst cell for m = 1, R = 3: {w}.", "", f"**Design by the rule:** {verdict} -- {res['rule_note']}."]
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--matrix", type=Path, required=True, help="Phase 2 criteria_matrix.json")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--n-rep", type=int, default=N_REP)
    args = ap.parse_args(argv)
    matrix = json.loads(args.matrix.read_text(encoding="utf-8"))
    if not matrix.get("meta", {}).get("authoritative"):
        raise SystemExit("ERROR: the criteria matrix is not authoritative (no gate manifest); use the freia output")
    res = run_grid(main_tier_counts(matrix), n_rep=args.n_rep)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "precision_sim.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    lines = report_lines(res)
    (args.out / "precision_sim.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_run_manifest(args.out, stage="rq5_precision_sim", inputs={"criteria_matrix": args.matrix},
                       seeds={"simulation": SEED},
                       settings={"n_rep": args.n_rep, "bootstrap": B_BOOT, "level": LEVEL, "target": TARGET,
                                 "gamma": list(GAMMA)})
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
