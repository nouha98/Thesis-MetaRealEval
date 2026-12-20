"""RQ5 Phase 2: eligibility audit on all 351 evaluation tasks (decisions 10.17 §2, §11; read-only).

    python scripts/rq5_criteria_matrix.py --config config/tier2_extensions.yaml \
        --coupling results_tier2_ext/coupling/full_v2 --witness results_tier2_ext/witness/full \
        --out results_tier2_ext/rq5/criteria

Every criterion is evaluated on every task (no short-circuit). Nothing is executed: killers come from the
per-test P outcomes the coupling run stored for every frozen fault group (`p_outcomes`). Outcome strings carry
no exception type, so a kill by a wrong exception type is invisible here; such groups (p_passed_all false, no
killer, no timeout) are counted as `type_only_kill`. That count is only a floor: a wrong type can also hide a
second killer in a group that shows one, so C3/C4 and the projections are lower bounds (10.17 §14). Phase 3
re-runs every valid P test of each group that did not pass P, with the exact scoring.

Criteria (task level): C1 reference passes P in the coupling run; C2 >=1 runnable non-mixed group; C3 >=1 such
group with a killer unit; C4 >=1 such group with >=2 killer units (main tier). C2-C4 are nested, so the overlap
view is reference x deepest fault level x contract support (10.17 §11). Writes criteria_matrix.json,
criteria_report.md, evidence_sheet.md and run_manifest.json; stops if a consistency check fails.
"""

from __future__ import annotations

import argparse
import ast
import copy
import hashlib
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_rq1_witness as ar  # noqa: E402
import ext_common as ec  # noqa: E402

from meta_real_eval.benchmarks.gate import VALID, VALID_BEHAVIOURAL  # noqa: E402
from meta_real_eval.oracles.fault_groups import load_split  # noqa: E402

SHEET_SEED, SHEET_N = 20261220, 20
SIZE_LIMIT_TOKENS = 20_000          # 10.17 §1 (first prompt, estimated as characters / 3)
FEEDBACK_CHARS = 8_000
DEPTHS = ("no_runnable_group", "no_killed_group", "single_killer_only", "main_tier")


# ---------------------------------------------------------------------------
# Test units and call skeletons (10.17 §2)
# ---------------------------------------------------------------------------

class _Abstract(ast.NodeTransformer):
    def visit_Constant(self, node):          # every literal -> one placeholder
        return ast.copy_location(ast.Constant(value="§"), node)


def test_units(test_code: str, names: list[str]) -> tuple[dict, dict, list]:
    """{test: unit id}, {unit id: call-skeleton id}, tests not found. Unit = identical body after normalisation
    (ast.unparse with the function name removed); skeleton = the unit with every constant replaced."""
    funcs = {}
    for node in ast.walk(ast.parse(test_code)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in names and node.name not in funcs:
            funcs[node.name] = node
    unit_of, skel_of, missing = {}, {}, []
    for n in names:
        fn = funcs.get(n)
        if fn is None:
            missing.append(n)
            unit_of[n] = "missing:" + n
            skel_of[unit_of[n]] = unit_of[n]
            continue
        f2 = copy.deepcopy(fn)
        f2.name = "_"
        unit = hashlib.sha256(ast.unparse(f2).encode()).hexdigest()[:12]
        skel = hashlib.sha256(ast.unparse(_Abstract().visit(f2)).encode()).hexdigest()[:12]
        unit_of[n] = unit
        skel_of[unit] = skel
    return unit_of, skel_of, missing


def killers(p_outcomes: dict, valid: dict) -> tuple[set, int, int]:
    """Gate-valid tests the program does not succeed on (a timeout is never a kill), timeout count, missing count."""
    out, timeouts, missing = set(), 0, 0
    for name, validity in valid.items():
        o = p_outcomes.get(name)
        if o is None:
            missing += 1
            continue
        if o == "timeout":
            timeouts += 1
            continue
        ok = o == "ordinary_pass" if validity == VALID_BEHAVIOURAL else o == "expected_exception"
        if not ok:
            out.add(name)
    return out, timeouts, missing


# ---------------------------------------------------------------------------
# Audit (pure; main() only loads the inputs)
# ---------------------------------------------------------------------------

def group_row(gid: str, g: dict, side: str, prog: Optional[dict], valid: dict, unit_of: dict, skel_of: dict,
              wit_group: Optional[dict]) -> dict:
    row = {"group_id": gid, "source": g["source"], "side": side,
           "models": sorted({m.get("model") for m in g["members"] if m.get("model")}),
           "primary_d3": bool(wit_group and ar.is_primary(wit_group)), "has_coupling_record": prog is not None}
    outs = (prog or {}).get("p_outcomes")
    passed = (prog or {}).get("p_passed_all")
    row["runnable"] = outs is not None and passed is not None
    if not row["runnable"]:
        return {**row, "verdict": "no_p_outcome", "tier": None}
    if outs and all(o == "timeout" for o in outs.values()):
        return {**row, "verdict": "whole_suite_timeout", "tier": None}
    kill, timeouts, missing = killers(outs, valid)
    if kill and passed:
        raise SystemExit(f"CHECK FAILED: group {gid} has killers {sorted(kill)} but p_passed_all is true")
    units = sorted({unit_of[t] for t in kill})
    row.update(verdict="ok", killer_tests=sorted(kill), killer_units=len(units),
               killer_skeletons=len({skel_of[u] for u in units}), timeout_tests=timeouts, missing_outcomes=missing,
               type_only_kill=(not passed) and not kill and timeouts == 0)
    if g["source"] == "mixed":
        row["tier"] = None
    else:
        row["tier"] = "main" if len(units) >= 2 else "single" if len(units) == 1 else "none"
    return row


def task_row(label: str, info: dict, groups: dict, split: dict, det: Optional[dict], wit: Optional[dict],
             rq2_pass1: Optional[float]) -> dict:
    valid = info["valid"]
    unit_of, skel_of, missing_tests = test_units(info["test_code"], sorted(valid))
    progs = {p["id"]: p for p in (det or {}).get("programs", []) if p.get("kind") == "mutant"}
    ref = next((p for p in (det or {}).get("programs", []) if p.get("kind") == "reference"), None)
    wgroups = {g["group_id"]: g for g in (wit or {}).get("groups", [])}
    rows = [group_row(gid, g, split[gid], progs.get(gid), valid, unit_of, skel_of, wgroups.get(gid))
            for gid, g in sorted(groups.items())]
    nonmixed = [r for r in rows if r["source"] != "mixed"]
    runnable = [r for r in nonmixed if r["runnable"] and r["verdict"] == "ok"]
    killed = [r for r in runnable if r["tier"] in ("main", "single")]
    main = [r for r in runnable if r["tier"] == "main"]
    c1 = None if ref is None or ref.get("p_passed_all") is None else bool(ref["p_passed_all"])
    depth = ("main_tier" if main else "single_killer_only" if killed else
             "no_killed_group" if runnable else "no_runnable_group")
    by_src = {s: {"main": sum(r["tier"] == "main" and r["source"] == s for r in runnable),
                  "single": sum(r["tier"] == "single" and r["source"] == s for r in runnable)}
              for s in ("operator", "llm_whole")}
    ok = bool(c1)
    valid_chars = sum(len(t) for t in info.get("valid_test_sources", []))
    est_tokens = (len(info["reference"]) + valid_chars + FEEDBACK_CHARS) / 3
    try:
        tree = ast.parse(info["reference"])
        n_methods = sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for c in tree.body
                        if isinstance(c, ast.ClassDef) for n in c.body)
    except SyntaxError:
        n_methods = None
    return {
        "task": label, "stratum": "csn" if "_csn_" in label else "post_cut-off",
        "supported": bool((wit or {}).get("support", {}).get("supported")),
        "has_coupling_record": det is not None, "has_witness_record": wit is not None,
        "reference_clean": c1, "C1": ok, "C2": bool(runnable), "C3": bool(killed), "C4": bool(main), "depth": depth,
        "n_valid_tests": len(valid), "n_units": len(set(unit_of.values())), "tests_not_in_ast": missing_tests,
        "loc": len(info["reference"].splitlines()), "n_methods": n_methods, "rq2_pass1_original": rq2_pass1,
        "groups_all": len(rows), "groups_mixed": len(rows) - len(nonmixed), "groups_runnable": len(runnable),
        "groups_killed": len(killed), "groups_main": len(main), "by_source": by_src,
        "projected_main_m1": sum(min(1, v["main"]) for v in by_src.values()) if ok else 0,
        "projected_main_m2": sum(min(2, v["main"]) for v in by_src.values()) if ok else 0,
        "projected_single_m1": sum(min(1, v["single"]) for v in by_src.values()) if ok else 0,
        "upper_bound_prompt_tokens": round(est_tokens), "possibly_oversized": est_tokens > SIZE_LIMIT_TOKENS,
        "groups": rows,
    }


def audit(eval_tasks: list[str], task_info: dict, groups: dict, split: dict, coupling: dict, witness: dict,
          rq2: dict) -> dict:
    missing_info = sorted(set(eval_tasks) - set(task_info))
    if missing_info:
        raise SystemExit(f"CHECK FAILED: evaluation tasks without gate data: {missing_info[:10]}")
    rows = [task_row(t, task_info[t], groups.get(t, {}), split.get(t, {}), coupling.get(t), witness.get(t), rq2.get(t))
            for t in eval_tasks]
    missing_wit = sorted(set(eval_tasks) - set(witness))
    if missing_wit:
        raise SystemExit(f"CHECK FAILED: evaluation tasks without witness.json: {missing_wit[:10]}")
    no_record = [f"{r['task']}/{g['group_id']}" for r in rows for g in r["groups"] if not g["has_coupling_record"]]
    if no_record:
        raise SystemExit(f"CHECK FAILED: {len(no_record)} evaluation groups without a coupling record, e.g. {no_record[:10]}")
    extra = [f"{t}/{p['id']}" for t in eval_tasks for p in (coupling.get(t) or {}).get("programs", [])
             if p.get("kind") == "mutant" and p["id"] not in groups.get(t, {})]
    if extra:
        raise SystemExit(f"CHECK FAILED: {len(extra)} coupling mutant programs not in fault_split_v1.json "
                         f"(another split?), e.g. {extra[:10]}")
    return {"tasks": rows, "summary": summarise(rows)}


def _median(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def summarise(rows: list[dict]) -> dict:
    n = len(rows)
    funnel, left = [], rows
    for key, label in (("C1", "reference passes P (coupling run)"), ("C2", ">=1 runnable non-mixed group"),
                       ("C3", ">=1 group with a killer unit"), ("C4", ">=1 group with >=2 killer units (main tier)")):
        kept = [r for r in left if r[key]]
        funnel.append({"criterion": key, "stage": label, "tasks_left": len(kept), "excluded_here": len(left) - len(kept)})
        left = kept
    overlap = Counter((("clean" if r["reference_clean"] else "missing" if r["reference_clean"] is None else "fails P"),
                       r["depth"], "supported" if r["supported"] else "unsupported") for r in rows)
    single_only = [r for r in rows if r["C1"] and r["depth"] == "single_killer_only"]
    fault = {}
    for s in ("operator", "llm_whole", "mixed"):
        gs = [g for r in rows for g in r["groups"] if g["source"] == s]
        ok = [g for g in gs if g["runnable"] and g["verdict"] == "ok"]
        fault[s] = {"groups": len(gs), "runnable": sum(g["runnable"] for g in gs),
                    "whole_suite_timeout": sum(g["verdict"] == "whole_suite_timeout" for g in gs),
                    "with_verdict": len(ok), "killed": sum(g["killer_units"] >= 1 for g in ok),
                    "two_plus_killer_units": sum(g["killer_units"] >= 2 for g in ok),
                    "main_with_two_plus_skeletons": sum(g["killer_units"] >= 2 and g["killer_skeletons"] >= 2 for g in ok),
                    "type_only_kill": sum(g["type_only_kill"] for g in ok),
                    "timeout_only": sum(g["killer_units"] == 0 and g["timeout_tests"] > 0 for g in ok)}

    def cov(sel):
        return {"tasks": len(sel), "median_loc": _median([r["loc"] for r in sel]),
                "median_methods": _median([r["n_methods"] for r in sel]),
                "median_valid_tests": _median([r["n_valid_tests"] for r in sel]),
                "median_groups": _median([r["groups_all"] for r in sel]),
                "median_rq2_pass1": _median([r["rq2_pass1_original"] for r in sel]),
                "share_csn": (sum(r["stratum"] == "csn" for r in sel) / len(sel)) if sel else None,
                "share_supported": (sum(r["supported"] for r in sel) / len(sel)) if sel else None}
    main_tasks = [r for r in rows if r["C1"] and r["C4"]]
    taken = {r["task"] for r in main_tasks} | {r["task"] for r in single_only}
    rest = [r for r in rows if r["task"] not in taken]
    return {
        "tasks": n, "funnel": funnel, "single_killer_only_tasks": len(single_only),
        "overlap": [{"reference": a, "depth": b, "support": c, "tasks": k} for (a, b, c), k in sorted(overlap.items())],
        "fault_level": fault,
        "covariates": {"main_tier": cov(main_tasks), "single_killer_only": cov(single_only), "other": cov(rest)},
        "projected_instances": {"main_m1": sum(r["projected_main_m1"] for r in rows),
                                "main_m2": sum(r["projected_main_m2"] for r in rows),
                                "single_m1": sum(r["projected_single_m1"] for r in rows),
                                "main_tasks_supported": sum(r["supported"] for r in main_tasks)},
        "possibly_oversized_main_tasks": sorted(r["task"] for r in main_tasks if r["possibly_oversized"]),
        "tests_not_in_ast": sum(len(r["tests_not_in_ast"]) for r in rows),
        "missing_outcomes": sum(g.get("missing_outcomes", 0) for r in rows for g in r["groups"]),
    }


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def report_lines(res: dict, meta: dict) -> list[str]:
    s = res["summary"]
    L = ["# RQ5 Phase 2: eligibility audit (decisions 10.17)", "",
         f"*{'authoritative' if meta['authoritative'] else 'NON-AUTHORITATIVE'}; {s['tasks']} evaluation tasks; "
         f"killers from coupling `p_outcomes` (outcome strings; exception-type kills counted as `type_only_kill`). "
         f"Tests not found in the test file: {s['tests_not_in_ast']}; missing outcomes: {s['missing_outcomes']}.*",
         "", "## Sequential funnel (fixed order)", "", "| criterion | stage | tasks left | excluded here |", "|---|---|---|---|",
         f"| - | evaluation tasks | {s['tasks']} | - |"]
    L += [f"| {f['criterion']} | {f['stage']} | {f['tasks_left']} | {f['excluded_here']} |" for f in s["funnel"]]
    L += ["", f"Single-killer tier only (C1 holds, deepest level = one killer unit): **{s['single_killer_only_tasks']} tasks**.",
          "", "## Overlap (independent dimensions; C2-C4 are nested)", "",
          "| reference | deepest fault level | contract | tasks |", "|---|---|---|---|"]
    L += [f"| {o['reference']} | {o['depth']} | {o['support']} | {o['tasks']} |" for o in s["overlap"]]
    L += ["", "## Fault level, by source", "",
          "| source | groups | runnable | whole-suite timeout | with verdict | killed | >=2 killer units | of these >=2 call skeletons "
          "| type-only kill | timeout only |", "|---|---|---|---|---|---|---|---|---|---|"]
    for src, f in s["fault_level"].items():
        L.append(f"| {src} | {f['groups']} | {f['runnable']} | {f['whole_suite_timeout']} | {f['with_verdict']} | {f['killed']} | "
                 f"{f['two_plus_killer_units']} | {f['main_with_two_plus_skeletons']} | {f['type_only_kill']} | {f['timeout_only']} |")
    L += ["", "## Covariates (medians; shares)", "",
          "| tasks | n | LOC | methods | valid tests | groups | RQ2 pass@1 (original) | share csn | share supported |",
          "|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda x: "n/a" if x is None else (f"{x:.3f}" if isinstance(x, float) else str(x))  # noqa: E731
    for name, c in s["covariates"].items():
        L.append(f"| {name} | {c['tasks']} | {fmt(c['median_loc'])} | {fmt(c['median_methods'])} | {fmt(c['median_valid_tests'])} | "
                 f"{fmt(c['median_groups'])} | {fmt(c['median_rq2_pass1'])} | {fmt(c['share_csn'])} | {fmt(c['share_supported'])} |")
    p = s["projected_instances"]
    L += ["", "## Projected instances (input to the precision simulation, 10.17 §9)", "",
          f"- main tier, <=1 group per source per task: **{p['main_m1']}**; <=2 per source: {p['main_m2']}",
          f"- main-tier tasks with a reviewed contract (G tiers possible): {p['main_tasks_supported']}",
          f"- single-killer tier, <=1 per source per task: {p['single_m1']}",
          f"- main-tier tasks possibly over the size limit (upper bound: reference + all valid tests + feedback > "
          f"{SIZE_LIMIT_TOKENS} est. tokens): {len(s['possibly_oversized_main_tasks'])} {s['possibly_oversized_main_tasks'][:10]}"]
    return L


def evidence_lines(res: dict, task_info: dict, coupling: dict) -> list[str]:
    rows = {r["task"]: r for r in res["tasks"]}
    picks = sorted(random.Random(SHEET_SEED).sample(sorted(rows), min(SHEET_N, len(rows))))
    L = ["# RQ5 Phase 2 evidence sheet (hand check, 10.17 §11)", "",
         f"Seeded sample of {len(picks)} tasks (seed {SHEET_SEED}). Check for each group: the outcome strings, the "
         "validity of each test, the killer decision (behavioural: not `ordinary_pass`; exception oracle: not "
         "`expected_exception`; `timeout` never kills), units, tier, and the task criteria.", ""]
    for t in picks:
        r, info = rows[t], task_info[t]
        progs = {p["id"]: p for p in coupling.get(t, {}).get("programs", []) if p.get("kind") == "mutant"}
        L += [f"## {t}", "", f"C1 {r['C1']} (reference clean {r['reference_clean']}) | C2 {r['C2']} | C3 {r['C3']} | "
              f"C4 {r['C4']} | depth {r['depth']} | supported {r['supported']} | valid tests {r['n_valid_tests']} "
              f"in {r['n_units']} units", "", "valid tests: " + ", ".join(
                  f"{n} ({'beh' if v == VALID_BEHAVIOURAL else 'exc'})" for n, v in sorted(info["valid"].items())), "",
              "| group | source | p_passed_all | outcomes (valid tests) | killers | units | skeletons | tier |",
              "|---|---|---|---|---|---|---|---|"]
        for g in r["groups"]:
            prog = progs.get(g["group_id"], {})
            outs = prog.get("p_outcomes") or {}
            o = " ".join(f"{n}={outs.get(n)}" for n in sorted(info["valid"])) if outs else g.get("verdict")
            L.append(f"| {g['group_id']} | {g['source']} | {prog.get('p_passed_all')} | {o} | "
                     f"{', '.join(g.get('killer_tests', [])) or '-'} | {g.get('killer_units', '-')} | "
                     f"{g.get('killer_skeletons', '-')} | {g['tier']} |")
        L.append("")
    return L


# ---------------------------------------------------------------------------
# Loading (freia)
# ---------------------------------------------------------------------------

def read_dir(path: Path, name: str, labels: list[str]) -> dict:
    return {t: json.loads((path / t / name).read_text(encoding="utf-8")) for t in labels if (path / t / name).is_file()}


def rq2_pass1(baseline: Path, label: str) -> Optional[float]:
    p = baseline / "rq2" / "evaluate" / label / "pass_rates.json"
    if not p.is_file():
        return None
    cells = json.loads(p.read_text(encoding="utf-8")).get("original", {})
    vals = [c["pass@1"] for c in cells.values() if c.get("pass@1") is not None]
    return sum(vals) / len(vals) if vals else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--coupling", type=Path, required=True, help="coupling run with per-task detection.json (full_v2)")
    ap.add_argument("--witness", type=Path, required=True, help="witness full run (per-task witness.json)")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)

    cfg = ec.load_ext_config(args.config)
    tasks, gated = ec.load_tasks(cfg, ungated=False)          # gate verdicts are required (freia)
    from meta_real_eval.benchmarks import get_benchmark
    bench = get_benchmark(cfg)
    cohorts = json.loads((ec.PROTOCOL_DIR / "cohorts_v1.json").read_text(encoding="utf-8"))
    eval_tasks = sorted(cohorts["evaluation_candidates"])
    split_path = ec.PROTOCOL_DIR / "fault_split_v1.json"
    sgroups, sides = load_split(split_path)

    task_info = {}
    for t in eval_tasks:
        if t not in tasks:
            continue
        task = tasks[t]
        valid = {n: v["validity"] for n, v in task.meta["tests"].items() if v["validity"] in VALID}
        tree = ast.parse(task.test_code)
        srcs = [ast.get_source_segment(task.test_code, n) or "" for n in ast.walk(tree)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in valid]
        task_info[t] = {"valid": valid, "test_code": task.test_code, "reference": bench.mutation_source(task),
                        "valid_test_sources": srcs}
    coupling = read_dir(args.coupling, "detection.json", eval_tasks)
    witness = read_dir(args.witness, "witness.json", eval_tasks)
    missing_det = sorted(set(eval_tasks) - set(coupling))
    if missing_det:
        raise SystemExit(f"CHECK FAILED: {len(missing_det)} evaluation tasks without detection.json under {args.coupling}, "
                         f"e.g. {missing_det[:5]}")
    split_eval = sum(len(sgroups.get(t, {})) for t in eval_tasks)
    rq2 = {t: rq2_pass1(Path(cfg.extensions.baseline_scores), t) for t in eval_tasks}

    res = audit(eval_tasks, task_info, sgroups, sides, coupling, witness, rq2)
    meta = {"authoritative": gated and all(d.get("gated") for d in coupling.values())
            and all(w.get("gated") for w in witness.values()),
            "witness_tasks": len(witness), "coupling_tasks": len(coupling), "groups_in_split": split_eval}
    res["meta"] = meta
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "criteria_matrix.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    lines = report_lines(res, meta)
    (args.out / "criteria_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (args.out / "evidence_sheet.md").write_text("\n".join(evidence_lines(res, task_info, coupling)) + "\n", encoding="utf-8")
    from meta_real_eval.core.provenance import write_run_manifest
    write_run_manifest(args.out, stage="rq5_phase2_criteria", config_path=args.config,
                       inputs={"fault_split": split_path, "cohorts": ec.PROTOCOL_DIR / "cohorts_v1.json"},
                       seeds={"evidence_sheet": SHEET_SEED},
                       settings={"coupling": args.coupling.as_posix(), "witness": args.witness.as_posix(),
                                 "size_limit_tokens": SIZE_LIMIT_TOKENS},
                       checks={**meta, "pins": ec.pins_ok(cfg)})
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
