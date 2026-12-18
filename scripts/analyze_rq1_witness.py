"""RQ1 robustness under witness-based fault confirmation (plan rev. 9, Stage 2.8).

    python scripts/analyze_rq1_witness.py --witness results_tier2_ext/witness/dev_pilot_local
    python scripts/analyze_rq1_witness.py --witness results_tier2_ext/witness/full --exclude RCE_post_snippet_112 RCE_post_snippet_227 RCE_post_snippet_295
    python scripts/analyze_rq1_witness.py --witness results_tier2_ext/witness/full --p-verdicts results_tier2_ext/coupling/full_v2

With --exclude (a sensitivity, decisions 9.9: tasks whose witness pools were built with the generator
bug) the listed tasks are left out and the results go to rq1_robustness_excluded.{json,md}; the
frozen rq1_robustness.{json,md} is not touched. An id that matches no task is an error.

With --p-verdicts (post hoc, decisions 10.16) a group with no stored kill verdict -- a group the
historical filter called equivalent, so the RQ1 kill matrix never ran it, even if a witness confirmed
it -- takes its P verdict from the coupling run's per-group P outcomes: killed = not p_passed_all
(the RQ1 rule, a timed-out test counts as a kill). No verdict, with a reason, if P has no result,
every P test timed out, or the coupling run has no record of the group. A group with both a stored
and a coupling verdict must agree, else the script stops. The results go to
rq1_robustness[_excluded]_explicit_p.{json,md}, with the stored-only rows, a timeout sensitivity and
the per-population count of filled groups; the frozen files are not touched.

Reads the witness results (one witness.json per task) and reports kill rates of operator and
whole-source LLM faults under five populations, at GROUP level (a fault group = one fault; a
mixed group counts for both sources; its kill outcome is the members' stored outcome, and any
disagreement between members is reported):

  historical          groups non-equivalent in the stored Stage 0 / RQ1 files (all tasks)
  supported_hist      the same, restricted to supported tasks
  primary             groups with a replayed, API-visible, valid-domain witness (D3)
  full_trace          primary + private-state-only + domain-uncertain witnesses (sensitivity)
  bound_unresolved    primary, with unresolved groups counted as survivors

The historical analyze_rq1 is untouched. On a development pilot the numbers are descriptive
(small n, draft contracts); the paired test is reported only from the confirmatory run.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from meta_real_eval.analysis.statistics import wilcoxon_test  # noqa: E402

EQUIV = ("no_divergence", "no_testable_inputs", "ast_identical")
SOURCES = ("operator", "llm_whole")
P_RULE = ("groups with a stored kill verdict keep it (a coupling verdict must agree); a group without one takes "
          "killed = not p_passed_all from the coupling run (RQ1 rule: a timed-out test counts as a kill); no verdict "
          "if p_passed_all is missing, every P test timed out, or the group has no coupling record")
MISSING_RECORD = {"killed": None, "missing_reason": "no_coupling_record", "timeout_involved": False}


def rank_biserial(diffs: list[float]):
    """Matched-pairs rank-biserial r = (W+ - W-) / (W+ + W-) over the non-zero differences (as analyze_coupling)."""
    from scipy.stats import rankdata
    nz = [x for x in diffs if x != 0]
    if not nz:
        return None
    ranks = rankdata([abs(x) for x in nz])
    w_pos = sum(r for r, x in zip(ranks, nz) if x > 0)
    w_neg = sum(r for r, x in zip(ranks, nz) if x < 0)
    return float((w_pos - w_neg) / (w_pos + w_neg))


def group_killed(g: dict):
    ks = [m.get("killed") for m in g["members"] if m.get("killed") is not None]
    if not ks:
        return None, False
    return any(ks), len(set(ks)) > 1


def hist_nonequivalent(g: dict) -> bool:
    return any(m.get("equivalence") not in EQUIV and m.get("equivalence") is not None for m in g["members"])


def sources_of(g: dict) -> list[str]:
    if g["source"] == "mixed":
        return ["operator", "llm_whole"]
    return [g["source"]]


def is_primary(g):
    return (g["outcome"] == "distinguished" and g["level"] == "api_visible" and g["domain"] == "valid"
            and (g.get("replay") or {}).get("confirmed", False))


def in_full_trace(g):
    return g["outcome"] == "distinguished" and (g.get("replay") or {}).get("confirmed", False)


POPULATIONS = {
    "historical": lambda g, sup: hist_nonequivalent(g),
    "supported_hist": lambda g, sup: sup and hist_nonequivalent(g),
    "primary": lambda g, sup: sup and is_primary(g),
    "full_trace": lambda g, sup: sup and in_full_trace(g),
    "bound_unresolved": lambda g, sup: sup and (is_primary(g) or g["outcome"] == "unresolved"),
}


# ---------------------------------------------------------------------------
# Explicit P verdicts from the coupling run (decisions 10.16)
# ---------------------------------------------------------------------------

def p_verdict(prog: dict) -> dict:
    """The P verdict of one coupling mutant program: killed = not p_passed_all (RQ1's rule, a timed-out test
    counts as a kill); no verdict, with a reason, if P has no result or every P test timed out."""
    outs = list((prog.get("p_outcomes") or {}).values())
    passed = prog.get("p_passed_all")
    if passed is None:
        return {"killed": None, "missing_reason": "p_error" if prog.get("p_error") else "no_p_outcome",
                "timeout_involved": False}
    if not outs:                # SuiteResult.passed_all is False on an empty run: never read that as a kill
        return {"killed": None, "missing_reason": "no_p_tests", "timeout_involved": False}
    if all(o == "timeout" for o in outs):
        return {"killed": None, "missing_reason": "whole_suite_timeout", "timeout_involved": True}
    killed = not passed
    return {"killed": killed, "missing_reason": None, "timeout_involved": killed and "timeout" in outs}


def load_p_verdicts(coupling_dir: Path) -> tuple[dict, dict]:
    """{(task, group_id): verdict} for every mutant program of the coupling run, and facts about the run."""
    files = sorted(coupling_dir.glob("*/detection.json"))
    if not files:
        raise SystemExit(f"--p-verdicts: no */detection.json under {coupling_dir}")
    verdicts, gated = {}, []
    for p in files:
        d = json.loads(p.read_text(encoding="utf-8"))
        gated.append(bool(d.get("gated")))
        for prog in d["programs"]:
            if prog.get("kind") == "mutant":
                verdicts[(d["task"], prog["id"])] = p_verdict(prog)
    return verdicts, {"coupling_dir": coupling_dir.as_posix(), "coupling_tasks": len(files),
                      "coupling_authoritative": all(gated), "rule": P_RULE}


def stored_or_p(task: str, g: dict, p_verdicts: dict, drop_timeout: bool = False):
    """A group's kill verdict: the stored one; else the coupling P verdict (None: no verdict)."""
    killed, _ = group_killed(g)
    if killed is not None:
        return killed
    if "group_id" not in g:
        raise SystemExit(f"--p-verdicts: {task}: a witness group has no group_id")
    v = p_verdicts.get((task, g["group_id"]), MISSING_RECORD)
    if v["killed"] is None or (drop_timeout and v["timeout_involved"]):
        return None
    return v["killed"]


def join_coverage(results: list[dict], p_verdicts: dict) -> dict:
    """How many witness groups find a coupling record (same task, same frozen group id)."""
    n = joined = 0
    unmatched_tasks = []
    for r in results:
        hits = sum((r["task"], g["group_id"]) in p_verdicts for g in r["groups"])
        n += len(r["groups"])
        joined += hits
        if r["groups"] and not hits:
            unmatched_tasks.append(r["task"])
    return {"witness_groups": n, "with_coupling_record": joined, "tasks_without_any_record": sorted(unmatched_tasks)}


def verdict_disagreements(results: list[dict], p_verdicts: dict) -> tuple[list[str], int]:
    """Groups with both a stored and a coupling verdict whose verdicts differ, and how many were compared."""
    bad, compared = [], 0
    for r in results:
        for g in r["groups"]:
            stored, _ = group_killed(g)
            v = p_verdicts.get((r["task"], g.get("group_id")))
            if stored is None or v is None or v["killed"] is None:
                continue
            compared += 1
            if stored != v["killed"]:
                bad.append(f"{r['task']}/{g.get('group_id')}: stored killed={stored}, coupling killed={v['killed']}")
    return bad, compared


def no_verdict_summary(results: list[dict], p_verdicts: dict) -> dict:
    """Per population and source: the groups with no stored kill verdict, and what the coupling run gives them."""
    out = {}
    for name, member in POPULATIONS.items():
        rows = {s: {"no_stored_verdict": 0, "filled_killed": 0, "filled_killed_timeout_involved": 0,
                    "filled_survived": 0, "no_verdict": Counter(), "equivalence_reasons": Counter()}
                for s in SOURCES}
        for r in results:
            sup = r["support"]["supported"]
            for g in r["groups"]:
                if not member(g, sup) or group_killed(g)[0] is not None:
                    continue
                if name == "bound_unresolved" and g["outcome"] == "unresolved":
                    continue                    # counted as survived without any verdict
                v = p_verdicts.get((r["task"], g["group_id"]), MISSING_RECORD)
                eq = "+".join(sorted({str(m.get("equivalence")) for m in g["members"]}))
                for s in sources_of(g):
                    row = rows[s]
                    row["no_stored_verdict"] += 1
                    row["equivalence_reasons"][eq] += 1
                    if v["killed"] is None:
                        row["no_verdict"][v["missing_reason"]] += 1
                    elif v["killed"]:
                        row["filled_killed"] += 1
                        row["filled_killed_timeout_involved"] += int(v["timeout_involved"])
                    else:
                        row["filled_survived"] += 1
        out[name] = {s: {**row, "no_verdict": dict(sorted(row["no_verdict"].items())),
                         "equivalence_reasons": dict(sorted(row["equivalence_reasons"].items()))}
                     for s, row in rows.items()}
    return out


# ---------------------------------------------------------------------------
# Populations
# ---------------------------------------------------------------------------

def population_rows(results: list[dict], verdict: Callable[[str, dict], Optional[bool]]) -> dict:
    """The five population rows; ``verdict(task, group)`` gives the kill verdict, None leaves the group out."""
    populations = {}
    for name, member in POPULATIONS.items():
        rows = {"operator": [0, 0], "llm_whole": [0, 0]}
        per_task = {}
        for r in results:
            sup = r["support"]["supported"]
            for g in r["groups"]:
                if not member(g, sup):
                    continue
                killed = verdict(r["task"], g)
                if name == "bound_unresolved" and g["outcome"] == "unresolved":
                    killed = False
                if killed is None:
                    continue
                for s in sources_of(g):
                    rows[s][0] += killed
                    rows[s][1] += 1
                    per_task.setdefault(r["task"], {}).setdefault(s, []).append(killed)
        paired = [(sum(v["llm_whole"]) / len(v["llm_whole"]), sum(v["operator"]) / len(v["operator"]))
                  for v in per_task.values() if v.get("llm_whole") and v.get("operator")]
        test = wilcoxon_test([a for a, _ in paired], [b for _, b in paired]) if len(paired) >= 6 else None
        if test is not None:       # the helper's Cliff's delta treats the lists as independent; add the paired effect
            test["rank_biserial_paired"] = rank_biserial([a - b for a, b in paired])
        populations[name] = {
            s: {"killed": k, "groups": n, "kill_rate": (k / n if n else None)} for s, (k, n) in rows.items()}
        populations[name]["paired_tasks"] = len(paired)
        populations[name]["gap_llm_minus_operator"] = (
            None if not rows["llm_whole"][1] or not rows["operator"][1]
            else rows["llm_whole"][0] / rows["llm_whole"][1] - rows["operator"][0] / rows["operator"][1])
        populations[name]["wilcoxon_paired_task_rates"] = test
    return populations


def analyse(results: list[dict], p_verdicts: Optional[dict] = None) -> dict:
    out = {"populations": {}, "member_kill_disagreements": 0, "per_task": {}}
    for r in results:
        for g in r["groups"]:
            out["member_kill_disagreements"] += group_killed(g)[1]
    stored = lambda task, g: group_killed(g)[0]  # noqa: E731
    if p_verdicts is None:
        out["populations"] = population_rows(results, stored)
        return out
    no_id = sorted({r["task"] for r in results for g in r["groups"] if "group_id" not in g})
    if no_id:
        raise SystemExit(f"--p-verdicts: witness groups without group_id in {no_id[:10]}")
    join = join_coverage(results, p_verdicts)
    if join["witness_groups"] and not join["with_coupling_record"]:
        raise SystemExit("--p-verdicts: no witness group has a coupling record (wrong directory, or the two runs "
                         "use different group ids)")
    bad, compared = verdict_disagreements(results, p_verdicts)
    if bad:
        raise SystemExit(f"--p-verdicts: {len(bad)} stored/coupling verdict disagreement(s), e.g. {bad[:10]}")
    out["populations"] = population_rows(results, lambda t, g: stored_or_p(t, g, p_verdicts))
    out["populations_timeout_sensitivity"] = population_rows(
        results, lambda t, g: stored_or_p(t, g, p_verdicts, drop_timeout=True))
    out["populations_stored_only"] = population_rows(results, stored)
    out["verdict_agreement"] = {"compared": compared, "disagreements": 0}
    out["join"] = join
    out["no_stored_verdict"] = no_verdict_summary(results, p_verdicts)
    return out


def exclude_tasks(results: list[dict], exclude: list[str]) -> tuple[list[dict], list[str]]:
    """Drop the listed tasks; stop on an id that matches no task (a typo would silently exclude nothing)."""
    unknown = sorted(set(exclude) - {r["task"] for r in results})
    if unknown:
        raise SystemExit(f"--exclude: no such task in the witness results: {unknown}")
    drop = set(exclude)
    return [r for r in results if r["task"] not in drop], sorted(drop)


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _fr(x) -> str:
    return "n/a" if x is None else f"{x:.3f}"


def table_lines(populations: dict) -> list[str]:
    L = ["| population | operator killed/groups | rate | LLM killed/groups | rate | gap (LLM - op) | paired tasks "
         "| Wilcoxon p | paired rank-biserial |",
         "|---|---|---|---|---|---|---|---|---|"]
    for name, p in populations.items():
        o, l = p["operator"], p["llm_whole"]
        w = p["wilcoxon_paired_task_rates"] or {}
        L.append(f"| {name} | {o['killed']}/{o['groups']} | {_fr(o['kill_rate'])} | {l['killed']}/{l['groups']} | "
                 f"{_fr(l['kill_rate'])} | {_fr(p['gap_llm_minus_operator'])} | {p['paired_tasks']} | "
                 f"{_fr(w.get('p_value'))} | {_fr(w.get('rank_biserial_paired'))} |")
    return L


def _counts(d: dict) -> str:
    return ", ".join(f"{k} {v}" for k, v in d.items()) or "-"


def explicit_lines(res: dict) -> list[str]:
    """The extra sections of the --p-verdicts report (decisions 10.16)."""
    info, agree, join = res["p_verdicts"], res["verdict_agreement"], res["join"]

    def gap(p):
        return f"{_fr(p['gap_llm_minus_operator'])} ({p['paired_tasks']})"
    L = ["", f"*Post hoc (decisions 10.16). Groups without a stored kill verdict take killed = not p_passed_all from "
             f"`{info['coupling_dir']}` ({info['coupling_tasks']} tasks; "
             f"{'authoritative' if info['coupling_authoritative'] else 'NON-AUTHORITATIVE'} coupling run). "
             f"{join['with_coupling_record']} of {join['witness_groups']} witness groups have a coupling record "
             f"({len(join['tasks_without_any_record'])} tasks without any). "
             f"Stored and coupling verdicts compared on {agree['compared']} groups: "
             f"{agree['disagreements']} disagreements.*",
         "", "## Gap (LLM - operator) side by side (paired tasks in brackets)", "",
         "| population | stored verdicts only (record) | explicit P verdicts | timeout sensitivity |",
         "|---|---|---|---|"]
    for name in res["populations"]:
        L.append(f"| {name} | {gap(res['populations_stored_only'][name])} | {gap(res['populations'][name])} | "
                 f"{gap(res['populations_timeout_sensitivity'][name])} |")
    L += ["", "## Timeout sensitivity (a filled kill with a timed-out P test counts as no verdict)", "",
          *table_lines(res["populations_timeout_sensitivity"]),
          "", "## Stored verdicts only (the recorded rows)", "", *table_lines(res["populations_stored_only"]),
          "", "## Groups with no stored kill verdict", "",
          "| population | source | no stored verdict | filled killed (timeout-involved) | filled survived "
          "| no verdict, by reason | historical equivalence reasons |",
          "|---|---|---|---|---|---|---|"]
    for name, by_source in res["no_stored_verdict"].items():
        for s, row in by_source.items():
            L.append(f"| {name} | {s} | {row['no_stored_verdict']} | {row['filled_killed']} "
                     f"({row['filled_killed_timeout_involved']}) | {row['filled_survived']} | "
                     f"{_counts(row['no_verdict'])} | {_counts(row['equivalence_reasons'])} |")
    return L


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--witness", type=Path, required=True)
    ap.add_argument("--exclude", nargs="+", default=[], metavar="TASK",
                    help="task ids to leave out (sensitivity); writes rq1_robustness_excluded.{json,md}")
    ap.add_argument("--p-verdicts", type=Path, default=None, metavar="COUPLING_DIR",
                    help="fill missing kill verdicts from the coupling run's P outcomes (post hoc, decisions 10.16); "
                         "writes rq1_robustness[_excluded]_explicit_p.{json,md}")
    args = ap.parse_args(argv)
    results = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(args.witness.glob("*/witness.json"))]
    results, excluded = exclude_tasks(results, args.exclude)
    p_verdicts, p_info = load_p_verdicts(args.p_verdicts) if args.p_verdicts is not None else (None, None)
    res = analyse(results, p_verdicts)
    res["authoritative"] = all(r["gated"] for r in results)
    res["contracts"] = sorted({r["contract"]["status"] for r in results})
    res["excluded_tasks"] = excluded
    if p_info is not None:
        res["p_verdicts"] = p_info
    stem = ("rq1_robustness_excluded" if excluded else "rq1_robustness") + ("_explicit_p" if p_info else "")
    (args.witness / f"{stem}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    n_tasks = len(results)
    title = "# RQ1 robustness (witness-confirmed faults, group level)"
    L = [title + (": explicit P verdicts (decisions 10.16)" if p_info else ""), "",
         *([f"*Sensitivity: tasks left out: {', '.join(excluded)}.*", ""] if excluded else []),
         f"*{'authoritative' if res['authoritative'] else 'NON-AUTHORITATIVE local run'}; {n_tasks} tasks; "
         f"contracts {res['contracts']}; member kill disagreements {res['member_kill_disagreements']}. "
         f"{'Descriptive (development pilot).' if n_tasks <= 24 else 'Wilcoxon on paired per-task kill rates (LLM vs operator).'}*",
         "", *table_lines(res["populations"])]
    if p_info:
        L += explicit_lines(res)
    (args.witness / f"{stem}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
