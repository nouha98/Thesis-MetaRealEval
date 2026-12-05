"""Can a mutation operator produce a mutant strictly coupled to each reviewed fault class? (protocol 9.5,
classification rule of 2026-12-05; read-only, post hoc.)

    python scripts/coupling_operator_reach.py --config config/tier2_extensions.yaml \
        --dir results_tier2_ext/coupling/full_v2/qualitative --carry-from results_tier2_ext/coupling/full/qualitative

For every case in <dir>/sample.json, every single edit of the reference from three families runs on the
task's primary pool with the pipeline's own runner and comparison (two runs, masked cells dropped), and
pc = |K & D| / |K| is computed against the class's detecting tests D (from sample.json):
  operators  AOR, ROR and SDL as implemented, at every site (no 5-per-operator cap; SDL deletes top-level
             statements of the target class's methods);
  stronger   the same operators as Major implements them (Just et al. 2014): ROR also replaces a
             comparison with True / False, SDL also deletes nested statements (a block's only statement
             becomes `pass`);
  other      standard operators outside the set: string constant -> '' ('x' if already empty),
             number -> +1, condition (if / while / conditional expression / and-or operand) -> True / False,
             return value -> None.
An edit that gives the same program as an earlier one is run once, under the earlier family.

Writes <dir>/operator_reach.csv. Per family it records the highest pc, the edit that reaches it (among
ties the one that fails most tests), how many tests that edit fails (n_kill), how many edits reach
pc = 1 (n_coupled) and how many would by chance (expected_chance: for every edit, the probability that a
random kill set with the same number of p and gen tests lies inside D, summed). `difference` is the
reference/fault disagreement on the first detecting test (p tests first), rerun here.
Rule (protocol 9.5, 2026-12-05): weak operator if some edit of
`operators` or `stronger` has pc = 1; missing operator if only `other` reaches pc = 1; otherwise "manual"
(no applicable operator or unclear, decided by hand). Rule 1 (reference-specific) is decided by hand first.
With --carry-from, also writes <dir>/classification_revised.csv: the earlier label of the same class (joined
on task and class id), the rule's label, and `final` prefilled (an earlier reference-specific label is kept;
"manual" rows are left empty for the rater).
"""

from __future__ import annotations

import argparse
import ast
import copy
import csv
import dataclasses
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_coupling as ac  # noqa: E402
import ext_common as ec  # noqa: E402
from run_coupling import solution_programs  # noqa: E402
from run_witness import contract_for  # noqa: E402

from meta_real_eval.benchmarks import get_benchmark, witness  # noqa: E402
from meta_real_eval.benchmarks.detection import prepare_primary, primary_cells  # noqa: E402
from meta_real_eval.core import canary  # noqa: E402
from meta_real_eval.oracles.coupling import SPEC  # noqa: E402
from meta_real_eval.stage0 import corpus_builder as cb  # noqa: E402

FAMILIES = ("operators", "stronger", "other")
REF_SPECIFIC = "reference-specific / not a real fault"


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


def pc(detect, masked, tests, detecting) -> float | None:
    """|K & D| / |K| over the analysis tests minus the edit's own masked cells; None if K is empty."""
    valid = set(tests) - set(masked)
    k, d = set(detect) & valid, set(detecting) & valid
    return len(k & d) / len(k) if k else None


def kill_set(detect, masked, tests, detecting) -> tuple[set, set, set]:
    """(valid tests, K, D) restricted to the analysis tests minus the edit's own masked cells."""
    valid = set(tests) - set(masked)
    return valid, set(detect) & valid, set(detecting) & valid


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


def difference(ctx: dict, code: str, detecting: list[str]) -> tuple[str, str]:
    """(test id, what differs) on the class's first detecting test, p tests first."""
    ordered = sorted(detecting, key=lambda t: (not t.startswith("p:"), t))
    settings = witness.WitnessSettings(**ctx["settings"])
    for tid in ordered[:1]:
        pool_name, sid = tid.split(":", 1)
        pool = ctx["pools"][pool_name]
        entry = next(e for e in pool["entries"] if e["scenario"]["scenario_id"] == sid)
        try:
            cand = witness._run(ctx["module"], code, pool["header"], [entry["scenario"]], settings, ctx["rules"])[0]
            res = witness.compare(entry, cand, ctx["rules"])
        except Exception as exc:
            return tid, f"runner error: {type(exc).__name__}"
        if res["nontermination"]:
            return tid, "nontermination"
        return tid, str(res["api"]["detail"])[:300] if res["api"] else "no difference on this rerun"
    return "", ""


def rule_label(best: dict) -> str:
    if any(best[f]["pc"] == 1.0 for f in ("operators", "stronger")):
        return "weak operator"
    return "missing operator" if best["other"]["pc"] == 1.0 else "manual"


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
    """Earlier labels joined on (task, class id); `final` prefilled by the rule."""
    old_sample = {c["case"]: c for c in json.loads((old_dir / "sample.json").read_text(encoding="utf-8"))}
    old = {(old_sample[int(r["case"])]["task"], old_sample[int(r["case"])]["class_id"]): r["final"]
           for r in csv.DictReader(open(old_dir / "classification_final.csv", encoding="utf-8-sig"))}
    out = []
    for r in rows:
        before = old.get((r["task"], r["class_id"]), "")
        final = REF_SPECIFIC if before == REF_SPECIFIC else "" if r["rule_label"] == "manual" else r["rule_label"]
        out.append({"case": r["case"], "task": r["task"], "class_id": r["class_id"], "original_label": before,
                    "rule_label": r["rule_label"], "final": final,
                    "note": "rule 1 kept from the earlier review" if before == REF_SPECIFIC else
                            "no earlier label (new in this sample)" if not before else ""})
    return out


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
    dets = {d["task"]: d for d in ac.load_run(args.dir.parent)}
    policy = dataclasses.replace(cfg.extensions.exec_policy.to_policy(), isolate_home=True)
    policy.activate()
    canary.require_canary(policy=policy, timeout_s=cfg.execution.timeout_s, warmup=True)
    tasks, gated = ec.load_tasks(cfg, args.ungated)
    bench, baseline = get_benchmark(cfg), Path(cfg.extensions.baseline_scores)
    sp = SPEC["primary_pool"]
    rows = []
    for label in sorted({c["task"] for c in cases}):
        task = tasks[label]
        contract, _ = contract_for(label)
        excluded = set(task.meta.get("scenarios", {}).get("excluded", {})) if gated else set()
        ctx = prepare_primary(task, contract, sp["n_generated"], cfg.extensions.seed + sp["seed_offset"],
                              excluded, gated, sp["timeout_s"], sp["max_calls"])
        tests = ac.inputs(dets[label])[0]
        if not set(tests) <= set(ctx["tests"]):        # the regenerated pool must be the run's pool
            raise SystemExit(f"{label}: regenerated pool lacks {len(set(tests) - set(ctx['tests']))} analysis tests")
        progs = edits(task.reference_code, contract["class_name"])
        cells = run_all(ctx, [code for _, _, code in progs], args.workers)
        n_err = sum(e is not None for _, _, e in cells)
        print(f"[{label}] {len(progs)} edits " + ", ".join(f"{f} {sum(p[0] == f for p in progs)}" for f in FAMILIES)
              + f"; runner errors {n_err}", flush=True)
        faults = {m["id"]: code for m, code in solution_programs(label, task, bench, baseline)[0]}
        for c in (c for c in cases if c["task"] == label):
            best = {f: {"pc": None, "edit": "", "n_kill": 0, "n_coupled": 0, "expected_chance": 0.0}
                    for f in FAMILIES}
            for (fam, desc, _), (detect, masked, err) in zip(progs, cells):
                v = None if err else pc(detect, masked, tests, c["detecting_tests"])
                if v is None:
                    continue
                b = best[fam]
                n_kill = len(kill_set(detect, masked, tests, c["detecting_tests"])[1])
                b["n_coupled"] += v == 1.0
                b["expected_chance"] += chance(detect, masked, tests, c["detecting_tests"])
                if b["pc"] is None or (v, n_kill) > (b["pc"], b["n_kill"]):
                    b["pc"], b["edit"], b["n_kill"] = v, desc, n_kill
            tid, what = difference(ctx, faults[c["class_id"]], c["detecting_tests"])
            rows.append({"case": c["case"], "task": label, "class_id": c["class_id"],
                         "n_detecting": c["n_detecting"], "n_tests": c["n_tests"],
                         **{f"{f}_{k}": ("" if best[f][k] is None else
                                         round(best[f][k], 4) if k in ("pc", "expected_chance") else best[f][k])
                            for f in FAMILIES for k in ("pc", "n_coupled", "expected_chance", "n_kill", "edit")},
                         "difference_test": tid, "difference": what,
                         "runner_errors": n_err, "rule_label": rule_label(best)})
    rows.sort(key=lambda r: r["case"])
    with open(args.dir / "operator_reach.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {args.dir / 'operator_reach.csv'}: " +
          ", ".join(f"{k} {sum(r['rule_label'] == k for r in rows)}" for k in ("weak operator", "missing operator", "manual")))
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
