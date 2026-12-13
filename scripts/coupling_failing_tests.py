"""Every failing test of each reviewed fault class, for the AI-assisted labelling of protocol 9.5
(amendment 2026-12-13; read-only, post hoc).

    python scripts/coupling_failing_tests.py --config config/tier2_extensions.yaml \
        --dir results_tier2_ext/coupling/full_v2/qualitative

coupling_operator_reach.py groups all failing tests of a case by the call where the fault first differs, but
keeps only two examples per group. Rule 1 (reference-specific) holds only if EVERY failing test is on
behaviour the docstring leaves open, so the labelling needs every test. This script builds the same pool as
the reach script (same seed and generator, Hypothesis local constants frozen), runs the reference, the
faults of <dir>/sample.json and the task's generated operator mutants (they decide which tests are masked,
as in the reach script), and writes every failing test with its full scenario. It does not run the single
edits, so it is much faster than the reach script.

It stops with an error if any case's number of tests, number of failing tests or groups differ from
<dir>/operator_reach.csv: the labels must rest on exactly the tests the rule used.

Writes <dir>/failing_tests.json:
  {"tasks": {task: {"reference": code}},
   "cases": [{"case", "task", "class_id", "n_tests", "rule_label", "fault": code,
              "tests": [{"id", "call", "kind", "step", "steps": [rendered step, ...], "detail"}]}]}
"""

from __future__ import annotations

import argparse
import ast
import csv
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coupling_operator_reach as reach  # noqa: E402
import ext_common as ec  # noqa: E402
from run_coupling import mutant_programs, solution_programs  # noqa: E402
from run_witness import contract_for  # noqa: E402

from meta_real_eval.benchmarks import contracts as C  # noqa: E402
from meta_real_eval.benchmarks import get_benchmark, witness  # noqa: E402
from meta_real_eval.benchmarks.detection import prepare_primary  # noqa: E402
from meta_real_eval.core import canary  # noqa: E402
from meta_real_eval.oracles.coupling import SPEC  # noqa: E402
from meta_real_eval.oracles.fault_groups import load_split  # noqa: E402


def _names(src: str) -> set[str]:
    try:
        return {n.id for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Name)}
    except SyntaxError:
        return set()


def render_steps(steps: list[dict]) -> list[str]:
    """Step sources as code: `target = src` when a later step uses the target (obj, bool_0), else `src`."""
    out = []
    for i, st in enumerate(steps):
        tgt = st.get("target")
        used = tgt and any(tgt in _names(s["src"]) for s in steps[i + 1:])
        out.append(f"{tgt} = {st['src']}" if used else st["src"])
    return out


def differing_calls(tests: list[dict]) -> str:
    """The reach script's `differing_calls` string (group_differences order: largest group first)."""
    groups: dict = {}
    for t in tests:
        groups[(t["call"], t["kind"])] = groups.get((t["call"], t["kind"]), 0) + 1
    order = sorted(groups.items(), key=lambda g: (-g[1], g[0][0], g[0][1]))
    return "; ".join(f"{n}:{k} {cnt}" for (n, k), cnt in order)


def failing_tests(ctx: dict, code: str, detecting: set) -> list[dict]:
    """One row per failing test, from one run of the fault (the logic of reach.all_differences, with the
    full scenario and the untruncated difference)."""
    settings = witness.WitnessSettings(**ctx["settings"])
    by_pool: dict = {}
    for tid in sorted(detecting):
        pool_name, sid = tid.split(":", 1)
        by_pool.setdefault(pool_name, []).append((tid, sid))
    out = []
    for pool_name, items in by_pool.items():
        pool = ctx["pools"][pool_name]
        entries = {e["scenario"]["scenario_id"]: e for e in pool["entries"]}
        chosen = [entries[sid] for _, sid in items]
        try:
            cands = witness._run(ctx["module"], code, pool["header"], [e["scenario"] for e in chosen], settings,
                                 ctx["rules"])
        except Exception as exc:
            out += [{"id": tid, "call": "?", "kind": f"runner error: {type(exc).__name__}", "step": None,
                     "steps": render_steps(e["scenario"]["steps"]), "detail": ""}
                    for (tid, _), e in zip(items, chosen)]
            continue
        for (tid, _), e, cand in zip(items, chosen, cands):
            res = witness.compare(e, cand, ctx["rules"])
            api = res["api"]
            raw = e["scenario"]["steps"]
            row = {"id": tid, "step": None, "steps": render_steps(raw), "detail": ""}
            if api:
                step = raw[api["step"]]["src"] if api["step"] is not None else ""
                row["call"] = (C.step_callable(step, pool["alias"], ctx["class_name"]) or step[:30]) if step \
                    else "(crash)"
                row["kind"] = "exception" if api["kind"] == "api_exception" else "value"
                row["step"] = api["step"]
                row["detail"] = str(api["detail"])[:500]
            else:
                row["call"] = "?"
                row["kind"] = "nontermination" if res["nontermination"] else "no difference on this rerun"
            out.append(row)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    ap.add_argument("--dir", type=Path, required=True, help="<run>/qualitative with sample.json, operator_reach.csv")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--ungated", action="store_true")
    args = ap.parse_args()
    cfg = ec.load_ext_config(args.config)
    cases = json.loads((args.dir / "sample.json").read_text(encoding="utf-8"))
    stored = {int(r["case"]): r for r in csv.DictReader(open(args.dir / "operator_reach.csv", encoding="utf-8"))}
    reach.freeze_hypothesis_constants()
    policy = dataclasses.replace(cfg.extensions.exec_policy.to_policy(), isolate_home=True)
    policy.activate()
    canary.require_canary(policy=policy, timeout_s=cfg.execution.timeout_s, warmup=True)
    tasks, gated = ec.load_tasks(cfg, args.ungated)
    bench, baseline = get_benchmark(cfg), Path(cfg.extensions.baseline_scores)
    groups, _ = load_split(ec.PROTOCOL_DIR / "fault_split_v1.json")
    sp = SPEC["primary_pool"]
    out: dict = {"tasks": {}, "cases": []}
    problems = []
    for label in sorted({c["task"] for c in cases}):
        task = tasks[label]
        contract, _ = contract_for(label)
        excluded = set(task.meta.get("scenarios", {}).get("excluded", {})) if gated else set()
        ctx = prepare_primary(task, contract, sp["n_generated"], cfg.extensions.seed + sp["seed_offset"],
                              excluded, gated, sp["timeout_s"], sp["max_calls"])
        mine = [c for c in cases if c["task"] == label]
        solutions = {m["id"]: code for m, code in solution_programs(label, task, bench, baseline)[0]}
        faults = [solutions[c["class_id"]] for c in mine]
        generated = [code for m, code in mutant_programs(label, task, bench, groups, baseline)
                     if m["source"] == "operator" and code]
        cells = reach.run_all(ctx, [task.reference_code, *faults, *generated], args.workers)
        ref_cells, fault_cells, gen_cells = cells[0], cells[1:1 + len(faults)], cells[1 + len(faults):]
        if ref_cells[2]:
            raise SystemExit(f"{label}: the reference did not run: {ref_cells[2]}")
        tests = reach.analysis_tests(ctx["tests"], ref_cells, fault_cells + gen_cells)
        out["tasks"][label] = {"reference": task.reference_code}
        for c, fault, cell in zip(mine, faults, fault_cells):
            d = set(cell[0] or ()) & set(tests)
            rows = failing_tests(ctx, fault, d)
            s = stored[c["case"]]
            got = (len(tests), len(d), differing_calls(rows))
            want = (int(s["n_tests_here"]), int(s["n_detecting_here"]), s["differing_calls"])
            if got != want:
                problems.append(f"case {c['case']} ({label}): here {got}, operator_reach.csv {want}")
            out["cases"].append({"case": c["case"], "task": label, "class_id": c["class_id"], "n_tests": len(tests),
                                 "rule_label": s["rule_label"], "fault": fault, "tests": rows})
        print(f"[{label}] {len(mine)} case(s), {len(tests)} tests", flush=True)
    if problems:
        print("\n".join(problems))
        raise SystemExit(f"{len(problems)} case(s) differ from operator_reach.csv; nothing written")
    out["cases"].sort(key=lambda c: c["case"])
    path = args.dir / "failing_tests.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(len(c["tests"]) for c in out["cases"])
    print(f"wrote {path}: {len(out['cases'])} cases, {n} failing tests; all match operator_reach.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
