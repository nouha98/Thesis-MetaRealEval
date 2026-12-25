"""Feature 1 (protocol 10.19 §7): RQ1-S endpoints from the joint evaluation, read-only.

    python scripts/analyze_rq1_sites.py --eval results_tier2_ext/sites/eval --draft <sites draft or sites_v1.json> \
        --s 6 --out results_tier2_ext/sites/analysis

Sources of a fault group (one group can count for several): ``O`` (operator), ``W`` (whole-source),
``S1`` / ``S2`` (a site member of that arm whose site is in the analysed draw). Populations
(the ladder): ``confirmed`` (supported task, replayed API-visible valid-domain witness),
``all_filtered`` (re-run historical filter says non-equivalent), ``all_unfiltered``. Every group
needs a P verdict; a group without one is counted per population and left out.

* Primary: S2 − W per task (the change in the operator gap; the operator rate cancels), on the
  tasks where S2, W and O all have groups; equal task weights; task-cluster bootstrap.
* Secondary (Holm over the four, within each population), each in the same population as the
  primary but on its own tasks:
  - S1 − S2 paired by site: unit = a primary-draw site at which both arms have at least one group
    with a P verdict; per site, the S1 kill rate minus the S2 kill rate over the groups at that site
    (a group with members of both arms counts in both); the site differences are averaged within
    the task (equal site weights), then over tasks (equal task weights); the bootstrap resamples
    tasks, so a task's sites stay together;
  - S1 − O, S2 − O, S1 − W: per-task kill-rate differences on the tasks where both sources have
    groups, equal task weights.
  W − O on the primary's tasks is the reference.
* Sensitivities: first-attempt W; kind-matched W; "+ py_expr"; without comprehension sites;
  without flagged groups; site first-attempt; pooled group-level rates.
* Selection check: W − O on the analysis tasks, on all tasks with W and O, and on those left out.
* Enriched draw, separately: site groups at enriched sites vs operator groups edited inside them.
* Reading (10.17 §20 order): materially different, then practically equivalent, then different but
  small, else inconclusive (δ = 0.0575); the reading under 0.046 is printed next to it.
* Headline and ladder (10.19 §7): the confirmed population is always the headline. A population
  shows a direction only if its 95% CI excludes 0. A directional conclusion is drawn only if the
  confirmed population shows one and no other population shows the opposite one; readings of the
  other populations are reported as secondary and never replace the headline.
* Description of kills (never a filter): per source, the share of killed groups that fail every
  P test (the universal-test-failure proxy, not a crash measure) and the share in which some
  failing test ended with an exception other than an assertion failure.

Wording (10.19 §9): S2 − W compares two generation *procedures*; only S1 − S2 isolates a factor.
"""

from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, Optional

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from meta_real_eval.analysis.statistics import holm  # noqa: E402

SEED, N_BOOT, DELTA = 20261224, 2000, 0.0575
DELTA_20 = 0.046          # 20% of -0.230: the reading under this margin is printed next to the main one (10.19 §7)
EQUIV = ("no_divergence", "no_testable_inputs", "ast_identical")
LLMORPHEUS = ("cond", "loop", "loop_comp", "cond_comp", "call")
COMP = ("loop_comp", "cond_comp")


# ---------------------------------------------------------------------------
# populations and sources
# ---------------------------------------------------------------------------

def confirmed(g: dict, task: dict) -> bool:
    w = g.get("witness") or {}
    return bool((task.get("support") or {}).get("supported")) and w.get("outcome") == "distinguished" \
        and w.get("level") == "api_visible" and w.get("domain") == "valid" and (w.get("replay") or {}).get("confirmed", False)


def filter_nonequivalent(g: dict, task: dict) -> bool:
    """The re-run historical filter says non-equivalent. A missing check or a check that errored is no
    verdict, so the group is not in this population (it stays in ``all_unfiltered``)."""
    e = g.get("equivalence")
    return e is not None and not str(e).startswith("error") and e not in EQUIV


POPULATIONS = {
    "confirmed": confirmed,
    "all_filtered": filter_nonequivalent,
    "all_unfiltered": lambda g, t: True,
}


class Spec:
    """Which members make a group count for which source (main analysis or a sensitivity)."""

    def __init__(self, draws: dict, site_kind: dict, *, s: int, extension=False, no_comp=False,
                 w_first_attempt=False, w_kind_matched=False, site_first_attempt=False, no_flagged=False,
                 draw="primary"):
        self.site_kind, self.no_comp = site_kind, no_comp
        self.w_first, self.w_kind, self.s_first, self.no_flagged = w_first_attempt, w_kind_matched, site_first_attempt, no_flagged
        self.draw_sites = {}
        for t, d in draws.items():
            ids = list(d["primary"][:s]) if draw == "primary" else list(d[draw])
            if extension:
                ids += list(d["extension"])
            self.draw_sites[t] = set(ids)

    def sources(self, task: str, g: dict) -> set[str]:
        if self.no_flagged and any((g.get("flags") or {}).get(k) for k in ("unbound_name", "unknown_self_attr")):
            return set()
        out = set()
        for m in g["members"]:
            src = m.get("source")
            if src == "operator":
                out.add("O")
            elif src == "llm_whole":
                if self.w_first and m.get("attempt") != 1:
                    continue
                if self.w_kind and g.get("edit_kind") not in LLMORPHEUS:
                    continue
                out.add("W")
            elif src == "llm_site":
                sid = m.get("site_id")
                if sid not in self.draw_sites.get(task, ()):
                    continue
                if self.no_comp and self.site_kind.get((task, sid)) in COMP:
                    continue
                if self.s_first and m.get("attempt") != 1:
                    continue
                out.add(m["arm"])
        return out


def task_rates(evals: list[dict], pop: Callable, spec: Spec) -> tuple[dict, Counter]:
    """{task: {source: [killed, ...]}} and the count of groups left out for lack of a P verdict."""
    per, no_verdict = {}, Counter()
    for t in evals:
        for g in t["groups"]:
            if not pop(g, t):
                continue
            srcs = spec.sources(t["task"], g)
            if not srcs:
                continue
            k = (g.get("p") or {}).get("killed")
            if k is None:
                no_verdict[(g.get("p") or {}).get("missing_reason") or "no_p"] += 1
                continue
            for s in srcs:
                per.setdefault(t["task"], {}).setdefault(s, []).append(bool(k))
    return per, no_verdict


def site_rates(evals: list[dict], pop: Callable, spec: Spec) -> dict:
    """{task: {site_id: {arm: [killed, ...]}}} for the paired-by-site S1 − S2 contrast."""
    per = {}
    for t in evals:
        for g in t["groups"]:
            k = (g.get("p") or {}).get("killed")
            if k is None or not pop(g, t):
                continue
            for m in g["members"]:
                if m.get("source") != "llm_site" or m.get("site_id") not in spec.draw_sites.get(t["task"], ()):
                    continue
                if spec.no_comp and spec.site_kind.get((t["task"], m["site_id"])) in COMP:
                    continue
                cell = per.setdefault(t["task"], {}).setdefault(m["site_id"], {}).setdefault(m["arm"], {})
                cell[g["group_id"]] = bool(k)                     # a group counts once per site and arm
    return {t: {sid: {a: list(v.values()) for a, v in arms.items()} for sid, arms in sites.items()} for t, sites in per.items()}


# ---------------------------------------------------------------------------
# estimates
# ---------------------------------------------------------------------------

def rate(xs: list[bool]) -> float:
    return sum(xs) / len(xs)


def bootstrap(per_task: dict) -> dict:
    if not per_task:
        return {"estimate": None, "ci95": None, "ci90": None, "p": None, "n_tasks": 0}
    x = np.array([per_task[t] for t in sorted(per_task)], dtype=float)
    boots = x[np.random.default_rng(SEED).integers(0, len(x), size=(N_BOOT, len(x)))].mean(1)
    pct = lambda q: float(np.percentile(boots, q))  # noqa: E731
    p = float(min(1.0, 2 * min((boots <= 0).mean(), (boots >= 0).mean())))
    return {"estimate": float(x.mean()), "ci95": [pct(2.5), pct(97.5)], "ci90": [pct(5), pct(95)], "p": p,
            "p_text": f"< {1 / N_BOOT:g}" if p == 0 else f"{p:.4f}", "n_tasks": len(x)}


def excludes_zero(b: dict) -> bool:
    return b["ci95"] is not None and (b["ci95"][0] > 0 or b["ci95"][1] < 0)


def reading(b: dict, delta: float = DELTA) -> Optional[str]:
    """10.19 §7, checked in the order of 10.17 §20 (as ``analyze_rq5.reading``; comparisons with ±δ
    strict): the 95% CI excludes 0 and the estimate lies outside ±δ; then the 90% CI inside ±δ; then
    the 95% CI excludes 0 (estimate inside ±δ); else inconclusive. A result that is both practically
    equivalent and different-but-small is reported as practically equivalent."""
    if b["estimate"] is None:
        return None
    if excludes_zero(b) and abs(b["estimate"]) > delta:
        return "materially different"
    if -delta < b["ci90"][0] and b["ci90"][1] < delta:
        return "practically equivalent"
    return "different but small" if excludes_zero(b) else "inconclusive"


def direction(b: dict) -> Optional[int]:
    """+1 / −1 if the 95% CI excludes 0 (the sign of the estimate), 0 if it does not, None without an estimate."""
    if b.get("estimate") is None:
        return None
    return (1 if b["estimate"] > 0 else -1) if excludes_zero(b) else 0


def ladder(populations: dict, headline: str = "confirmed") -> dict:
    """The headline is the confirmed population's primary reading, always. A population that does not
    exclude 0 shows no direction; it neither supports nor contradicts. Agreement: "population-dependent"
    if two populations show opposite directions, "consistent" if at least one shows a direction and
    none shows the opposite, "no direction" if none shows one. A directional conclusion needs the
    headline population to show a direction and no population to show the opposite."""
    dirs = {n: direction(p["primary"]) for n, p in populations.items()}
    shown = {d for d in dirs.values() if d}
    agreement = "population-dependent" if len(shown) > 1 else ("consistent" if shown else "no direction")
    head = populations[headline]["primary"]
    conclusion = dirs[headline] if dirs[headline] and agreement == "consistent" else None
    return {"headline": {"population": headline, **_short(head)}, "directions": dirs, "agreement": agreement,
            "directional_conclusion": conclusion,
            "secondary_readings": {n: p["primary"].get("reading") for n, p in populations.items() if n != headline}}


def contrast(per: dict, x: str, y: str, need: tuple = ()) -> dict:
    tasks = [t for t, v in per.items() if v.get(x) and v.get(y) and all(v.get(n) for n in need)]
    d = {t: rate(per[t][x]) - rate(per[t][y]) for t in tasks}
    b = bootstrap(d)
    b.update(contrast=f"{x} - {y}", mean_x=st.mean(rate(per[t][x]) for t in tasks) if tasks else None,
             mean_y=st.mean(rate(per[t][y]) for t in tasks) if tasks else None,
             groups_x=sum(len(per[t][x]) for t in tasks), groups_y=sum(len(per[t][y]) for t in tasks),
             zero_tasks=sum(v == 0 for v in d.values()), tasks=sorted(tasks))
    b["reading"] = reading(b)
    b["reading_20pct"] = reading(b, DELTA_20)
    return b


def paired_by_site(sites: dict) -> dict:
    per_task = {}
    for t, ss in sites.items():
        diffs = [rate(a["S1"]) - rate(a["S2"]) for a in ss.values() if a.get("S1") and a.get("S2")]
        if diffs:
            per_task[t] = st.mean(diffs)
    b = bootstrap(per_task)
    b.update(contrast="S1 - S2 (paired by site)",
             sites=sum(1 for ss in sites.values() for a in ss.values() if a.get("S1") and a.get("S2")))
    b["reading"] = reading(b)
    b["reading_20pct"] = reading(b, DELTA_20)
    return b


def pooled(per: dict, tasks: list[str], src: str) -> Optional[float]:
    xs = [k for t in tasks for k in per[t].get(src, [])]
    return rate(xs) if xs else None


def _short(c: dict) -> dict:
    return {k: c.get(k) for k in ("contrast", "estimate", "ci95", "ci90", "p_text", "n_tasks", "reading", "reading_20pct")}


def kill_description(evals, pop, spec: "Spec", tasks: list[str]) -> dict:
    """Per source, over the killed groups on ``tasks`` (pooled, descriptive): how many fail every P test
    (the universal-test-failure proxy) and how many have a failing test that ended with an exception
    other than an assertion failure (fresh run, ``failure_types``). Neither is a crash rate."""
    want, out = set(tasks), {}
    for t in evals:
        if t["task"] not in want:
            continue
        for g in t["groups"]:
            p = g.get("p") or {}
            if p.get("killed") is not True or not pop(g, t):
                continue
            for s in spec.sources(t["task"], g):
                c = out.setdefault(s, Counter())
                c["killed"] += 1
                c["fails_every_test"] += bool(p.get("fails_every_test"))
                c["some_exception"] += bool((p.get("failure_types") or {}).get("exception"))
                c["no_failure_types"] += "failure_types" not in p
    return {s: {**dict(c), "share_fails_every_test": c["fails_every_test"] / c["killed"],
                "share_some_exception": c["some_exception"] / c["killed"]} for s, c in sorted(out.items())}


def analyse_population(evals, pop, draws, site_kind, s) -> dict:
    main = Spec(draws, site_kind, s=s)
    per, missing = task_rates(evals, pop, main)
    prim = contrast(per, "S2", "W", need=("O",))
    tasks = prim["tasks"]
    secondary = {"S1-S2_by_site": paired_by_site(site_rates(evals, pop, main)),
                 "S1-O": contrast(per, "S1", "O"), "S2-O": contrast(per, "S2", "O"), "S1-W": contrast(per, "S1", "W")}
    adj = holm({k: v["p"] for k, v in secondary.items() if v["p"] is not None})
    for k, v in secondary.items():
        v["holm"] = adj.get(k)
    sub = {t: per[t] for t in tasks}
    reference = contrast(sub, "W", "O")
    all_wo = contrast(per, "W", "O")
    left = {t: v for t, v in per.items() if t not in set(tasks)}
    sens = {}
    for name, kw in {"w_first_attempt": {"w_first_attempt": True}, "w_kind_matched": {"w_kind_matched": True},
                     "plus_py_expr": {"extension": True}, "no_comprehension_sites": {"no_comp": True},
                     "no_flagged": {"no_flagged": True}, "site_first_attempt": {"site_first_attempt": True}}.items():
        p2, _ = task_rates(evals, pop, Spec(draws, site_kind, s=s, **kw))
        sens[name] = _short(contrast(p2, "S2", "W", need=("O",)))
    enr_spec = Spec(draws, site_kind, s=s, draw="enriched")
    enr = enriched_within_site(evals, pop, enr_spec)
    return {
        "groups_without_p_verdict": dict(missing),
        "primary": prim, "secondary": secondary, "reference_W-O_same_tasks": _short(reference),
        "selection_check": {"analysis_tasks": _short(reference), "all_tasks_with_W_and_O": _short(all_wo),
                            "left_out_tasks": _short(contrast(left, "W", "O"))},
        "pooled_rates_on_analysis_tasks": {s_: pooled(per, tasks, s_) for s_ in ("O", "W", "S1", "S2")},
        "kill_description_on_analysis_tasks": kill_description(evals, pop, main, tasks),
        "sensitivities": sens, "enriched": enr,
    }


def enriched_within_site(evals, pop, spec: Spec) -> dict:
    """Site groups at enriched sites (both arms pooled) vs operator groups whose edit lies inside one of them."""
    per = {}
    for t in evals:
        spans = {d["site_id"]: (d["start"], d["end"]) for d in t.get("_sites", [])}
        enr = {sid: spans[sid] for sid in spec.draw_sites.get(t["task"], ()) if sid in spans}
        if not enr:
            continue
        for g in t["groups"]:
            k = (g.get("p") or {}).get("killed")
            if k is None or not pop(g, t):
                continue
            if any(m.get("source") == "llm_site" and m.get("site_id") in enr for m in g["members"]):
                per.setdefault(t["task"], {}).setdefault("LLM", []).append(bool(k))
            es = g.get("edit_spans")
            if "operator" in g["sources"] and es and any(all(a <= x and y <= b for x, y in es) for a, b in enr.values()):
                per.setdefault(t["task"], {}).setdefault("O", []).append(bool(k))
    return _short(contrast(per, "LLM", "O"))


def analyse(evals: list[dict], draft: dict, s: int) -> dict:
    # a task whose reference does not pass P (or has no P verdict) cannot judge kills: left out and listed
    excluded = sorted(e["task"] for e in evals if "reference_p" in e and (e["reference_p"] or {}).get("killed") is not False)
    evals = [e for e in evals if e["task"] not in set(excluded)]
    draws = {t: r["draws"] for t, r in draft["tasks"].items()}
    site_kind = {(t, d["site_id"]): d["kind"] for t, r in draft["tasks"].items() for d in r["sites"]}
    for e in evals:                                         # site spans for the enriched within-site comparison
        e["_sites"] = draft["tasks"].get(e["task"], {}).get("sites", [])
    res = {"delta": DELTA, "delta_20pct": DELTA_20, "s": s, "tasks": len(evals), "tasks_excluded_reference_fails_p": excluded, "populations": {}}
    for name, pop in POPULATIONS.items():
        res["populations"][name] = analyse_population(evals, pop, draws, site_kind, s)
    res["ladder"] = ladder(res["populations"])
    for e in evals:
        e.pop("_sites", None)
    return res


def report_lines(res: dict) -> list[str]:
    L = [f"# RQ1-S (Feature 1): S = {res['s']}, δ = {res['delta']}, {res['tasks']} tasks", "",
         "S2 − W compares two generation procedures; only S1 − S2 isolates a factor (the instruction paragraph; system prompt, context, format and settings are the same).", "",
         f"| population | contrast | estimate | 95% CI | 90% CI | p | tasks | reading | reading at δ = {res['delta_20pct']} |",
         "|---|---|---|---|---|---|---|---|---|"]
    f = lambda x: "n/a" if x is None else f"{x:.3f}"  # noqa: E731
    ci = lambda c: "n/a" if not c else f"[{c[0]:.3f}, {c[1]:.3f}]"  # noqa: E731
    for name, p in res["populations"].items():
        rows = [p["primary"]] + list(p["secondary"].values()) + [p["reference_W-O_same_tasks"]]
        for c in rows:
            L.append(f"| {name} | {c['contrast']} | {f(c['estimate'])} | {ci(c['ci95'])} | {ci(c['ci90'])} | "
                     f"{c.get('p_text', 'n/a')} | {c['n_tasks']} | {c.get('reading') or ''} | {c.get('reading_20pct') or ''} |")
    lad = res["ladder"]
    h = lad["headline"]
    concl = {1: "S2 above W", -1: "S2 below W", None: "none"}[lad["directional_conclusion"]]
    L += ["", f"Headline (confirmed population): {h.get('reading')} (estimate {f(h.get('estimate'))}, "
              f"95% CI {ci(h.get('ci95'))}, {h.get('n_tasks')} tasks).",
          f"Ladder: {lad['agreement']}; directions {lad['directions']}; directional conclusion: {concl}.",
          f"Secondary readings (never replace the headline): {lad['secondary_readings']}"]
    return L


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--eval", type=Path, required=True)
    ap.add_argument("--draft", type=Path, required=True)
    ap.add_argument("--s", type=int, required=True, choices=(6, 9, 12))
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")      # δ and − on a cp1252 console
    evals = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(args.eval.glob("*/evaluation.json"))]
    if not evals:
        raise SystemExit(f"ERROR: no */evaluation.json under {args.eval}")
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    res = analyse(evals, draft, args.s)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "rq1_sites.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    (args.out / "rq1_sites.md").write_text("\n".join(report_lines(res)) + "\n", encoding="utf-8")
    print("\n".join(report_lines(res)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
