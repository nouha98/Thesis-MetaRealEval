"""RQ5 analysis (decisions 10.17 §8, §20): the endpoints, after the submissions are frozen and graded.

    python scripts/analyze_rq5.py --out results_tier2_ext/rq5/main --manifest <frozen repair_instances_v1.json> \
        [--single-out results_tier2_ext/rq5/single] [--coupling results_tier2_ext/coupling/full_v2]

Reads <out>/graded/*.json, the unit files <out>/runs/... and the manifest; runs no code. Writes
<out>/analysis/rq5_analysis.{json,md}.

* Weights (§8): per task, the mean over models (equal weight) of the mean over instances of the mean over runs;
  then the mean over tasks, every task with equal weight. Contrasts are paired: the A − B difference is formed per
  unit (same instance, model and run) and then averaged in the same way.
* Bootstrap: tasks resampled with replacement, B = 2,000, seed 20261218; percentile 95% and 90% intervals from the
  same draws; the two-sided bootstrap p-value 2·min(P*(≤ 0), P*(≥ 0)) feeds Holm's method over the five secondary
  endpoints (§20). The paired Wilcoxon test on task means and the number of zero-difference tasks are checks.
* Missing grading (infrastructure) removes the unit from a contrast; the sensitivity counts it as a failure.
  No submission is a failure. A tampered test already fails in grading.
"""

from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_repair_instances import SUCCESS, strings_succeed  # noqa: E402
from grade_repair import call_tokens  # noqa: E402

from meta_real_eval.analysis.statistics import holm, wilcoxon_test  # noqa: E402

SEED, N_BOOT, DELTA = 20261218, 2000, 0.05
TOKEN_BUDGETS = (5_000, 10_000, 20_000, 40_000, 80_000, 160_000, 320_000)
NONE = {"none": True, "v": False, "p": False, "rest": False, "full": False, "overfit": False, "missing": False,
        "exact": False, "tampered": False, "gaming": [], "locality": None, "d": None, "g": None}


# ---------------------------------------------------------------------------
# loading
# ---------------------------------------------------------------------------

def outcome(grades: dict, k) -> dict:
    if k is None:
        return dict(NONE)
    r = grades[k]
    return {"none": False, "v": r["v_pass"], "p": r["p_pass"], "rest": r["restoration"], "full": r["full"],
            "overfit": r["v_pass"] and not r["p_pass"], "missing": r["missing"], "exact": r["exact"],
            "tampered": r["tampered"], "gaming": r["gaming"], "locality": r["locality"], "d": r["d"], "g": r["g"]}


def load(out: Path, manifest: dict) -> tuple[list, list, list]:
    insts = {i["instance_id"]: i for i in manifest["instances"]}
    ab, cs, base = [], [], []
    for f in sorted((out / "graded").glob("*.json")):
        t = json.loads(f.read_text(encoding="utf-8"))
        g = t["grades"]
        for iid, b in t["baselines"].items():
            base.append({"inst": insts[iid], "noop": g[b["noop"]], "revert": g[b["revert"]]})
        for u in t["units"]:
            inst = insts[u["instance_id"]]
            leaf = "C" if u["kind"] == "C" else inst["group_id"]
            unit = json.loads((out / "runs" / u["model"] / inst["task"] / leaf / f"run_{u['run']}.json")
                              .read_text(encoding="utf-8"))
            row = {"task": inst["task"], "instance": inst["instance_id"], "model": u["model"], "run": u["run"],
                   "inst": inst, "calls": unit["calls"], "overflow": unit["overflow"],
                   "sub_call": {a: (s or {}).get("call") for a, s in unit["submission"].items()}}
            if u["kind"] == "C":
                cs.append({**row, "C": outcome(g, u["submissions"]["C"])})
            else:
                ab.append({**row, "A": outcome(g, u["submissions"]["A"]), "B": outcome(g, u["submissions"]["B"]),
                           "single": outcome(g, u["single_shot"]),
                           "c1_vpass": bool(unit["calls"]) and bool(unit["calls"][0]["v_pass"])})
    return ab, cs, base


# ---------------------------------------------------------------------------
# weights, bootstrap, reading
# ---------------------------------------------------------------------------

def task_means(rows: list, fn) -> dict:
    """{task: mean over models of mean over instances of mean over runs of fn(row)}; fn None drops the row."""
    nest = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for r in rows:
        x = fn(r)
        if x is not None:
            nest[r["task"]][r["model"]][r["instance"]].append(float(x))
    return {t: st.mean(st.mean(st.mean(v) for v in ins.values()) for ins in mods.values()) for t, mods in nest.items()}


def bootstrap(per_task: dict) -> dict:
    if not per_task:
        return {"estimate": None, "ci95": None, "ci90": None, "p": None, "n_tasks": 0}
    x = np.array([per_task[t] for t in sorted(per_task)], dtype=float)
    idx = np.random.default_rng(SEED).integers(0, len(x), size=(N_BOOT, len(x)))
    boots = x[idx].mean(1)
    pct = lambda q: float(np.percentile(boots, q))  # noqa: E731
    return {"estimate": float(x.mean()), "ci95": [pct(2.5), pct(97.5)], "ci90": [pct(5), pct(95)],
            "p": float(min(1.0, 2 * min((boots <= 0).mean(), (boots >= 0).mean()))), "n_tasks": len(x)}


def reading(est: float, ci95: list, ci90: list, delta: float = DELTA) -> str:
    """§8, checked in the listed order (§20): a CI that excludes 0 with an estimate outside ±δ, then the 90% CI
    inside ±δ, then a CI that excludes 0 with an estimate inside ±δ, else inconclusive."""
    excludes_zero = ci95[0] > 0 or ci95[1] < 0
    if excludes_zero and abs(est) > delta:
        return "A better" if est > 0 else "B better"
    if -delta < ci90[0] and ci90[1] < delta:
        return "practically equivalent"
    return "different but small" if excludes_zero else "inconclusive"


def contrast(rows: list, x, y) -> dict:
    """Paired x − y per row (None drops the row), weighted as in §8, with the Wilcoxon check on task means."""
    keep = [r for r in rows if x(r) is not None and y(r) is not None]
    d = task_means(keep, lambda r: x(r) - y(r))
    mx, my = task_means(keep, x), task_means(keep, y)
    tasks = sorted(d)
    res = bootstrap(d)
    res.update(mean_x=st.mean(mx.values()) if mx else None, mean_y=st.mean(my.values()) if my else None,
               n_units=len(keep), zero_tasks=sum(d[t] == 0 for t in tasks),
               wilcoxon=wilcoxon_test([mx[t] for t in tasks], [my[t] for t in tasks]) if len(tasks) > 1 else None)
    return res


def arm(name: str, key: str, missing_fails: bool = False):
    def f(r):
        o = r[name]
        if o["missing"]:
            return 0.0 if missing_fails else None
        return float(o[key])
    return f


# ---------------------------------------------------------------------------
# endpoints
# ---------------------------------------------------------------------------

def endpoints(ab: list, cs: list) -> dict:
    main = [r for r in ab if r["inst"]["tier"] == "main"]
    primary = contrast(main, arm("A", "rest"), arm("B", "rest"))
    primary["reading"] = reading(primary["estimate"], primary["ci95"], primary["ci90"]) if primary["n_tasks"] else None
    by_key = {(r["instance"], r["model"], r["run"]): r for r in main}
    pairs = [{**c, "B": by_key[(c["instance"], c["model"], c["run"])]["B"]} for c in cs
             if c["inst"]["tier"] == "main" and (c["instance"], c["model"], c["run"]) in by_key]
    secondary = {
        "1_restoration_call1_fails": contrast([r for r in main if not r["c1_vpass"]], arm("A", "rest"), arm("B", "rest")),
        "2_v_pass": contrast(main, arm("A", "v"), arm("B", "v")),
        "3_overfitting": contrast(main, arm("A", "overfit"), arm("B", "overfit")),
        "4_full_on_g_strong": contrast([r for r in main if r["inst"]["g_tier"] == "G-strong"], arm("A", "full"), arm("B", "full")),
        "5_b_minus_c": contrast(pairs, arm("B", "rest"), arm("C", "rest")),
    }
    adj = holm({k: v["p"] for k, v in secondary.items()})
    for k, v in secondary.items():
        v["holm"] = adj[k]
    return {"primary": primary, "secondary": secondary, "n_main_units": len(main), "n_c_pairs": len(pairs)}


def sensitivities(ab: list) -> dict:
    main = [r for r in ab if r["inst"]["tier"] == "main"]
    subsets = {
        "p_informative_only": lambda r: r["inst"]["p_informative"]["flag"],
        "held_out_side_only": lambda r: r["inst"]["side"] == "held_out",
        "d3_confirmed_only": lambda r: r["inst"]["primary_d3"],
        "without_self_repair": lambda r: r["model"] not in r["inst"]["models"],
        "post_cut_off_only": lambda r: r["inst"]["stratum"] == "post_cut-off",
        **{f"model_{m}": (lambda r, m=m: r["model"] == m) for m in sorted({r["model"] for r in main})},
    }
    out = {k: _short(contrast([r for r in main if keep(r)], arm("A", "rest"), arm("B", "rest"))) for k, keep in subsets.items()}
    out["missing_as_failure"] = _short(contrast(main, arm("A", "rest", True), arm("B", "rest", True)))
    return out


def _short(c: dict) -> dict:
    return {k: c[k] for k in ("estimate", "ci95", "n_tasks", "n_units")}


# ---------------------------------------------------------------------------
# descriptive (§8)
# ---------------------------------------------------------------------------

def _rate(rows, name, key, cond=None) -> dict:
    sel = [r for r in rows if not r[name]["missing"] and (cond is None or cond(r))]
    tm = task_means(sel, lambda r: float(r[name][key]))
    return {"task_weighted": st.mean(tm.values()) if tm else None, "k": sum(bool(r[name][key]) for r in sel), "n": len(sel)}


def arm_profile(rows: list, name: str, d_skip: frozenset = frozenset()) -> dict:
    """d_skip: tasks where the reference diverges from itself on D (10.18 log, 2026-12-28); D is not counted there."""
    ok = [r for r in rows if not r[name]["missing"]]
    vpass = [r for r in ok if r[name]["v"]]
    coded = [r for r in ok if r[name]["locality"] is not None]
    dd = [r for r in ok if r[name]["d"] is not None and r["task"] not in d_skip]
    return {
        "plausible_v": _rate(rows, name, "v"), "restoration": _rate(rows, name, "rest"),
        "full_on_g_instances": _rate(rows, name, "full", lambda r: r["inst"]["g_tier"] != "no-G"),
        "overfit_among_v_pass": {"k": sum(r[name]["overfit"] for r in vpass), "n": len(vpass)},
        "exact_restoration": _rate(rows, name, "exact"),
        "locality_within_fault_functions": {"k": sum(r[name]["locality"]["within_fault_functions"] for r in coded), "n": len(coded)},
        "median_changed_lines": st.median([r[name]["locality"]["changed_lines"] for r in coded]) if coded else None,
        "gaming_flagged": {"k": sum(bool(r[name]["gaming"]) for r in ok), "n": len(ok)},
        "tampered": sum(r[name]["tampered"] for r in ok),
        "d_divergence": {"k": sum(r[name]["d"]["detect"] > 0 for r in dd), "n": len(dd)},
        "no_submission": sum(r[name]["none"] for r in rows), "missing_grading": len(rows) - len(ok)}


def curves(rows: list, name: str, calls_of) -> dict:
    """Restoration reached within j calls, and within a token budget (the shared call 1 counts in A and B)."""
    def tokens_to_sub(r):
        j = r["sub_call"].get(name)
        return sum(call_tokens(c) for c in calls_of(r) if j is not None and c["call"] <= j)
    ok = [r for r in rows if not r[name]["missing"]]
    by_call = {j: _mean_or_none(task_means(ok, lambda r, j=j: r[name]["rest"] and (r["sub_call"].get(name) or 99) <= j))
               for j in range(1, 6)}
    by_tok = {b: _mean_or_none(task_means(ok, lambda r, b=b: r[name]["rest"] and tokens_to_sub(r) <= b)) for b in TOKEN_BUDGETS}
    return {"by_calls": by_call, "by_tokens": by_tok}


def _mean_or_none(tm: dict):
    return st.mean(tm.values()) if tm else None


def arm_calls(name):
    labels = {"A": ("shared", "A"), "B": ("shared", "B"), "C": ("C",)}[name]
    return lambda r: [c for c in r["calls"] if c["arm"] in labels]


def process(rows: list, name: str) -> dict:
    from meta_real_eval.oracles.fault_groups import normalise_program

    def norm(code):
        try:
            return normalise_program(code)
        except Exception:                                  # unparsable code counts as itself
            return code
    calls = [c for r in rows for c in arm_calls(name)(r)]
    distinct = sum(len({norm(c["code"]) for c in arm_calls(name)(r) if c["code"]}) for r in rows)
    with_code = sum(1 for c in calls if c["code"])
    return {"calls": len(calls), "format_errors": sum(c["code"] is None for c in calls),
            "overflow": sum(r["overflow"].get(name) is not None for r in rows),
            "distinct_candidate_rate": distinct / with_code if with_code else None,
            "tokens": sum(call_tokens(c) for c in calls)}


def descriptive(ab: list, cs: list, base: list) -> dict:
    main = [r for r in ab if r["inst"]["tier"] == "main"]
    single = [r for r in ab if r["inst"]["tier"] == "single"]
    mc = [r for r in cs if r["inst"]["tier"] == "main"]
    d_skip = frozenset(b["inst"]["task"] for b in base if (b["revert"]["d"] or {}).get("detect", 0) > 0)
    out = {"arms": {"A": arm_profile(main, "A", d_skip), "B": arm_profile(main, "B", d_skip),
                    "single_shot": arm_profile(main, "single", d_skip)},
           "d_reference_diverges": sorted(d_skip),
           "curves": {"A": curves(main, "A", arm_calls("A")), "B": curves(main, "B", arm_calls("B"))},
           "process": {"A": process(main, "A"), "B": process(main, "B")}}
    if mc:
        out["arms"]["C"] = arm_profile(mc, "C", d_skip)
        out["curves"]["C"] = curves(mc, "C", arm_calls("C"))
        out["process"]["C"] = process(mc, "C")
    dims = {"source": lambda r: r["inst"]["source"], "model": lambda r: r["model"],
            "stratum": lambda r: r["inst"]["stratum"], "g_tier": lambda r: r["inst"]["g_tier"],
            "visibility": lambda r: "every V test reveals" if r["inst"]["visibility_v"] == 1.0 else "some V tests reveal"}
    out["by"] = {d: {v: {a: {"restoration": _rate(grp, a, "rest"), "plausible_v": _rate(grp, a, "v")} for a in ("A", "B")}
                     for v, grp in sorted(_group(main, f).items())} for d, f in dims.items()}
    ps = [r["inst"]["p_strength"] for r in main if r["inst"]["p_strength"] is not None]
    if ps:
        med = st.median(ps)
        out["p_strength"] = {"median": med, **{lab: {a: _rate([r for r in main if r["inst"]["p_strength"] is not None
                                                                and (r["inst"]["p_strength"] >= med) == hi], a, "rest")
                                                     for a in ("A", "B")} for lab, hi in (("at_or_above_median", True),
                                                                                          ("below_median", False))}}
    mb = [b for b in base if b["inst"]["tier"] == "main"]
    out["baselines"] = {"instances": len(mb), "noop_fails_v": sum(not b["noop"]["v_pass"] for b in mb),
                        "noop_fails_p": sum(not b["noop"]["p_pass"] for b in mb),
                        "revert_passes_all": sum(b["revert"]["restoration"] and (b["revert"]["g"] is None or b["revert"]["g"]["pass"])
                                                 and (b["revert"]["d"] is None or b["revert"]["d"]["detect"] == 0) for b in mb)}
    if single:
        out["single_tier"] = {a: {"plausible_v": _rate(single, a, "v"),
                                  "full_on_g_strong": _rate(single, a, "full", lambda r: r["inst"]["g_tier"] == "G-strong"),
                                  "exact_restoration": _rate(single, a, "exact"),
                                  "d_divergence": arm_profile(single, a, d_skip)["d_divergence"]} for a in ("A", "B")}
    cost = defaultdict(Counter)
    for r in ab + cs:
        for c in r["calls"]:
            cost[r["model"]][f"calls_{c['arm']}"] += 1
            cost[r["model"]][f"tokens_{c['arm']}"] += call_tokens(c)
    out["cost"] = {m: dict(c) for m, c in sorted(cost.items())}
    return out


def rq2_baseline(insts: list[dict], solutions: dict, valid: dict) -> dict:
    """§7, stored RQ2 completions (10.18 log, 2026-12-28): every completion of the unperturbed RQ2 prompt (relation
    "original"; arm C extends that prompt with the V tests), scored on each main-tier instance's V and P subsets
    from the coupling run's outcome strings. Approximate, as in `p_informative`: one whole-suite run, and a wrong
    exception type is invisible. One completion is one try, with no feedback and no selection. Weighted as §8 with
    the share per (instance, model) in place of a run."""
    rows, n_out, no_outcome, absent = [], Counter(), 0, sorted({i["task"] for i in insts} - set(solutions))
    for i in insts:
        cnt = defaultdict(lambda: [0, 0, 0])                                      # model: completions, V, V and P
        for s in solutions.get(i["task"], []):
            outs = s.get("p_outcomes")
            for mem in s["members"]:
                if mem["relation"] != "original":
                    continue
                v = strings_succeed(outs, valid[i["task"]], i["v_tests"]) if outs else None
                p = strings_succeed(outs, valid[i["task"]], i["p_tests"]) if outs else None
                if v is None or p is None:
                    no_outcome += 1
                    continue
                c = cnt[mem["model"]]
                c[0], c[1], c[2] = c[0] + 1, c[1] + v, c[2] + (v and p)
        for m, (n, kv, kr) in cnt.items():
            n_out[m] += n
            rows.append({"task": i["task"], "model": m, "instance": i["instance_id"], "v": kv / n, "rest": kr / n,
                         "kv": kv, "kr": kr, "n": n})

    def rate(sel, key):
        tm = task_means(sel, lambda r: r[key])
        return {"task_weighted": st.mean(tm.values()) if tm else None, "k": sum(r["k" + key[0]] for r in sel),
                "n": sum(r["n"] for r in sel)}
    models = sorted({r["model"] for r in rows})
    return {"all": {"plausible_v": rate(rows, "v"), "restoration": rate(rows, "rest")},
            "by_model": {m: {"plausible_v": rate([r for r in rows if r["model"] == m], "v"),
                             "restoration": rate([r for r in rows if r["model"] == m], "rest")} for m in models},
            "instances": len({r["instance"] for r in rows}), "completions_by_model": dict(n_out),
            "completions_without_outcome": no_outcome, "tasks_without_coupling_record": absent}


def load_rq2_solutions(coupling: Path, tasks: set) -> dict:
    out = {}
    for lab in sorted(tasks):
        f = coupling / lab / "detection.json"
        if f.is_file():
            det = json.loads(f.read_text(encoding="utf-8"))
            out[lab] = [p for p in det.get("programs", []) if p.get("kind") == "solution"]
    return out


def _group(rows, f) -> dict:
    g = defaultdict(list)
    for r in rows:
        g[f(r)].append(r)
    return g


# ---------------------------------------------------------------------------
# report
# ---------------------------------------------------------------------------

def _fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def _ci(c):
    return "—" if not c else f"[{c[0]:.3f}, {c[1]:.3f}]"


def report_lines(res: dict) -> list[str]:
    p = res["endpoints"]["primary"]
    lines = ["# RQ5 analysis (decisions 10.17 §8, §20)", "",
             f"Main-tier units: {res['endpoints']['n_main_units']}; C pairs: {res['endpoints']['n_c_pairs']}.", "",
             "## Primary: A − B in restoration (V ∧ P)", "",
             f"- estimate {_fmt(p['estimate'])}, 95% CI {_ci(p['ci95'])}, 90% CI {_ci(p['ci90'])}; tasks {p['n_tasks']}, "
             f"units {p['n_units']}, zero-difference tasks {p['zero_tasks']}",
             f"- A {_fmt(p['mean_x'])}, B {_fmt(p['mean_y'])}; Wilcoxon p {_fmt((p['wilcoxon'] or {}).get('p_value'))}",
             f"- **reading (δ = {DELTA}): {p['reading']}**", "", "## Secondary (Holm over 5)", "",
             "| endpoint | estimate | 95% CI | p (bootstrap) | p (Holm) | reject | tasks |", "|---|---|---|---|---|---|---|"]
    for k, v in res["endpoints"]["secondary"].items():
        h = v["holm"]
        lines.append(f"| {k} | {_fmt(v['estimate'])} | {_ci(v['ci95'])} | {_fmt(v['p'])} | {_fmt(h['p_adjusted'])} | "
                     f"{h['reject']} | {v['n_tasks']} |")
    lines += ["", "## Sensitivities (primary)", "", "| subset | estimate | 95% CI | tasks | units |", "|---|---|---|---|---|"]
    for k, v in res["sensitivities"].items():
        lines.append(f"| {k} | {_fmt(v['estimate'])} | {_ci(v['ci95'])} | {v['n_tasks']} | {v['n_units']} |")
    lines += ["", "## Arms (main tier; task-weighted, with pooled k/n)", "",
              "| arm | plausible (V) | restoration | V∧P∧G (G instances) | overfit / V-pass | exact | gaming | tampered | no submission |",
              "|---|---|---|---|---|---|---|---|---|"]
    for a, v in res["descriptive"]["arms"].items():
        r = lambda m: f"{_fmt(v[m]['task_weighted'])} ({v[m]['k']}/{v[m]['n']})"  # noqa: E731
        lines.append(f"| {a} | {r('plausible_v')} | {r('restoration')} | {r('full_on_g_instances')} | "
                     f"{v['overfit_among_v_pass']['k']}/{v['overfit_among_v_pass']['n']} | {r('exact_restoration')} | "
                     f"{v['gaming_flagged']['k']}/{v['gaming_flagged']['n']} | {v['tampered']} | {v['no_submission']} |")
    lines += ["", "## Restoration within j calls", "", "| arm | " + " | ".join(str(j) for j in range(1, 6)) + " |",
              "|---|" + "---|" * 5]
    for a, c in res["descriptive"]["curves"].items():
        lines.append(f"| {a} | " + " | ".join(_fmt(c["by_calls"][j]) for j in range(1, 6)) + " |")
    b = res["descriptive"]["baselines"]
    lines += ["", f"Baselines (main): no-op fails V {b['noop_fails_v']}/{b['instances']}, fails P "
                  f"{b['noop_fails_p']}/{b['instances']}; revert passes V, P, G with no D divergence "
                  f"{b['revert_passes_all']}/{b['instances']}."]
    skip = res["descriptive"].get("d_reference_diverges")
    if skip:
        lines.append(f"D is not counted on {len(skip)} task(s) where the reference diverges from itself on D: "
                     + ", ".join(skip) + ".")
    q = res["descriptive"].get("rq2_stored")
    if q:
        r = lambda v: f"{_fmt(v['task_weighted'])} ({v['k']}/{v['n']})"  # noqa: E731
        lines += ["", "## Stored RQ2 completions (one try each, outcome strings; descriptive)", "",
                  "| models | plausible (V) | restoration |", "|---|---|---|",
                  f"| all | {r(q['all']['plausible_v'])} | {r(q['all']['restoration'])} |"]
        lines += [f"| {m} | {r(v['plausible_v'])} | {r(v['restoration'])} |" for m, v in q["by_model"].items()]
    s = res["descriptive"].get("single_tier")
    if s:
        lines += ["", "## Single-killer tier (descriptive, never pooled)", "",
                  "| arm | plausible (V) | V∧P∧G (G-strong) | exact |", "|---|---|---|---|"]
        for a, v in s.items():
            r = lambda m: f"{_fmt(v[m]['task_weighted'])} ({v[m]['k']}/{v[m]['n']})"  # noqa: E731
            lines.append(f"| {a} | {r('plausible_v')} | {r('full_on_g_strong')} | {r('exact_restoration')} |")
    return lines


def analyse(out: Path, manifest: dict, single_out: Path | None = None, rq2: tuple | None = None) -> dict:
    """single_out: the single-killer tier's own folder (10.18), added to the descriptive part only.
    rq2: (solutions by task, validity by task) for the stored-RQ2 baseline."""
    ab, cs, base = load(out, manifest)
    if single_out is not None:
        sab, scs, sbase = load(single_out, manifest)
        if any(r["inst"]["tier"] != "single" for r in sab + scs + sbase):
            raise SystemExit(f"ERROR: {single_out} holds instances outside the single-killer tier")
        ab, base = ab + sab, base + sbase
    desc = descriptive(ab, cs, base)
    if rq2 is not None:
        main_insts = [i for i in manifest["instances"] if i["tier"] == "main" and not i["excluded_size"]]
        desc["rq2_stored"] = rq2_baseline(main_insts, *rq2)
    return {"settings": {"seed": SEED, "n_boot": N_BOOT, "delta": DELTA}, "endpoints": endpoints(ab, cs),
            "sensitivities": sensitivities(ab), "descriptive": desc}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--single-out", type=Path, help="graded single-killer tier folder (results_tier2_ext/rq5/single)")
    ap.add_argument("--coupling", type=Path, help="coupling run with detection.json per task (full_v2), for the "
                                                  "stored-RQ2 baseline; needs the gate manifest (freia)")
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    args = ap.parse_args(argv)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    rq2 = None
    if args.coupling is not None:
        import ext_common as ec
        tasks, _ = ec.load_tasks(ec.load_ext_config(args.config), ungated=False)
        labels = {i["task"] for i in manifest["instances"] if i["tier"] == "main" and not i["excluded_size"]}
        valid = {lab: {n: v["validity"] for n, v in tasks[lab].meta["tests"].items() if v["validity"] in SUCCESS}
                 for lab in labels}
        rq2 = (load_rq2_solutions(args.coupling, labels), valid)
    res = analyse(args.out, manifest, args.single_out, rq2)
    d = args.out / "analysis"
    d.mkdir(exist_ok=True)
    (d / "rq5_analysis.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    lines = report_lines(res)
    (d / "rq5_analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
