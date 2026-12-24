"""Feature 1 (protocol 10.19 §8): precision input for RQ1-S from the stored RQ1 witness run, read-only.

    python scripts/f1_precision_input.py --witness results_tier2_ext/witness/full \
        --p-verdicts results_tier2_ext/coupling/full_v2 --out results_tier2_ext/sites/precision

For each RQ1 robustness population (with the explicit P verdicts of 10.16), the per-task
whole-source − operator differences: number of paired tasks, their SD, the mean within-task
binomial variance and the between-task variance. From these it projects the 90% half-width of
the S2 − W contrast for S2 groups per task g ∈ {6, 12, 24} and between-task heterogeneity
c ∈ {0.5, 1, 1.5} × that of W − O, and says whether a half-width ≤ δ is reachable. No outcome of
Feature 1 enters: only the stored RQ1 data. The analysis functions are imported from
``analyze_rq1_witness.py``, which is not changed.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_rq1_witness as arw  # noqa: E402

DELTA = 0.0575            # 25% of the corrected primary gap -0.230 (10.16, 10.19 §7)
Z90 = 1.6448536269514722
GROUPS = (6, 12, 24)
HETERO = (0.5, 1.0, 1.5)
P_ASSUMED = 0.5           # S2 kill rate assumed for its within-task variance (the worst case)


def per_task_rates(results: list[dict], member, verdict) -> dict:
    """{task: {source: [killed, ...]}} for one population."""
    per = {}
    for r in results:
        sup = r["support"]["supported"]
        for g in r["groups"]:
            if not member(g, sup):
                continue
            killed = verdict(r["task"], g)
            if killed is None:
                continue
            for s in arw.sources_of(g):
                per.setdefault(r["task"], {}).setdefault(s, []).append(bool(killed))
    return per


def decompose(per: dict) -> dict:
    """Paired W − O differences: n, mean, SD, within-task and between-task variance, W groups per task."""
    diffs, within, wvar, gw = [], [], [], []
    for v in per.values():
        w, o = v.get("llm_whole"), v.get("operator")
        if not w or not o:
            continue
        pw, po = sum(w) / len(w), sum(o) / len(o)
        diffs.append(pw - po)
        within.append(pw * (1 - pw) / len(w) + po * (1 - po) / len(o))
        wvar.append(pw * (1 - pw) / len(w))
        gw.append(len(w))
    if len(diffs) < 2:
        return {"paired_tasks": len(diffs)}
    var_tot = st.variance(diffs)
    var_within = st.mean(within)
    return {"paired_tasks": len(diffs), "mean_w_minus_o": st.mean(diffs), "sd": math.sqrt(var_tot),
            "var_total": var_tot, "var_within": var_within, "var_between": max(var_tot - var_within, 0.0),
            "w_within_var": st.mean(wvar), "w_groups_per_task_median": st.median(gw)}


def project(d: dict, n: int) -> dict:
    """Projected 90% half-width of S2 − W at n tasks."""
    out = {}
    for c in HETERO:
        for g in GROUPS:
            v = c * d["var_between"] + P_ASSUMED * (1 - P_ASSUMED) / g + d["w_within_var"]
            out[f"c{c}_g{g}"] = round(Z90 * math.sqrt(v / n), 4)
    return out


def analyse(results: list[dict], p_verdicts: dict) -> dict:
    res = {"delta": DELTA, "populations": {}}
    for name, member in arw.POPULATIONS.items():
        per = per_task_rates(results, member, lambda t, g: arw.stored_or_p(t, g, p_verdicts))
        d = decompose(per)
        if d["paired_tasks"] >= 2:
            proj = project(d, d["paired_tasks"])
            d["projected_half_width_90"] = proj
            d["delta_reachable_at_c1"] = {g: proj[f"c1.0_g{g}"] <= DELTA for g in GROUPS}
            d["detectable_95_at_c1_g12"] = round(proj["c1.0_g12"] / Z90 * 1.959964, 4)
        res["populations"][name] = d
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--witness", type=Path, required=True)
    ap.add_argument("--p-verdicts", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    results = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(args.witness.glob("*/witness.json"))]
    if not results:
        raise SystemExit(f"ERROR: no */witness.json under {args.witness}")
    p_verdicts, info = arw.load_p_verdicts(args.p_verdicts)
    res = analyse(results, p_verdicts)
    res.update(witness=args.witness.as_posix(), p_verdicts=info, tasks=len(results),
               authoritative=all(r.get("gated") for r in results))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "precision_input.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for name, d in res["populations"].items():
        if "sd" in d:
            print(f"{name}: n={d['paired_tasks']} SD={d['sd']:.3f} between={d['var_between']:.4f} "
                  f"within={d['var_within']:.4f} hw90(c=1,g=12)={d['projected_half_width_90']['c1.0_g12']:.3f} "
                  f"reachable={d['delta_reachable_at_c1']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
