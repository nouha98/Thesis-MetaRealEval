"""Feature 1 (protocol 10.19 §8): precision input for RQ1-S from the stored RQ1 witness run, read-only.

    python scripts/f1_precision_input.py --witness results_tier2_ext/witness/full \
        --p-verdicts results_tier2_ext/coupling/full_v2 --out results_tier2_ext/sites/precision \
        [--draft results_tier2_ext/sites/draft_eval_freia_py311.json] \
        [--site-yield 0.8 0.7 0.75 --confirm-share 0.6 --s 12]      # after the pilot (10.19 §8)

For each RQ1 robustness population (with the explicit P verdicts of 10.16), the per-task
whole-source − operator differences: number of paired tasks, their SD, the mean within-task
binomial variance and the between-task variance. From these it projects the 90% half-width of
the S2 − W contrast for S2 groups per task g ∈ {6, 12, 24} and between-task heterogeneity
c ∈ {0.5, 1, 1.5} × that of W − O, and says whether a half-width ≤ δ is reachable. No outcome of
Feature 1 enters: only the stored RQ1 data. The analysis functions are imported from
``analyze_rq1_witness.py``, which is not changed.

``--draft`` (a site draft of the evaluation tasks): every population is also restricted to the
tasks with at least one LLMorpheus-kind site, the only tasks on which S2 − W can exist (review of
2026-12-24). Reported: the counts, the decomposition and projection on that set, the paired tasks
without a site and their W − O mean (a preview of the selection check), and the largest |estimate|
that could still read as practically equivalent (δ − half-width). Within each population, the W − O
mean of the tasks with a site minus that of the tasks without one, with a 95% bootstrap CI (tasks
resampled within each set; B = 2,000, seed 20261224).

Tasks whose reference does not pass P in the coupling run (the reference row of its
``detection.json``) are left out of every population, as 10.19 §6 leaves such tasks out of the
analysis: their P verdicts cannot judge a kill. They are listed in the output.

Populations: the five of ``analyze_rq1_witness.POPULATIONS`` and ``all_unfiltered`` (every group
with a verdict, whatever its historical equivalence verdict; defined here, the imported script is
not changed). The 10.19 ladder maps onto them as: confirmed = ``primary``; all groups with the
filter = ``historical``; all groups without a filter = ``all_unfiltered``.

``--site-yield`` (after the pilot; one value per model: the share of S2 units with an ok option)
and ``--confirm-share`` (the share of S2 groups confirmed on the supported development tasks):
the expected number of primary tasks, Σ_t [1 − Π_m (1 − q_m · c)^k_t] over the paired tasks with a
site (k_t = min(S, primary sites of t)), and the half-width at that number. Yield and
confirmation only; no kill outcome.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics as st
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_rq1_witness as arw  # noqa: E402

LLMORPHEUS = ("cond", "loop", "loop_comp", "cond_comp", "call")
POPULATIONS = {**arw.POPULATIONS, "all_unfiltered": lambda g, sup: True}
SEED, N_BOOT = 20261224, 2000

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


def reference_fails_p(coupling_dir: Path) -> dict:
    """Tasks of the coupling run by the P result of their reference row: {"fails": [...], "not_checked": [...]}."""
    fails, unchecked = [], []
    for p in sorted(coupling_dir.glob("*/detection.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        ref = next((x for x in d.get("programs", []) if x.get("kind") == "reference"), None)
        if ref is None or ref.get("p_passed_all") is None:
            unchecked.append(d["task"])
        elif ref["p_passed_all"] is False:
            fails.append(d["task"])
    return {"fails": fails, "not_checked": unchecked}


def task_diffs(per: dict) -> dict:
    """{task: W − O kill rate} for the tasks with both sources."""
    out = {}
    for t, v in per.items():
        w, o = v.get("llm_whole"), v.get("operator")
        if w and o:
            out[t] = sum(w) / len(w) - sum(o) / len(o)
    return out


def selection_difference(with_site: list, without_site: list) -> dict:
    """Mean W − O with a site minus without one; 95% CI from resampling tasks within each set."""
    if len(with_site) < 2 or len(without_site) < 2:
        return {"estimate": None, "ci95": None}
    rng = random.Random(SEED)
    boots = sorted(st.mean(rng.choices(with_site, k=len(with_site))) - st.mean(rng.choices(without_site, k=len(without_site)))
                   for _ in range(N_BOOT))
    return {"estimate": st.mean(with_site) - st.mean(without_site),
            "ci95": [boots[int(0.025 * N_BOOT)], boots[int(0.975 * N_BOOT) - 1]]}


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


def with_projection(d: dict, n: Optional[int] = None) -> dict:
    """``d`` plus the projected half-widths at n tasks (default: its own paired tasks)."""
    n = d["paired_tasks"] if n is None else n
    if d.get("paired_tasks", 0) < 2 or n < 2:
        return d
    proj = project(d, n)
    d["projected_half_width_90"] = proj
    d["delta_reachable_at_c1"] = {g: proj[f"c1.0_g{g}"] <= DELTA for g in GROUPS}
    d["detectable_95_at_c1_g12"] = round(proj["c1.0_g12"] / Z90 * 1.959964, 4)
    d["max_abs_estimate_for_equivalence_c1_g12"] = round(max(DELTA - proj["c1.0_g12"], 0.0), 4)
    return d


def site_tasks(draft: dict) -> dict[str, int]:
    """{task: number of primary-draw sites} for the tasks with at least one LLMorpheus-kind site."""
    out = {}
    for t, r in draft["tasks"].items():
        if any(x["kind"] in LLMORPHEUS for x in r["sites"]):
            out[t] = len(r["draws"]["primary"])
    return out


def expected_tasks(k: list[int], site_yield: list[float], confirm: float) -> float:
    """Expected number of tasks with at least one confirmed S2 group (independent units)."""
    total = 0.0
    for kt in k:
        miss = 1.0
        for q in site_yield:
            miss *= (1.0 - q * confirm) ** kt
        total += 1.0 - miss
    return total


def analyse(results: list[dict], p_verdicts: dict, draft: Optional[dict] = None, site_yield=None,
            confirm: float = 1.0, s: int = 12) -> dict:
    res = {"delta": DELTA, "populations": {}}
    sites = site_tasks(draft) if draft is not None else None
    if sites is not None:
        res["draft_tasks"], res["draft_tasks_with_site"] = len(draft["tasks"]), len(sites)
        res["witness_tasks_with_site"] = sum(r["task"] in sites for r in results)
    for name, member in POPULATIONS.items():
        per = per_task_rates(results, member, lambda t, g: arw.stored_or_p(t, g, p_verdicts))
        d = with_projection(decompose(per))
        if sites is not None:
            ws = with_projection(decompose({t: v for t, v in per.items() if t in sites}))
            ns = decompose({t: v for t, v in per.items() if t not in sites})
            d["with_site"] = ws
            d["without_site"] = {k: ns.get(k) for k in ("paired_tasks", "mean_w_minus_o")}
            diffs = task_diffs(per)
            d["with_minus_without_site"] = selection_difference([x for t, x in diffs.items() if t in sites],
                                                                [x for t, x in diffs.items() if t not in sites])
            if site_yield and ws.get("paired_tasks", 0) >= 2:
                paired = [t for t, v in per.items() if t in sites and v.get("llm_whole") and v.get("operator")]
                n_exp = expected_tasks([min(s, sites[t]) for t in paired], site_yield, confirm)
                d["expected_primary"] = with_projection(dict(ws), max(int(n_exp), 2)) | {
                    "expected_tasks": round(n_exp, 1), "s": s, "site_yield": site_yield, "confirm_share": confirm}
        res["populations"][name] = d
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--witness", type=Path, required=True)
    ap.add_argument("--p-verdicts", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--draft", type=Path, help="site draft of the evaluation tasks (restricts to tasks with a site)")
    ap.add_argument("--site-yield", type=float, nargs="+", help="after the pilot: per model, share of S2 units with an ok option")
    ap.add_argument("--confirm-share", type=float, default=1.0, help="after the pilot: share of S2 groups confirmed")
    ap.add_argument("--s", type=int, default=12, help="sites per task for the expected-task projection")
    args = ap.parse_args(argv)
    if args.site_yield and not args.draft:
        raise SystemExit("ERROR: --site-yield needs --draft")
    results = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(args.witness.glob("*/witness.json"))]
    if not results:
        raise SystemExit(f"ERROR: no */witness.json under {args.witness}")
    p_verdicts, info = arw.load_p_verdicts(args.p_verdicts)
    refs = reference_fails_p(args.p_verdicts)
    excluded = sorted(r["task"] for r in results if r["task"] in set(refs["fails"]))
    results = [r for r in results if r["task"] not in set(excluded)]
    draft = json.loads(args.draft.read_text(encoding="utf-8")) if args.draft else None
    res = analyse(results, p_verdicts, draft, args.site_yield, args.confirm_share, args.s)
    res.update(witness=args.witness.as_posix(), p_verdicts=info, tasks=len(results),
               tasks_excluded_reference_fails_p=excluded, reference_not_checked=refs["not_checked"],
               authoritative=all(r.get("gated") for r in results))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "precision_input.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(f"left out, reference fails P in the coupling run: {excluded or 'none'}; "
          f"reference row missing: {len(refs['not_checked'])} tasks")
    if draft is not None:
        print(f"draft: {res['draft_tasks']} tasks, {res['draft_tasks_with_site']} with an LLMorpheus-kind site; "
              f"witness tasks with a site: {res['witness_tasks_with_site']} of {len(results)}")

    def line(label, d):
        if "sd" not in d:
            return f"{label}: n={d.get('paired_tasks')}"
        return (f"{label}: n={d['paired_tasks']} mean W-O={d['mean_w_minus_o']:.3f} SD={d['sd']:.3f} between={d['var_between']:.4f} "
                f"within={d['var_within']:.4f} hw90(c=1,g=12)={d['projected_half_width_90']['c1.0_g12']:.3f} "
                f"max|est| for equivalence={d['max_abs_estimate_for_equivalence_c1_g12']:.3f} "
                f"reachable={d['delta_reachable_at_c1']}")

    for name, d in res["populations"].items():
        print(line(name, d))
        if "with_site" in d:
            print("  " + line("with a site", d["with_site"]))
            ns = d["without_site"]
            m = ns.get("mean_w_minus_o")
            print(f"  without a site: n={ns.get('paired_tasks')} mean W-O={'n/a' if m is None else f'{m:.3f}'}")
            sd_ = d["with_minus_without_site"]
            if sd_["estimate"] is not None:
                print(f"  with minus without a site: {sd_['estimate']:.3f} [95% CI {sd_['ci95'][0]:.3f}, {sd_['ci95'][1]:.3f}]")
        if "expected_primary" in d:
            e = d["expected_primary"]
            print(f"  expected after the pilot: {e['expected_tasks']} tasks at S={e['s']}, "
                  f"hw90(c=1,g=12)={e['projected_half_width_90']['c1.0_g12']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
