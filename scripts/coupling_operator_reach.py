"""Can a mutation operator produce a mutant strictly coupled to each reviewed fault class? (protocol 9.5,
classification rule of 2026-12-05; read-only, post hoc.)

    python scripts/coupling_operator_reach.py --config config/tier2_extensions.yaml \
        --dir results_tier2_ext/coupling/full_v2/qualitative --carry-from results_tier2_ext/coupling/full/qualitative

Generated test pools differ between scripts: Hypothesis draws constants from whatever local modules are
loaded (protocol 9.10). So everything here is measured on one pool built by this script: the reference, the
faulty solution of every case in <dir>/sample.json (its class representative), the task's generated operator
mutants and every single edit. The faults' detecting tests D come from these runs, never from sample.json.

Single edits of the reference, three families (an edit that gives an earlier program is run once):
  operators  AOR, ROR and SDL as implemented, at every site (no 5-per-operator cap; SDL deletes top-level
             statements of the target class's methods);
  stronger   the same operators as Major implements them (Just et al. 2014): ROR also replaces a
             comparison with True / False, SDL also deletes nested statements (a block's only statement
             becomes `pass`);
  other      standard operators outside the set: string constant -> '' ('x' if already empty),
             number -> +1, condition (if / while / conditional expression / and-or operand) -> True / False,
             return value -> None.
Rule (protocol 9.5): weak operator if some edit of `operators` or `stronger` has pc = |K & D| / |K| = 1;
missing operator if only `other` reaches pc = 1; otherwise "manual" (no applicable operator or unclear,
decided by hand). Rule 1 (reference-specific) is decided by hand first, for every case. The rule is not
applied when the fault errors, is not detected, fails every test, or is coupled to one of the task's
generated operator mutants on this pool; the row then names that problem.

Writes into <dir>:
  operator_reach.csv   per case: D size here and in the stored run, P-test detections in both (P scenarios
                       are the same in every pool, generated ones are not), the best generated operator
                       mutant here, and per family the highest pc, the edit (among ties the one that
                       fails most tests), its n_kill, the number of coupled edits and the number expected by
                       chance (random kill sets with the same number of p and gen tests, summed over edits);
  review_evidence.md   per task the reference; per case three detecting scenarios of THIS pool in full, ALL
                       detecting tests grouped by the call where the fault first differs (also the CSV column
                       differing_calls), and the fault's diff without docstrings;
The pool is built without Hypothesis's local-constant draws (freeze_hypothesis_constants), so reruns and
edits of this script give the same pool.
  classification_revised.csv (with --carry-from)  the earlier label of the same class, the rule's label and
                       `final` prefilled by the rule ("manual" rows empty).
"""

from __future__ import annotations

import argparse
import ast
import copy
import csv
import dataclasses
import difflib
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ext_common as ec  # noqa: E402
from run_coupling import mutant_programs, solution_programs  # noqa: E402
from run_witness import contract_for  # noqa: E402

from meta_real_eval.benchmarks import contracts as C  # noqa: E402
from meta_real_eval.benchmarks import get_benchmark, witness  # noqa: E402
from meta_real_eval.benchmarks.detection import prepare_primary, primary_cells  # noqa: E402
from meta_real_eval.core import canary  # noqa: E402
from meta_real_eval.oracles.coupling import SPEC  # noqa: E402
from meta_real_eval.oracles.fault_groups import load_split  # noqa: E402
from meta_real_eval.stage0 import corpus_builder as cb  # noqa: E402

FAMILIES = ("operators", "stronger", "other")
N_EXAMPLES = 3
DIFF_LINES = 400


def freeze_hypothesis_constants() -> None:
    """Hypothesis otherwise also draws constants from the local source files loaded in this process (9.10),
    so the pool would change with any edit of this script. Here no local constants are used: the pool is the
    same on every run. Hypothesis internals, pinned version 6.170.15."""
    from hypothesis.internal.conjecture import providers
    empty = providers.Constants()
    providers._get_local_constants = lambda: empty
    providers.CONSTANTS_CACHE.cache.clear()


def _slots(tree):
    """(parent position in ast.walk order, parent, field, list index or None, child) for every child node."""
    nodes = list(ast.walk(tree))
    pos = {id(n): i for i, n in enumerate(nodes)}
    for n in nodes:
        for field, val in ast.iter_fields(n):
            for k, v in (enumerate(val) if isinstance(val, list) else [(None, val)]):
                if isinstance(v, ast.AST):
                    yield pos[id(n)], n, field, k, v


def _apply(tree, parent: int, field: str, k, new):
    """A copy of `tree` with one child replaced by `new` (a list element is deleted when `new` is None)."""
    t = copy.deepcopy(tree)
    node = list(ast.walk(t))[parent]          # walk order is the same on a deep copy
    if k is None:
        setattr(node, field, new)
    elif new is None:
        del getattr(node, field)[k]
    else:
        getattr(node, field)[k] = new
    return t


def edits(ref: str, class_name: str) -> list[tuple[str, str, str]]:
    """(family, description, program) for every single edit of the reference, without duplicates."""
    tree = ast.parse(ref)
    seen, out = {ast.unparse(tree)}, []

    def emit(family, desc, t):
        try:
            code = ast.unparse(t)
        except Exception:                      # an edit that cannot be written back is skipped
            return
        if code not in seen:
            seen.add(code)
            out.append((family, desc, code))

    for i, n in enumerate(cb._binop_slots(tree)):
        for r in cb._ARITH_REPLACEMENTS[type(n.op)]:
            emit("operators", f"AOR line {n.lineno}: {type(n.op).__name__} -> {r.__name__}",
                 cb._apply_aor(tree, i, r))
    for i, (n, j) in enumerate(cb._cmp_slots(tree)):
        for r in cb._CMP_REPLACEMENTS[type(n.ops[j])]:
            emit("operators", f"ROR line {n.lineno}: {type(n.ops[j]).__name__} -> {r.__name__}",
                 cb._apply_ror(tree, i, r))
    funcs = cb._function_defs(tree)
    methods = {id(f) for c in tree.body if isinstance(c, ast.ClassDef) and c.name == class_name
               for f in c.body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))}
    for p, f in enumerate(funcs):
        if id(f) in methods:
            for s in cb._deletable_stmt_indices(f):
                emit("operators", f"SDL {f.name}: top-level statement {s}", cb._apply_sdl_at(tree, p, s))

    inside = {id(n) for f in funcs for n in ast.walk(f) if n is not f}
    slots = list(_slots(tree))
    for parent, pnode, field, k, v in slots:
        line = getattr(v, "lineno", "?")
        if isinstance(v, ast.Compare) and any(type(o) in cb._CMP_REPLACEMENTS for o in v.ops):
            for b in (True, False):
                emit("stronger", f"ROR line {line}: comparison -> {b}", _apply(tree, parent, field, k, ast.Constant(b)))
        if isinstance(v, ast.stmt) and k is not None and id(v) in inside and not cb._is_docstring(v):
            new = None if len(getattr(pnode, field)) > 1 else ast.Pass()
            emit("stronger", f"SDL line {line}: delete {type(v).__name__}", _apply(tree, parent, field, k, new))
    for parent, pnode, field, k, v in slots:
        line = getattr(v, "lineno", "?")
        if isinstance(v, ast.Constant) and not isinstance(pnode, ast.Expr):        # not docstrings
            if isinstance(v.value, str):
                emit("other", f"string line {line}: {v.value[:20]!r} -> {'' if v.value else 'x'!r}",
                     _apply(tree, parent, field, k, ast.Constant("" if v.value else "x")))
            elif isinstance(v.value, (int, float)) and not isinstance(v.value, bool):
                emit("other", f"number line {line}: {v.value!r} -> +1", _apply(tree, parent, field, k, ast.Constant(v.value + 1)))
        if (field == "test" and isinstance(pnode, (ast.If, ast.While, ast.IfExp))) or \
                (field == "values" and isinstance(pnode, ast.BoolOp)):
            for b in (True, False):
                emit("other", f"condition line {line} -> {b}", _apply(tree, parent, field, k, ast.Constant(b)))
        if isinstance(v, ast.Return) and v.value is not None and k is not None and \
                not (isinstance(v.value, ast.Constant) and v.value.value is None):
            emit("other", f"return line {line} -> None",
                 _apply(tree, parent, field, k, ast.Return(value=ast.Constant(None))))
    return out


def kill_set(detect, masked, tests, detecting) -> tuple[set, set, set]:
    """(valid tests, K, D) restricted to the analysis tests minus the edit's own masked cells."""
    valid = set(tests) - set(masked)
    return valid, set(detect) & valid, set(detecting) & valid


def pc(detect, masked, tests, detecting) -> float | None:
    """|K & D| / |K|; None if K is empty."""
    _, k, d = kill_set(detect, masked, tests, detecting)
    return len(k & d) / len(k) if k else None


def chance(detect, masked, tests: dict, detecting) -> float:
    """P(a random kill set with the same number of tests per source lies inside D); 0 for an empty K.
    `tests` maps test id to its source (p / gen), the strata of the study's null."""
    valid, k, d = kill_set(detect, masked, tests, detecting)
    if not k:
        return 0.0
    p = 1.0
    for source in {tests[t] for t in valid}:
        n = sum(tests[t] == source for t in k)
        p *= math.comb(sum(tests[t] == source for t in d), n) / math.comb(sum(tests[t] == source for t in valid), n)
    return p


def analysis_tests(pool_tests: dict, reference: tuple, others: list[tuple]) -> dict:
    """The pool's valid tests minus those unstable on the reference or masked for any of `others` (the rule
    of analyze_coupling.inputs, applied to the programs run here). Cells are (detect, masked, error)."""
    drop = set(reference[0] or ()) | set(reference[1] or ())
    for _, masked, _ in others:
        drop |= set(masked or ())
    return {t: s for t, s in pool_tests.items() if t not in drop}


def reach(tests: dict, detecting: set, progs: list[tuple], cells: list[tuple]) -> dict:
    """Per family: the best pc against `detecting`, its edit and n_kill, coupled edits observed and expected."""
    best = {f: {"pc": None, "n_coupled": 0, "expected_chance": 0.0, "n_kill": 0, "edit": ""} for f in FAMILIES}
    for (family, desc, _), (detect, masked, err) in zip(progs, cells):
        v = None if err else pc(detect, masked, tests, detecting)
        if v is None:
            continue
        b = best[family]
        n_kill = len(kill_set(detect, masked, tests, detecting)[1])
        b["n_coupled"] += v == 1.0
        b["expected_chance"] += chance(detect, masked, tests, detecting)
        if b["pc"] is None or (v, n_kill) > (b["pc"], b["n_kill"]):
            b["pc"], b["edit"], b["n_kill"] = v, desc, n_kill
    return best


def rule_label(best: dict) -> str:
    if any(best[f]["pc"] == 1.0 for f in ("operators", "stronger")):
        return "weak operator"
    return "missing operator" if best["other"]["pc"] == 1.0 else "manual"


def pool_status(fault_error, detecting: set, tests: dict, generated_pc) -> str | None:
    """Why the rule cannot be applied on this pool, or None. The class was a near-miss and uncoupled on the
    detection run's pool; on this pool it may not be (9.10). Such cases are decided by hand."""
    if fault_error:
        return "runner error on the fault"
    if not detecting:
        return "not detected on this pool"
    if detecting == set(tests):
        return "fails every test on this pool"          # then any edit would count as coupled
    if generated_pc == 1.0:
        return "a generated operator mutant is coupled on this pool"
    return None


def examples(ctx: dict, code: str, detecting, n: int = N_EXAMPLES) -> list[tuple[str, list[str], str]]:
    """(test id, scenario steps, what differs) for the first n detecting tests of this pool, p tests first."""
    settings = witness.WitnessSettings(**ctx["settings"])
    out = []
    for tid in sorted(detecting, key=lambda t: (not t.startswith("p:"), t))[:n]:
        pool_name, sid = tid.split(":", 1)
        pool = ctx["pools"][pool_name]
        entry = next(e for e in pool["entries"] if e["scenario"]["scenario_id"] == sid)
        try:
            cand = witness._run(ctx["module"], code, pool["header"], [entry["scenario"]], settings, ctx["rules"])[0]
            res = witness.compare(entry, cand, ctx["rules"])
            what = ("nontermination" if res["nontermination"]
                    else str(res["api"]["detail"])[:300] if res["api"] else "no difference on this rerun")
        except Exception as exc:
            what = f"runner error: {type(exc).__name__}"
        out.append((tid, [s["src"] for s in entry["scenario"]["steps"]], what))
    return out


def all_differences(ctx: dict, code: str, detecting) -> list[tuple[str, str, str, str]]:
    """(test id, callable, kind, "step -> difference") for EVERY detecting test, from one run of the fault."""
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
            out += [(tid, "?", f"runner error: {type(exc).__name__}", "") for tid, _ in items]
            continue
        for (tid, _), e, cand in zip(items, chosen, cands):
            res = witness.compare(e, cand, ctx["rules"])
            api = res["api"]
            if api:
                step = e["scenario"]["steps"][api["step"]]["src"] if api["step"] is not None else ""
                name = (C.step_callable(step, pool["alias"], ctx["class_name"]) or step[:30]) if step else "(crash)"
                kind = "exception" if api["kind"] == "api_exception" else "value"
                out.append((tid, name, kind, f"{step[:80]} -> {str(api['detail'])[:120]}"))
            else:
                out.append((tid, "?", "nontermination" if res["nontermination"] else "no difference on this rerun", ""))
    return out


def group_differences(diffs) -> list[tuple[str, str, int, list[str]]]:
    """(callable, kind, number of tests, up to two examples), largest group first."""
    groups: dict = {}
    for tid, name, kind, example in diffs:
        groups.setdefault((name, kind), []).append(f"`{tid}`: {example}" if example else f"`{tid}`")
    return sorted(((n, k, len(v), v[:2]) for (n, k), v in groups.items()), key=lambda g: (-g[2], g[0], g[1]))


def bare(src: str) -> str:
    """The program without docstrings and comments, for a readable diff."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return src
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.stmt) and cb._is_docstring(body[0]):
            node.body = body[1:] or [ast.Pass()]
    return ast.unparse(tree)


def evidence_block(case: int, rule: str, n_here: int, n_tests: int, shown, ref: str, fault: str,
                   groups=()) -> list[str]:
    lines = difflib.unified_diff(bare(ref).splitlines(), bare(fault).splitlines(), "reference", "fault",
                                 n=2, lineterm="")
    diff = list(lines)
    md = [f"### Case {case}", "", f"Rule result: **{rule}**. Detected by {n_here} of {n_tests} tests.", ""]
    for tid, steps, what in shown:
        md += [f"Detecting scenario `{tid}`, difference: `{what}`", "", "```python", *steps, "```", ""]
    if groups:
        md += [f"All {n_here} detecting tests, by the call where the fault first differs:", ""]
        for name, kind, n, ex in groups:
            md += [f"- `{name}` ({kind}): {n} test(s)"] + [f"  - {e}" for e in ex]
        md += [""]
    md += ["```diff", *diff[:DIFF_LINES],
           *([f"... ({len(diff) - DIFF_LINES} more lines)"] if len(diff) > DIFF_LINES else []), "```", "",
           "Reference-specific (rule 1)? ____   Label: ____", ""]
    return md


_W: dict = {}


def _init(ctx):
    _W["ctx"] = ctx


def _job(code):
    try:
        c = primary_cells(_W["ctx"], code)
        return c["detect"], c["masked"], None
    except Exception as exc:
        return None, None, f"{type(exc).__name__}: {exc}"[:200]


def run_all(ctx, codes, workers):
    if workers > 1 and len(codes) > 1:
        try:
            with ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(ctx,)) as ex:
                return list(ex.map(_job, codes))
        except BrokenProcessPool:
            print("worker pool broke; running serially", flush=True)
    _init(ctx)
    return [_job(c) for c in codes]


def carry(old_dir: Path, rows: list[dict]) -> list[dict]:
    """Earlier labels joined on (task, class id), next to the rule's label. No earlier label is carried into
    `final`: the first review's scenarios came from another pool (9.10), so rule 1 is checked again."""
    old_sample = {c["case"]: c for c in json.loads((old_dir / "sample.json").read_text(encoding="utf-8"))}
    old = {(old_sample[int(r["case"])]["task"], old_sample[int(r["case"])]["class_id"]): r["final"]
           for r in csv.DictReader(open(old_dir / "classification_final.csv", encoding="utf-8-sig"))}
    return [{"case": r["case"], "task": r["task"], "class_id": r["class_id"],
             "original_label": old.get((r["task"], r["class_id"]), ""), "rule_label": r["rule_label"],
             "final": r["rule_label"] if r["rule_label"] in ("weak operator", "missing operator") else "",
             "note": ""} for r in rows]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    ap.add_argument("--dir", type=Path, required=True, help="<run>/qualitative with sample.json")
    ap.add_argument("--carry-from", type=Path, help="earlier qualitative dir (sample.json, classification_final.csv)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--ungated", action="store_true")
    args = ap.parse_args()
    cfg = ec.load_ext_config(args.config)
    cases = json.loads((args.dir / "sample.json").read_text(encoding="utf-8"))
    freeze_hypothesis_constants()
    policy = dataclasses.replace(cfg.extensions.exec_policy.to_policy(), isolate_home=True)
    policy.activate()
    canary.require_canary(policy=policy, timeout_s=cfg.execution.timeout_s, warmup=True)
    tasks, gated = ec.load_tasks(cfg, args.ungated)
    bench, baseline = get_benchmark(cfg), Path(cfg.extensions.baseline_scores)
    groups, _ = load_split(ec.PROTOCOL_DIR / "fault_split_v1.json")
    sp = SPEC["primary_pool"]
    rows = []
    md = ["# Review evidence (all scenarios and differences come from one test pool)", "",
          "Decide rule 1 first for every case, from the list of ALL detecting tests (not only the examples): "
          "rule 1 applies only if every group concerns an output that the docstring or contract leaves "
          "unspecified, or where the reference contradicts the docstring. Then, for \"manual\" cases only: "
          "*no applicable operator* when the detections come from a redesign (another algorithm, data "
          "representation or interface), *unclear* otherwise. A case whose rule result names a problem with "
          "this pool (runner error, not detected, fails every test, coupled to a generated mutant) is "
          "*unclear* unless rule 1 applies.", ""]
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
        progs = edits(task.reference_code, contract["class_name"])
        codes = [task.reference_code, *faults, *generated, *(code for _, _, code in progs)]
        cells = run_all(ctx, codes, args.workers)
        a, b = 1 + len(faults), 1 + len(faults) + len(generated)
        ref_cells, fault_cells, gen_cells, edit_cells = cells[0], cells[1:a], cells[a:b], cells[b:]
        if ref_cells[2]:
            raise SystemExit(f"{label}: the reference did not run: {ref_cells[2]}")
        tests = analysis_tests(ctx["tests"], ref_cells, fault_cells + gen_cells)
        n_err = sum(e is not None for _, _, e in cells)
        print(f"[{label}] {len(progs)} edits " + ", ".join(f"{f} {sum(p[0] == f for p in progs)}" for f in FAMILIES)
              + f"; {len(tests)} tests; runner errors {n_err}", flush=True)
        md += [f"## {label}", "", "Reference:", "", "```python", task.reference_code.rstrip(), "```", ""]
        for c, fault, cell in zip(mine, faults, fault_cells):
            d = set(cell[0] or ()) & set(tests)
            best = reach(tests, d, progs, edit_cells)
            gen_pc = [pc(det, masked, tests, d) for det, masked, err in gen_cells if not err]
            gen_pc = max((v for v in gen_pc if v is not None), default=None)
            rule = pool_status(cell[2], d, tests, gen_pc) or rule_label(best)
            shown = examples(ctx, fault, d)
            diff_groups = group_differences(all_differences(ctx, fault, d))
            p_stored = {t for t in c["detecting_tests"] if t.startswith("p:")}     # P scenarios: same in every pool
            p_here = {t for t in d if t.startswith("p:")}
            rows.append({"case": c["case"], "task": label, "class_id": c["class_id"],
                         "n_detecting_stored": c["n_detecting"], "n_detecting_here": len(d), "n_tests_here": len(tests),
                         "p_detecting_stored": len(p_stored), "p_detecting_here": len(p_here),
                         "p_detecting_both": len(p_stored & p_here),
                         "generated_operator_pc": "" if gen_pc is None else round(gen_pc, 4),
                         **{f"{f}_{k}": ("" if best[f][k] is None else
                                         round(best[f][k], 4) if k in ("pc", "expected_chance") else best[f][k])
                            for f in FAMILIES for k in ("pc", "n_coupled", "expected_chance", "n_kill", "edit")},
                         "differing_calls": "; ".join(f"{n}:{k} {cnt}" for n, k, cnt, _ in diff_groups),
                         "runner_errors": n_err, "rule_label": rule})
            md += evidence_block(c["case"], rule, len(d), len(tests), shown, task.reference_code, fault,
                                 diff_groups)
    rows.sort(key=lambda r: r["case"])
    with open(args.dir / "operator_reach.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (args.dir / "review_evidence.md").write_text("\n".join(md), encoding="utf-8")
    counts = {}
    for r in rows:
        counts[r["rule_label"]] = counts.get(r["rule_label"], 0) + 1
    print(f"wrote {args.dir / 'operator_reach.csv'}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    print(f"P-test detections, stored run vs this pool: {sum(r['p_detecting_stored'] for r in rows)} vs "
          f"{sum(r['p_detecting_here'] for r in rows)}, in both {sum(r['p_detecting_both'] for r in rows)}")
    if args.carry_from:
        rev = carry(args.carry_from, rows)
        with open(args.dir / "classification_revised.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rev[0]))
            w.writeheader()
            w.writerows(rev)
        print(f"wrote {args.dir / 'classification_revised.csv'} ({sum(not r['final'] for r in rev)} rows to decide by hand)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
