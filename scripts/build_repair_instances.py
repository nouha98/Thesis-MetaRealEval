"""RQ5 Phase 3: build the repair instances (decisions 10.17 §2, §6, §11, §14-§15; freia; no model is called).

    sbatch --array=0-24 scripts/slurm/submit_repair_instances.sh --tasks eval --out results_tier2_ext/rq5/instances
    sbatch --array=0-0  scripts/slurm/submit_repair_instances.sh --tasks dev  --out results_tier2_ext/rq5/instances_dev
    python scripts/build_repair_instances.py --combine --out results_tier2_ext/rq5/instances \
        [--phase2 results_tier2_ext/rq5/criteria/criteria_matrix.json]

Per task whose reference passed P in the coupling run (C1):
  1. reference check: every gate-valid test alone, twice; each must pass, else the task is excluded;
  2. exact killers (10.17 §14 correction 2): every gate-valid test alone, 5 times, exact scoring, on every
     runnable non-mixed group whose coupling run did not pass P. A test kills stably iff all 5 runs fail. A
     timed-out run is re-run once alone and the re-run counts; a timeout is never a kill;
  3. test units (identical bodies, or one body a contiguous run of the other with constants inlined: 10.17
     §18-§19; a task whose reference failed in an earlier Phase 3 run (--prior-runs) is excluded), tiers (main: >= 2
     stable killer units; single: exactly 1), keyed V/P split, keyed selection of
     <= 1 group per source, task and tier, and one arm-C instance per task among the selected main instances;
  4. covariates: P strength, P-informative, near-duplicate diagnostic, fault visibility, size estimate;
  5. G_hidden on tasks with a reviewed, supported contract: a fresh generated pool (seed offset +2, n = 120,
     Hypothesis local constants off, 9.10), deduplicated against the stored witness scenarios, the regenerated
     witness, coupling and A2 pools and the P scenarios; the reference must not be detected; detection of the
     starting fault (two runs) gives the G tier. The pool is stored so that grading replays it.
--combine merges <out>/<task>/instances.json into the draft manifest, a report and an evidence sheet, and stops
if a consistency check fails.
"""

from __future__ import annotations

import argparse
import ast
import copy
import dataclasses
import hashlib
import json
import os
import random
import re
import sys
import time
import traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_rq1_witness as ar  # noqa: E402
import ext_common as ec  # noqa: E402
from rq5_criteria_matrix import test_units  # noqa: E402

SEED_TAG = "rq5"
N_RUNS, N_REF_RUNS = 5, 2
G_SEED_OFFSET, G_N = 2, 120
SIZE_LIMIT_TOKENS = 20_000           # 10.17 §1
FEEDBACK_CHARS = 8_000               # 10.17 §3 (upper bound of the failure summary)
INSTRUCTION_CHARS = 2_000            # allowance for the system instruction and the task instruction
SHEET_SEED, SHEET_N = 20261221, 15
SUCCESS = {"valid_behavioural": "ordinary_pass", "valid_exception_oracle": "expected_exception"}


# ---------------------------------------------------------------------------
# Pure rules (tested in tests/test_scripts/test_build_repair_instances.py)
# ---------------------------------------------------------------------------

def key(*parts) -> int:
    return int(hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest(), 16)


def classify_runs(runs: list[dict]) -> str:
    """kill: every run fails without a timeout; pass: every run passes; timeout: every run timed out;
    missing: a run has no outcome (infrastructure); flaky: anything else."""
    if any(r["outcome"] == "missing" for r in runs):
        return "missing"
    if all(r["passed"] for r in runs):
        return "pass"
    if all(r["outcome"] == "timeout" for r in runs):
        return "timeout"
    if all(not r["passed"] and r["outcome"] != "timeout" for r in runs):
        return "kill"
    return "flaky"


def split_units(seed: int, task: str, gid: str, killer_units: list[str], other_units: list[str]) -> tuple[set, set]:
    """10.17 §2: killer units ordered by key, V gets floor(k/2) (k = 1: the killer goes to V); the other units
    alternate from a keyed starting side."""
    order = lambda us: sorted(us, key=lambda u: key(seed, SEED_TAG, task, gid, u))  # noqa: E731
    ks = order(killer_units)
    nv = 1 if len(ks) == 1 else len(ks) // 2
    v, p = set(ks[:nv]), set(ks[nv:])
    side = key(seed, SEED_TAG, task, gid, "start") % 2          # 0: V first
    for i, u in enumerate(order(other_units)):
        (v if (i + side) % 2 == 0 else p).add(u)
    return v, p


def select_group(seed: int, task: str, gids: list[str]) -> Optional[str]:
    return min(gids, key=lambda g: key(seed, SEED_TAG, task, g, "select")) if gids else None


def subset_test_file(test_code: str, keep: set[str]) -> str:
    """The test module with every top-level test function not in `keep` removed (imports and helpers stay)."""
    tree = ast.parse(test_code)
    tree.body = [n for n in tree.body if not (isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                                              and n.name.startswith("test") and n.name not in keep)]
    return ast.unparse(tree) + "\n"


def prompt_tokens_estimate(buggy: str, v_file: str) -> int:
    return round((len(buggy) + len(v_file) + FEEDBACK_CHARS + INSTRUCTION_CHARS) / 3)


def strings_succeed(outcomes: dict, valid: dict, names) -> Optional[bool]:
    """All `names` succeed by outcome strings (no exception type: approximate, used for RQ2 solutions only)."""
    if any(outcomes.get(n) is None for n in names):
        return None
    return all(outcomes[n] == SUCCESS[valid[n]] for n in names)


_CONSTANT_NODES = (ast.Constant, ast.UnaryOp, ast.BinOp, ast.Tuple, ast.Load, ast.unaryop, ast.operator)


class _Inline(ast.NodeTransformer):
    def __init__(self, env: dict):
        self.env = env

    def visit_Name(self, n):
        return ast.parse(self.env[n.id], mode="eval").body if isinstance(n.ctx, ast.Load) and n.id in self.env else n


def body_statements(fn: ast.FunctionDef) -> list[str]:
    """10.17 §19: a test body as statements (`ast.unparse`), with every assignment of an immutable constant
    inlined and dropped (Pynguin binds each literal to a variable before use)."""
    env, out = {}, []
    for s in fn.body:
        s = _Inline(env).visit(copy.deepcopy(s))
        if (isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name)
                and all(isinstance(n, _CONSTANT_NODES) for n in ast.walk(s.value))):
            env[s.targets[0].id] = ast.unparse(s.value)
            continue
        for n in ast.walk(s):                       # a name bound to anything else is no longer a constant
            if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
                env.pop(n.id, None)
        out.append(ast.unparse(s))
    return out


def contained(a: list, b: list) -> bool:
    """a's statements form one contiguous run of b's (a non-empty)."""
    return bool(a) and len(a) <= len(b) and any(b[i:i + len(a)] == a for i in range(len(b) - len(a) + 1))


def merge_contained_units(test_code: str, unit_of: dict, skel_of: dict) -> tuple[dict, dict]:
    """10.17 §18-§19: a test whose statements (constants inlined) form one contiguous run of another test's
    statements joins that test's unit, so the two always land on the same side: passing the longer test runs
    every statement of the shorter one. Returns ({test: unit}, {unit: sorted member skeletons}); a merged unit
    takes the smallest member unit id, so ids stay deterministic."""
    stmts = {n.name: body_statements(n) for n in ast.parse(test_code).body
             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in unit_of}
    parent = {u: u for u in set(unit_of.values())}

    def find(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u
    for x in unit_of:
        for y in unit_of:
            if x != y and x in stmts and y in stmts and contained(stmts[x], stmts[y]):
                a, b = find(unit_of[x]), find(unit_of[y])
                if a != b:
                    parent[max(a, b)] = min(a, b)
    new_of = {t: find(u) for t, u in unit_of.items()}
    skels: dict = {}
    for t, u in unit_of.items():
        skels.setdefault(new_of[t], set()).add(skel_of[u])
    return new_of, {u: sorted(v) for u, v in skels.items()}


def build_instance(seed: int, task: str, gid: str, g: dict, valid: dict, unit_of: dict, skel_of: dict,
                   classes: dict) -> dict:
    """Tier and V/P split of one group from the per-test classes ('kill' = stable killer)."""
    killers = sorted(t for t, c in classes.items() if c == "kill")
    k_units = sorted({unit_of[t] for t in killers})
    o_units = sorted({unit_of[t] for t in valid} - set(k_units))
    tier = "main" if len(k_units) >= 2 else "single" if k_units else None
    rec = {"task": task, "group_id": gid, "source": g["source"], "tier": tier, "killer_tests": killers,
           "killer_units": len(k_units), "flaky_tests": sorted(t for t, c in classes.items() if c != "kill" and c != "pass")}
    if tier is None:
        return rec
    v_units, p_units = split_units(seed, task, gid, k_units, o_units)
    v = sorted(t for t in valid if unit_of[t] in v_units)
    p = sorted(t for t in valid if unit_of[t] in p_units)
    sk = lambda u: set(skel_of[u]) if isinstance(skel_of[u], (list, set, tuple)) else {skel_of[u]}  # noqa: E731
    v_sk = set().union(*(sk(u) for u in k_units if u in v_units))
    p_sk = set().union(*(sk(u) for u in k_units if u in p_units))
    rec.update(v_tests=v, p_tests=p, v_killer_tests=[t for t in killers if t in v], p_killer_tests=[t for t in killers if t in p],
               structurally_distinct=(bool(p_sk - v_sk) if tier == "main" else None),
               visibility_v=sum(t in killers for t in v) / len(v), crash_fault=set(killers) == set(valid))
    return rec


def p_strength(p_tests: list[str], others: dict[str, set]) -> Optional[float]:
    """Share of the task's other groups with a verdict that a stable killer in P kills."""
    if not others:
        return None
    return sum(bool(ks & set(p_tests)) for ks in others.values()) / len(others)


def p_informative(inst: dict, group_classes: dict[str, dict], solutions: list[dict], valid: dict) -> dict:
    """Some stored program passes V and fails P (10.17 §2; sensitivity only). Fault groups use the exact
    Phase 3 classes; RQ2 solution groups use outcome strings (a wrong exception type is invisible there)."""
    v, p = inst["v_tests"], inst["p_tests"]
    n_fault = sum(all(cl.get(t, "pass") == "pass" for t in v) and any(cl.get(t) == "kill" for t in p)
                  for g, cl in group_classes.items() if g != inst["group_id"])
    n_sol = 0
    for s in solutions:
        outs = s.get("p_outcomes")
        if not outs:
            continue
        p_fail = any(outs.get(t) not in (None, "timeout") and outs[t] != SUCCESS[valid[t]] for t in p)
        n_sol += bool(strings_succeed(outs, valid, v) and p_fail)
    return {"flag": bool(n_fault or n_sol), "fault_groups": n_fault, "solutions": n_sol}


def scenario_key(sc: dict, contract: dict, alias: str) -> tuple:
    from meta_real_eval.benchmarks.witness import GEN_ALIAS, _materialise
    steps = _materialise(sc, contract)["steps"]
    if alias == GEN_ALIAS:
        return tuple(s["src"] for s in steps)
    pat = re.compile(rf"(?<![\w.]){re.escape(alias)}\.")
    return tuple(pat.sub(GEN_ALIAS + ".", s["src"]) for s in steps)


# ---------------------------------------------------------------------------
# Execution (freia)
# ---------------------------------------------------------------------------

_W: dict = {}


def _init(cfg, task, codes, timeout_s):
    from meta_real_eval.benchmarks import get_benchmark
    _W.update(bench=get_benchmark(cfg), task=task, codes=codes, timeout_s=timeout_s)


def _run_one(job: tuple[str, str]) -> dict:
    from meta_real_eval.benchmarks.base import DegradedSuite
    prog, test = job
    try:
        # level is only RQ4's label for a degraded suite; a one-test subset is not a degradation
        r = _W["bench"].run_suite(_W["task"], _W["codes"][prog], _W["timeout_s"],
                                  suite=DegradedSuite(level=0.0, subset=frozenset({test})))
    except Exception as exc:                                    # runner failure: never a kill
        return {"outcome": "missing", "passed": False, "error": f"{type(exc).__name__}: {exc}"[:200]}
    o = r.outcomes.get(test)
    if o is None:
        return {"outcome": "missing", "passed": False}
    return {"outcome": o.outcome, "exc_type": o.exc_type, "passed": r.passed_all}


def run_jobs(cfg, task, codes: dict, jobs: list[tuple[str, str]], timeout_s: float, workers: int) -> list[dict]:
    """Each (program, test) alone; a timed-out run is re-run once, serially, and the re-run counts."""
    res = None
    while workers > 1 and len(jobs) > 1 and res is None:
        try:
            with ProcessPoolExecutor(max_workers=workers, initializer=_init,
                                     initargs=(cfg, task, codes, timeout_s)) as ex:
                res = list(ex.map(_run_one, jobs, chunksize=4))
        except BrokenProcessPool:                       # a worker died (memory); retry with fewer, as run_coupling
            workers = max(1, workers // 4)
    if res is None:
        _init(cfg, task, codes, timeout_s)
        res = [_run_one(j) for j in jobs]
    _init(cfg, task, codes, timeout_s)
    for i, r in enumerate(res):
        if r["outcome"] == "timeout":
            res[i] = {**_run_one(jobs[i]), "rerun_after_timeout": True}
    return res


def g_hidden(label, task, contract, gated, seed, wsettings, witness_rec, codes: dict) -> dict:
    """Fresh G pool, dedup, reference check and starting-fault detection (10.17 §6)."""
    from meta_real_eval.benchmarks.detection import prepare_primary, primary_cells
    from meta_real_eval.benchmarks.strategies import generate_scenarios
    from meta_real_eval.benchmarks.witness import GEN_ALIAS
    from meta_real_eval.oracles.coupling import SPEC
    from meta_real_eval.oracles.regression import A2Settings, a2_base_seed
    sp = SPEC["primary_pool"]
    excluded = set(task.meta.get("scenarios", {}).get("excluded", {})) if gated else set()
    ctx = prepare_primary(task, contract, G_N, seed + G_SEED_OFFSET, excluded, gated, sp["timeout_s"], sp["max_calls"])
    if not ctx["support"]["supported"]:
        return {"supported": False, "reasons": ctx["support"]["reasons"]}
    p_alias = ctx["pools"]["p"]["alias"]
    excl = {scenario_key(e["scenario"], contract, p_alias) for e in ctx["pools"]["p"]["entries"]}
    for g in (witness_rec or {}).get("groups", []):
        if g.get("witness") and g["witness"].get("steps"):
            excl.add(scenario_key({"steps": g["witness"]["steps"]}, contract, p_alias))
    a2 = A2Settings()
    for n, s, mc in ((wsettings["pool_size"], seed, wsettings["max_calls"]),          # witness pool (+0)
                     (sp["n_generated"], seed + sp["seed_offset"], sp["max_calls"]),    # coupling pool (+1)
                     (a2.pool_size, a2_base_seed(seed), a2.max_calls)):                 # A2 pool
        excl |= {scenario_key(sc, contract, GEN_ALIAS) for sc in generate_scenarios(contract, n, s, mc)}
    gen = ctx["pools"]["gen"]
    valid = [e for e in gen["entries"] if e["domain"] == "valid"]
    kept = [e for e in valid if scenario_key(e["scenario"], contract, GEN_ALIAS) not in excl]
    gctx = {**ctx, "pools": {"gen": {**gen, "entries": kept}},
            "tests": {f"gen:{e['scenario']['scenario_id']}": "gen" for e in kept}}
    out = {"supported": bool(kept), "reasons": [] if kept else ["no fresh valid scenario after deduplication"],
           "generated": len(gen["entries"]), "valid": len(valid), "removed_by_dedup": len(valid) - len(kept),
           "kept": len(kept)}
    if not kept:
        return out
    ref = primary_cells(gctx, task.reference_code)
    out["reference"] = {"detect": len(ref["detect"]), "masked": len(ref["masked"])}
    if ref["detect"]:
        return {**out, "supported": False, "reasons": ["the reference is detected by its own G pool"]}
    out["detection"] = {}
    for gid, code in codes.items():
        c = primary_cells(gctx, code)
        out["detection"][gid] = {"detect": len(c["detect"]), "masked": len(c["masked"]),
                                 "import_error": c["import_error"]}
    stored = [{**e, "scenario": {k: v for k, v in e["scenario"].items() if k != "meta"}} for e in kept]
    out["pool"] = {"settings": ctx["settings"], "header": gen["header"], "alias": gen["alias"],
                   "entries": stored, "contract_class": contract["class_name"]}
    return out


def run_task(label, task, cfg, groups, split, baseline, det, witness_rec, wsettings, gated, workers,
             prior_ref_fail: Optional[dict] = None) -> dict:
    from run_coupling import mutant_programs
    from run_witness import contract_for, reviewed_only
    from meta_real_eval.benchmarks import get_benchmark
    from meta_real_eval.rq2.evaluator import _warm_up
    t0 = time.monotonic()
    progs = {p["id"]: p for p in det.get("programs", [])}
    ref_row = progs.get("reference", {})
    out = {"task": label, "stratum": "csn" if "_csn_" in label else "post_cut-off", "gated": gated,
           "c1": ref_row.get("p_passed_all")}
    if not out["c1"]:
        return {**out, "excluded": "reference does not pass P in the coupling run (C1)"}
    if prior_ref_fail:                  # 10.17 §19: the reference must pass in every Phase 3 run
        return {**out, "excluded": "the reference failed a gate-valid test run alone in an earlier Phase 3 run",
                "reference_check_prior": prior_ref_fail}
    seed = cfg.extensions.seed
    bench = get_benchmark(cfg)
    valid = {n: v["validity"] for n, v in task.meta["tests"].items() if v["validity"] in SUCCESS}
    timeout_s = cfg.execution.timeout_s
    _warm_up(bench, task, timeout_s, label)
    mp = mutant_programs(label, task, bench, groups, baseline)
    code_of = {m["id"]: c for m, c in mp}
    meta_of = {m["id"]: m for m, _ in mp}

    def has_verdict(gid: str) -> bool:
        """Runnable non-mixed group with a P verdict; a whole-suite timeout has none (never a kill)."""
        row = progs.get(gid) or {}
        outs = row.get("p_outcomes") or {}
        return (groups[label][gid]["source"] != "mixed" and code_of.get(gid) is not None
                and row.get("p_passed_all") is not None and not (outs and all(o == "timeout" for o in outs.values())))

    verdict_groups = {gid for gid in groups.get(label, {}) if has_verdict(gid)}
    cand = sorted(g for g in verdict_groups if progs[g]["p_passed_all"] is False)
    codes = {"reference": task.reference_code, **{g: code_of[g] for g in cand}}
    names = sorted(valid)
    jobs = [("reference", t) for t in names for _ in range(N_REF_RUNS)] + \
           [(g, t) for g in cand for t in names for _ in range(N_RUNS)]
    res = run_jobs(cfg, task, codes, jobs, timeout_s, workers)
    errors = [r for r in res if r["outcome"] == "missing"]
    if errors:                          # an infrastructure failure must stop the task, never exclude it
        raise RuntimeError(f"{len(errors)} of {len(res)} runs have no outcome, e.g. {errors[0].get('error')}")
    runs: dict = {}
    for (prog, t), r in zip(jobs, res):
        runs.setdefault(prog, {}).setdefault(t, []).append(r)
    ref_bad = sorted(t for t, rs in runs.get("reference", {}).items() if not all(r["passed"] for r in rs))
    out["reference_check"] = {"runs": N_REF_RUNS, "failing_tests": ref_bad, "outcomes": runs.get("reference", {})}
    if ref_bad:
        return {**out, "excluded": "the reference fails a gate-valid test run alone"}
    unit_of, skel_of, _ = test_units(task.test_code, names)
    unit_of, skel_of = merge_contained_units(task.test_code, unit_of, skel_of)       # 10.17 §18-§19
    classes = {g: {t: classify_runs(runs[g][t]) for t in names} for g in cand}
    # groups that passed P keep "no killer" (they passed every valid test under the exact scoring)
    all_classes = {g: classes.get(g, {t: "pass" for t in names}) for g in verdict_groups}
    recs = {g: build_instance(seed, label, g, groups[label][g], valid, unit_of, skel_of, classes[g]) for g in cand}
    sel = {}
    for tier in ("main", "single"):
        for src in ("operator", "llm_whole"):
            elig = sorted(g for g, r in recs.items() if r["tier"] == tier and r["source"] == src)
            pick = select_group(seed, label, elig)
            if pick:
                sel[pick] = {"eligible": elig}
    mains = [g for g in sel if recs[g]["tier"] == "main"]
    arm_c = min(mains, key=lambda g: key(seed, SEED_TAG, label, g, "arm_c")) if mains else None
    wgroups = {g["group_id"]: g for g in (witness_rec or {}).get("groups", [])}
    solutions = [p for p in det.get("programs", []) if p.get("kind") == "solution"]
    try:
        tree = ast.parse(bench.mutation_source(task))
        n_methods = sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for c in tree.body
                        if isinstance(c, ast.ClassDef) for n in c.body)
    except SyntaxError:
        n_methods = None
    instances = []
    for g in sorted(sel):
        r = recs[g]
        others = {o: {t for t, c in all_classes[o].items() if c == "kill"} for o in verdict_groups if o != g}
        v_file = subset_test_file(task.test_code, set(r["v_tests"]))
        tok = prompt_tokens_estimate(code_of[g], v_file)
        instances.append({
            **r, "instance_id": f"{label}/{g}", "side": split[g], "models": meta_of[g]["models"],
            "representative": meta_of[g]["representative"],
            "code_sha256": hashlib.sha256(code_of[g].encode()).hexdigest(),
            "primary_d3": bool(wgroups.get(g) and ar.is_primary(wgroups[g])),
            "p_strength": p_strength(r["p_tests"], others), "p_strength_n": len(others),
            "p_informative": p_informative(r, all_classes, solutions, valid),
            "prompt_tokens_est": tok, "excluded_size": tok > SIZE_LIMIT_TOKENS, "arm_c": g == arm_c,
            "eligible_in_tier_source": sel[g]["eligible"], "stratum": out["stratum"],
            "loc": len(bench.mutation_source(task).splitlines()), "n_methods": n_methods})
    g_out = None
    try:
        contract, _ = contract_for(label)
        contract = reviewed_only(contract)
    except SystemExit:
        contract = None
    if contract is not None and contract["support"]["supported"] and instances:
        g_out = g_hidden(label, task, contract, gated, seed, wsettings, witness_rec,
                         {i["group_id"]: code_of[i["group_id"]] for i in instances})
    for i in instances:
        d = (g_out or {}).get("detection", {}).get(i["group_id"])
        i["g_tier"] = ("no-G" if d is None else "G-strong" if d["detect"] > 0 else "G-standard")
        i["g_detection"] = d
    return {**out, "excluded": None, "valid_tests": valid, "units": unit_of, "skeletons": skel_of,
            "candidates": {g: {"classes": classes[g], "runs": runs[g], "tier": recs[g]["tier"],
                               "source": groups[label][g]["source"]} for g in cand},
            "groups_with_verdict": len(verdict_groups), "instances": instances,
            "g_hidden": g_out, "seconds": round(time.monotonic() - t0, 1)}


# ---------------------------------------------------------------------------
# Combine (read-only; local or freia)
# ---------------------------------------------------------------------------

def prior_reference_failures(prior_runs: list, label: str) -> dict:
    """{run dir: reference tests that failed run alone} over earlier Phase 3 runs (10.17 §19)."""
    out = {}
    for d in prior_runs:
        f = Path(d) / label / "instances.json"
        if f.is_file():
            t = json.loads(f.read_text(encoding="utf-8"))
            bad = (t.get("reference_check") or {}).get("failing_tests") or sorted(t.get("reference_check_prior") or {})
            if bad:
                out[str(d)] = bad
    return out


def check_instance(i: dict, valid: dict, unit_of: dict) -> list[str]:
    bad = []
    v, p = set(i["v_tests"]), set(i["p_tests"])
    if v & p or v | p != set(valid):
        bad.append("V and P are not a partition of the valid tests")
    if {unit_of[t] for t in v} & {unit_of[t] for t in p}:
        bad.append("a test unit is split across V and P")
    kv, kp = set(i["v_killer_tests"]), set(i["p_killer_tests"])
    if i["tier"] == "main" and not (kv and kp):
        bad.append("main tier without a killer in both V and P")
    if i["tier"] == "single" and (len({unit_of[t] for t in kv}) != 1 or kp):
        bad.append("single tier: the killer unit must be in V only")
    if i["source"] == "mixed":
        bad.append("mixed group selected")
    return bad


def combine(task_files: list[dict], phase2: Optional[dict] = None) -> dict:
    tasks, instances, problems = {}, [], []
    stab = Counter()
    for t in task_files:
        lab = t["task"]
        tasks[lab] = {"c1": t["c1"], "excluded": t.get("excluded"),
                      "reference_failing_tests": (t.get("reference_check") or {}).get("failing_tests", []),
                      "reference_failed_earlier": t.get("reference_check_prior"),
                      "groups_with_verdict": t.get("groups_with_verdict"),
                      "g_hidden": None if not t.get("g_hidden") else
                      {k: v for k, v in t["g_hidden"].items() if k not in ("pool", "detection")}}
        if t.get("g_hidden", {}) and t["g_hidden"].get("pool"):
            tasks[lab]["g_pool_sha256"] = hashlib.sha256(
                json.dumps(t["g_hidden"]["pool"], sort_keys=True, default=str).encode()).hexdigest()
        for g, c in (t.get("candidates") or {}).items():
            stab.update(c["classes"].values())
            tasks[lab].setdefault("tiers", Counter())[str(c["tier"])] += 1
        for i in t.get("instances", []):
            for b in check_instance(i, t["valid_tests"], t["units"]):
                problems.append(f"{i['instance_id']}: {b}")
            instances.append(i)
    if problems:
        raise SystemExit("CHECK FAILED:\n  " + "\n  ".join(problems[:20]))
    for v in tasks.values():
        if "tiers" in v:
            v["tiers"] = dict(v["tiers"])
    main = [i for i in instances if i["tier"] == "main"]
    single = [i for i in instances if i["tier"] == "single"]
    main_tasks = sorted({i["task"] for i in main})
    summary = {
        "tasks": len(tasks), "c1_fail": sum(not v["c1"] for v in tasks.values()),
        "reference_isolated_fail": sorted(k for k, v in tasks.items() if v["reference_failing_tests"]),
        "reference_failed_earlier_run": sorted(k for k, v in tasks.items() if v["reference_failed_earlier"]),
        "main_tier_tasks": len(main_tasks),
        "single_only_tasks": len({i["task"] for i in single} - set(main_tasks)),
        "test_classes_in_candidates": dict(stab),
        "instances": {"main": len(main), "single": len(single),
                      "main_by_source": dict(Counter(i["source"] for i in main)),
                      "main_by_g_tier": dict(Counter(i["g_tier"] for i in main)),
                      "single_by_g_tier": dict(Counter(i["g_tier"] for i in single)),
                      "arm_c": sum(i["arm_c"] for i in main),
                      "excluded_size": sorted(i["instance_id"] for i in instances if i["excluded_size"])},
        "main_diagnostics": {
            "structurally_distinct": sum(bool(i["structurally_distinct"]) for i in main),
            "p_informative": sum(i["p_informative"]["flag"] for i in main),
            "crash_fault": sum(i["crash_fault"] for i in main),
            "primary_d3": sum(i["primary_d3"] for i in main),
            "held_out_side": sum(i["side"] == "held_out" for i in main),
            "median_p_strength": _median([i["p_strength"] for i in main]),
            "median_visibility_v": _median([i["visibility_v"] for i in main]),
            "median_prompt_tokens_est": _median([i["prompt_tokens_est"] for i in main])},
        "g_pools": {"tasks_with_pool": sum(bool(v["g_hidden"] and v["g_hidden"].get("supported")) for v in tasks.values()),
                    "tasks_tried": sum(v["g_hidden"] is not None for v in tasks.values()),
                    "median_kept": _median([v["g_hidden"]["kept"] for v in tasks.values()
                                            if v["g_hidden"] and v["g_hidden"].get("kept")]),
                    "removed_by_dedup": sum((v["g_hidden"] or {}).get("removed_by_dedup", 0) for v in tasks.values()),
                    "reference_masked": sum(((v["g_hidden"] or {}).get("reference") or {}).get("masked", 0)
                                            for v in tasks.values())},
    }
    if phase2 is not None:
        p2_main = {r["task"] for r in phase2["tasks"] if r["C1"] and r["C4"]}
        summary["vs_phase2"] = {"main_tasks_phase2": len(p2_main), "gained": sorted(set(main_tasks) - p2_main),
                                "lost": sorted(p2_main - set(main_tasks))}
    return {"summary": summary, "tasks": tasks, "instances": sorted(instances, key=lambda i: i["instance_id"])}


def _median(xs):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2


def report_lines(res: dict) -> list[str]:
    s = res["summary"]
    n = s["instances"]
    d = s["main_diagnostics"]
    lines = ["# RQ5 Phase 3: repair instances (decisions 10.17 §2, §15)", "",
             f"*{s['tasks']} tasks; C1 fails: {s['c1_fail']}; reference fails an isolated test: "
             f"{len(s['reference_isolated_fail'])} {s['reference_isolated_fail'][:10]}; failed in an earlier run: "
             f"{len(s.get('reference_failed_earlier_run', []))} {s.get('reference_failed_earlier_run', [])[:10]}.*", "",
             f"- main-tier tasks: **{s['main_tier_tasks']}**; single-killer-only tasks: {s['single_only_tasks']}",
             f"- instances: main **{n['main']}** (by source {n['main_by_source']}; G tiers {n['main_by_g_tier']}); "
             f"single {n['single']} (G tiers {n['single_by_g_tier']}); arm-C instances {n['arm_c']}",
             f"- excluded by size (> {SIZE_LIMIT_TOKENS} est. tokens): {len(n['excluded_size'])} {n['excluded_size'][:10]}",
             f"- per-test classes in the re-run groups (5 runs each): {s['test_classes_in_candidates']}",
             f"- main tier: structurally distinct {d['structurally_distinct']}/{n['main']}, P-informative "
             f"{d['p_informative']}, crash faults {d['crash_fault']}, D3-confirmed {d['primary_d3']}, held-out side "
             f"{d['held_out_side']}; median P strength {d['median_p_strength']}, median V visibility "
             f"{d['median_visibility_v']}, median prompt estimate {d['median_prompt_tokens_est']} tokens",
             f"- G pools: {s['g_pools']}"]
    if "vs_phase2" in s:
        v = s["vs_phase2"]
        lines.append(f"- vs Phase 2: main tasks {v['main_tasks_phase2']} -> {s['main_tier_tasks']}; gained "
                     f"{len(v['gained'])} {v['gained'][:10]}; lost {len(v['lost'])} {v['lost'][:10]}")
    return lines


def evidence_lines(task_files: list[dict], res: dict) -> list[str]:
    main = [i for i in res["instances"] if i["tier"] == "main"]
    pick = sorted(random.Random(SHEET_SEED).sample(main, min(SHEET_N, len(main))), key=lambda i: i["instance_id"])
    by_task = {t["task"]: t for t in task_files}
    lines = [f"# RQ5 Phase 3 evidence sheet (seed {SHEET_SEED}, {len(pick)} main-tier instances)", "",
             "Check per instance: the five runs of each test, the class (kill only if all five fail, no timeout), "
             "units, the split (V gets floor(k/2) killer units), the tier and the covariates.", ""]
    for i in pick:
        t = by_task[i["task"]]
        c = t["candidates"][i["group_id"]]
        lines += [f"## {i['instance_id']} ({i['source']}, {i['side']}, {i['g_tier']})", "",
                  f"V: {i['v_tests']} | P: {i['p_tests']} | killers V {i['v_killer_tests']} P {i['p_killer_tests']} | "
                  f"distinct {i['structurally_distinct']} | P strength {i['p_strength']} | P-informative "
                  f"{i['p_informative']} | visibility {i['visibility_v']:.2f} | tokens {i['prompt_tokens_est']}", "",
                  "| test | validity | unit | side | runs | class |", "|---|---|---|---|---|---|"]
        for test in sorted(t["valid_tests"]):
            side = "V" if test in i["v_tests"] else "P"
            runs = " ".join(r["outcome"] + ("*" if r.get("rerun_after_timeout") else "") for r in c["runs"][test])
            lines.append(f"| {test} | {t['valid_tests'][test].split('_', 1)[1]} | {t['units'][test]} | {side} | "
                         f"{runs} | {c['classes'][test]} |")
        lines.append("")
    return lines


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _witness_settings(witness_dir: Path) -> dict:
    f = witness_dir / "run_manifest.json"
    if not f.exists():
        shards = sorted((witness_dir / "_manifests").glob("shard_*/run_manifest.json"))
        if not shards:
            raise SystemExit(f"ERROR: no run_manifest.json under {witness_dir}")
        f = shards[0]
    s = json.loads(f.read_text(encoding="utf-8"))["settings"]
    return {"pool_size": s["pool_size"], "max_calls": s["max_calls"]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    ap.add_argument("--tasks", default="eval", help="eval | dev | comma-separated labels")
    ap.add_argument("--coupling", type=Path, default=Path("results_tier2_ext/coupling/full_v2"))
    ap.add_argument("--witness", type=Path, default=Path("results_tier2_ext/witness/full"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--combine", action="store_true", help="merge the per-task files (read-only)")
    ap.add_argument("--phase2", type=Path, help="criteria_matrix.json, for the comparison in the report")
    ap.add_argument("--prior-runs", type=Path, nargs="*", default=[],
                    help="earlier Phase 3 output dirs; a task whose reference failed an isolated test in any of "
                         "them is excluded (10.17 §19)")
    args = ap.parse_args(argv)

    if args.combine:
        files = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(args.out.glob("*/instances.json"))]
        errors = sorted(p.parent.name for p in args.out.glob("*/error.txt"))
        if errors:
            raise SystemExit(f"CHECK FAILED: {len(errors)} task(s) have error.txt (rerun them first): {errors[:10]}")
        phase2 = json.loads(args.phase2.read_text(encoding="utf-8")) if args.phase2 else None
        res = combine(files, phase2)
        doc = {"format": 1, "status": "draft (frozen only at 10.18)", "spec": {
                   "seed_tag": SEED_TAG, "runs": N_RUNS, "reference_runs": N_REF_RUNS, "g_seed_offset": G_SEED_OFFSET,
                   "g_n": G_N, "size_limit_tokens": SIZE_LIMIT_TOKENS, "feedback_chars": FEEDBACK_CHARS,
                   "instruction_chars": INSTRUCTION_CHARS},
               **res}
        (args.out / "repair_instances_v1.draft.json").write_text(json.dumps(doc, indent=1, default=str), encoding="utf-8")
        lines = report_lines(res)
        (args.out / "instances_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (args.out / "evidence_sheet.md").write_text("\n".join(evidence_lines(files, res)) + "\n", encoding="utf-8")
        print("\n".join(lines))
        return 0

    from coupling_operator_reach import freeze_hypothesis_constants
    from meta_real_eval.core import canary
    from meta_real_eval.core.provenance import write_run_manifest
    from meta_real_eval.oracles.fault_groups import load_split
    freeze_hypothesis_constants()                       # G pools must not depend on the loaded modules (9.10)
    cfg = ec.load_ext_config(args.config)
    pins = ec.pins_ok(cfg)
    policy = dataclasses.replace(cfg.extensions.exec_policy.to_policy(), isolate_home=True)
    policy.activate()
    report = canary.require_canary(policy=policy, timeout_s=cfg.execution.timeout_s, warmup=True)
    tasks, gated = ec.load_tasks(cfg, ungated=False)
    ec.check_development_mapping(cfg, tasks, gated)
    groups, split = load_split(ec.PROTOCOL_DIR / "fault_split_v1.json")
    cohorts = json.loads((ec.PROTOCOL_DIR / "cohorts_v1.json").read_text(encoding="utf-8"))
    labels = (sorted(cohorts["evaluation_candidates"]) if args.tasks == "eval" else
              list(cfg.extensions.development_tasks) if args.tasks == "dev" else args.tasks.split(","))
    labels = labels[args.shard::args.shards]
    baseline = Path(cfg.extensions.baseline_scores)
    wsettings = _witness_settings(args.witness)
    for d in args.prior_runs:
        if not d.is_dir():
            raise SystemExit(f"ERROR: --prior-runs {d} is not a directory")
    args.out.mkdir(parents=True, exist_ok=True)
    failed = []
    for lab in labels:
        f = args.out / lab / "instances.json"
        if f.exists() and not args.force:
            continue
        f.parent.mkdir(parents=True, exist_ok=True)
        det_f = args.coupling / lab / "detection.json"
        if not det_f.is_file():
            raise SystemExit(f"ERROR: no coupling record {det_f}")
        wit_f = args.witness / lab / "witness.json"
        try:
            res = run_task(lab, tasks[lab], cfg, groups, split.get(lab, {}), baseline,
                           json.loads(det_f.read_text(encoding="utf-8")),
                           json.loads(wit_f.read_text(encoding="utf-8")) if wit_f.is_file() else None,
                           wsettings, gated, args.workers, prior_reference_failures(args.prior_runs, lab))
        except Exception:
            (f.parent / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
            print(f"[{lab}] FAILED: see {f.parent / 'error.txt'}", flush=True)
            failed.append(lab)
            continue
        (f.parent / "error.txt").unlink(missing_ok=True)
        f.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
        print(f"[{lab}] excluded={res.get('excluded')} candidates={len(res.get('candidates', {}))} "
              f"instances={len(res.get('instances', []))} ({res.get('seconds', 0):.0f}s)", flush=True)
    write_run_manifest(
        args.out if args.shards == 1 else args.out / "_manifests" / f"shard_{args.shard}",
        stage="rq5_phase3_instances", config_path=args.config,
        inputs={"fault_split": ec.PROTOCOL_DIR / "fault_split_v1.json",
                "cohorts": ec.PROTOCOL_DIR / "cohorts_v1.json",
                "coupling": [args.coupling / lab / "detection.json" for lab in labels]},
        seeds={"extension_seed": cfg.extensions.seed, "g_seed_offset": G_SEED_OFFSET},
        settings={"tasks": labels, "runs": N_RUNS, "reference_runs": N_REF_RUNS, "g_n": G_N,
                  "witness_settings": wsettings, "workers": args.workers, "hypothesis_constants": "frozen",
                  "prior_runs": [str(d) for d in args.prior_runs]},
        checks={"pins": pins, "canary": report, "failed_tasks": failed}, argv=sys.argv if argv is None else argv)
    if failed:
        print(f"{len(failed)} task(s) failed (rerun the same command; finished tasks are skipped): {failed}")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
