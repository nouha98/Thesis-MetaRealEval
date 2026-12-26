"""Feature 1 (protocol 10.19 §6): one controlled evaluation of every fault source, in one environment.

    # development dry run (G3b): P verdicts and the historical filter on the 24 dev tasks,
    # witnesses on the supported ones
    python scripts/evaluate_fault_populations.py run --config config/tier2_extensions.yaml \
        --draft results_tier2_ext/sites/draft_dev.json --site-records results_tier2_ext/sites/pilot/site_records.jsonl \
        --out results_tier2_ext/sites/eval_dev [--g2 <G2.json>] [--workers 8] [--shard 0 --shards 8]
    # G3b: two runs must agree
    python scripts/evaluate_fault_populations.py compare <out_a> <out_b>

Per task: the stored operator and whole-source records (``ext_common.collect_fault_records``,
read-only) and the site records are grouped together (``fault_groups.build_groups``). For every
group, on one representative program:

* a P verdict, whatever the equivalence verdict (10.16): killed = P does not pass (RQ1's
  rule, under which a single timed-out test is a kill); a run in which every test timed out is
  re-run once and, if it stays so, recorded as missing with its reason, never as a kill; an
  empty run is missing ("no_p_tests"). For the description of kills (never a filter): "fails
  every test" (the universal-test-failure proxy; it is not a crash measure) and, because P is
  run afresh here, the failure type of each failing test (assertion, other exception, timeout,
  error) with the exception types;
* the historical equivalence filter (``check_equivalence_generic``), reported only;
* on tasks with a reviewed, supported contract: the witness search with the G2 settings, on a
  pool generated without Hypothesis's local constants (9.10), whose sha256 is stored;
* static flags (the same function for every source) and, for whole-source and operator
  groups, the kind of site their edit lies in (kind-matched sensitivity, 10.19 §7).

Executes model-written code: the extension execution policy and the canary are required.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import sys
import time
import traceback
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_common as sc  # noqa: E402
from site_common import ec  # noqa: E402

from meta_real_eval.oracles.fault_groups import build_groups  # noqa: E402
from meta_real_eval.rq1 import location_mutator as lm  # noqa: E402
from meta_real_eval.rq1.mutation_sites import Site, edit_kind, edit_spans, edited_nodes  # noqa: E402

PASS_KINDS = ("ordinary_pass", "expected_exception")
ASSERTION_EXC = ("builtins.AssertionError", "_pytest.outcomes.Failed")   # sandbox: module.qualname
COMPARE_KEYS = ("p", "equivalence", "witness_key", "flags", "edit_kind")


# ---------------------------------------------------------------------------
# per group (worker side)
# ---------------------------------------------------------------------------

def failure_type(o) -> str:
    """How one failing test failed, from the fresh run (``outcomes.TestOutcome``): ``assertion``
    (an AssertionError, or a pytest failure such as "DID NOT RAISE"), ``unexpected_pass`` (the
    exception the reference raises did not happen), ``exception`` (another exception escaped),
    ``timeout``, ``error`` (collection or setup), or ``unknown``."""
    if o.outcome == "ordinary_fail":
        if o.exc_type in ASSERTION_EXC:
            return "assertion"
        return "exception" if o.exc_type else "unknown"
    return o.outcome if o.outcome in ("unexpected_pass", "timeout", "error") else "unknown"


def _whole_suite_timeout(res) -> bool:
    """Every P test timed out (10.16: machine load, not a verdict). A single timeout is a kill."""
    return bool(res.outcomes) and all(o.outcome == "timeout" for o in res.outcomes.values())


def p_verdict(bench, task, code: str, timeout_s: float) -> dict:
    """The RQ1 kill rule of 10.16: killed = P does not pass. A run in which every test timed out is
    re-run once alone and, if it stays so, has no verdict; an empty run has none either. Recorded
    for the description of kills (never a filter): ``fails_every_test`` (the universal-test-failure
    proxy) and the failure type of each failing test."""
    res = bench.run_suite(task, code, timeout_s)
    reran = False
    if _whole_suite_timeout(res):
        res, reran = bench.run_suite(task, code, timeout_s), True
        if _whole_suite_timeout(res):
            return {"killed": None, "missing_reason": "whole_suite_timeout", "reran": True}
    outs = list(res.outcomes.values())
    if not outs:
        return {"killed": None, "missing_reason": "no_p_tests", "reran": reran}
    failing = [o for o in outs if o.outcome not in PASS_KINDS]
    types = Counter(failure_type(o) for o in failing)
    return {"killed": not res.passed_all, "missing_reason": None, "reran": reran, "n_tests": len(outs),
            "n_failing": len(failing), "fails_every_test": len(failing) == len(outs),
            "timeout_involved": types["timeout"] > 0, "failure_types": dict(sorted(types.items())),
            "exception_types": sorted({o.exc_type for o in failing if failure_type(o) == "exception"})}


def _worker_init():
    from coupling_operator_reach import freeze_hypothesis_constants
    freeze_hypothesis_constants()


_WORKER: dict = {}


def _cfg_bench(cfg_path):
    """Config and benchmark, built once per worker process."""
    if _WORKER.get("path") != cfg_path:
        from meta_real_eval.benchmarks import get_benchmark
        cfg = ec.load_ext_config(cfg_path)
        _WORKER.update(path=cfg_path, cfg=cfg, bench=get_benchmark(cfg))
    return _WORKER["cfg"], _WORKER["bench"]


def _group_job(args):
    cfg_path, task, gid, code, do_equiv, equiv_ctx, witness_ctx = args
    from meta_real_eval.benchmarks.witness import search_group
    from meta_real_eval.stage0.corpus_builder import Mutant
    from meta_real_eval.stage0.equivalence import check_equivalence_generic
    cfg, bench = _cfg_bench(cfg_path)
    out = {"group_id": gid}
    try:
        out["p"] = p_verdict(bench, task, code, cfg.execution.timeout_s)
    except Exception as exc:                                    # a runner error is not a verdict
        out["p"] = {"killed": None, "missing_reason": f"runner_error: {type(exc).__name__}: {exc}"[:300]}
    if do_equiv:
        try:
            pool, canon = equiv_ctx
            r = check_equivalence_generic(cfg, task, Mutant(mutant_id=gid, operator="group", description="", code=code),
                                          cfg.stage0.n_fuzz_inputs, cfg.execution.timeout_s, cfg.project.seed, pool, canon)
            out["equivalence"] = r.reason
        except Exception as exc:
            out["equivalence"] = f"error: {type(exc).__name__}"
    if witness_ctx is not None:
        w = search_group(witness_ctx, gid, code)
        out["witness"] = w
        out["witness_key"] = {k: w.get(k) for k in ("outcome", "level", "domain")} | \
                             {"replay_confirmed": (w.get("replay") or {}).get("confirmed", False)}
    return out


# ---------------------------------------------------------------------------
# per task (main side)
# ---------------------------------------------------------------------------

def group_meta(gid: str, g: dict, records: dict, reference: str, sites: list[Site]) -> dict:
    members = g["members"]
    rep = next((m for m in members if records[m["record_id"]].get("runnable")), members[0])
    code = records[rep["record_id"]]["code"]
    site_members = [m for m in members if m["source"] == "llm_site"]
    meta = {"group_id": gid, "source": g["source"], "sources": g["sources"], "representative": rep["record_id"],
            "n_members": len(members), "runnable": bool(records[rep["record_id"]].get("runnable")),
            "arms": sorted({m["arm"] for m in site_members}), "models": sorted({m.get("model") for m in members if m.get("model")}),
            "site_ids": sorted({m["site_id"] for m in site_members}), "site_kinds": sorted({m["kind"] for m in site_members}),
            "draws": sorted({d for m in site_members for d in m.get("draws", [])}),
            "whole_attempts": sorted({m.get("attempt") for m in members if m["source"] == "llm_whole" and m.get("attempt")}),
            "site_attempts": sorted({m["attempt"] for m in site_members}),
            "members": [{k: m.get(k) for k in ("record_id", "source", "arm", "model", "site_id", "attempt", "operator")}
                        for m in members]}
    if site_members:
        meta["flags"] = records[site_members[0]["record_id"]].get("flags") or {}
    else:
        en = edited_nodes(reference, code)
        meta["flags"] = lm.flags_for_tree(*en) if en else None
    # every group with an operator or whole-source member gets the kind and spans of its edit, also when a site
    # mutant is the same program (the kind-matched W sensitivity and the enriched comparison read them)
    if len(site_members) < len(members):
        meta["edit_kind"] = edit_kind(reference, code, sites)
        spans = edit_spans(reference, code)
        meta["edit_spans"] = [list(s) for s in spans] if spans is not None else None
    return meta, code


def run_task(args, cfg, label, task, bench, site_recs, draft_rec, settings, gated) -> dict:
    from meta_real_eval.benchmarks.witness import prepare_task
    from meta_real_eval.stage0.equivalence import compute_canonical_observations
    from run_witness import contract_for, reviewed_only
    baseline = Path(cfg.extensions.baseline_scores)
    reference = bench.mutation_source(task)
    if sc.sha256(reference) != draft_rec["source_sha256"]:
        raise SystemExit(f"ERROR: {label}: reference differs from the draft")
    # The reference first: a runner error here is an environment problem (for example no gate manifest), so the
    # task stops with error.txt instead of filling every group with "missing" (RQ5 Phase 3 lesson, 10.17 §15).
    # A reference that does not pass P is recorded; the analysis leaves such a task out.
    ref_p = p_verdict(bench, task, reference, cfg.execution.timeout_s)
    stored = ec.collect_fault_records(bench, task, baseline)
    records = {r["record_id"]: r for r in stored + site_recs}
    groups = build_groups(list(records.values())).get(label, {})
    sites = [Site.from_json(d) for d in draft_rec["sites"]]
    metas = [group_meta(gid, g, records, reference, sites) for gid, g in sorted(groups.items())]

    t0 = time.monotonic()
    witness_ctx, support, pool_sha = None, None, None
    if not args.no_witness:
        contract, _ = contract_for(label)
        contract = reviewed_only(contract)
        excluded = set(task.meta.get("scenarios", {}).get("excluded", {})) if gated else set()
        _worker_init()
        ctx = prepare_task(task, contract, settings, excluded, gated)
        support = ctx["support"]
        if support.get("supported"):
            witness_ctx = ctx
            pool_sha = hashlib.sha256(json.dumps(ctx["pools"], sort_keys=True, default=str).encode()).hexdigest()
    equiv_ctx = None
    if not args.no_equivalence:
        equiv_ctx = compute_canonical_observations(bench, task, n_fuzz_inputs=cfg.stage0.n_fuzz_inputs,
                                                   timeout_s=cfg.execution.timeout_s, seed=cfg.project.seed)
    prep_s = time.monotonic() - t0

    jobs = [(args.config, task, m["group_id"], code, not args.no_equivalence, equiv_ctx, witness_ctx)
            for m, code in metas]
    if args.workers > 1 and len(jobs) > 1:
        with ProcessPoolExecutor(max_workers=args.workers, initializer=_worker_init) as ex:
            results = list(ex.map(_group_job, jobs))
    else:
        results = [_group_job(j) for j in jobs]
    by_gid = {r["group_id"]: r for r in results}
    return {"task": label, "gated": gated, "reference_p": ref_p, "support": support, "witness_pool_sha256": pool_sha,
            "prepare_seconds": round(prep_s, 1),
            "groups": [{**m, **{k: v for k, v in by_gid[m["group_id"]].items() if k != "group_id"}} for m, _ in metas]}


def run(args) -> int:
    from meta_real_eval.benchmarks import get_benchmark
    from meta_real_eval.benchmarks.witness import WitnessSettings
    from meta_real_eval.core import canary
    from meta_real_eval.core.provenance import write_run_manifest
    cfg = ec.load_ext_config(args.config)
    policy = dataclasses.replace(cfg.extensions.exec_policy.to_policy(), isolate_home=True)
    policy.activate()
    report = canary.require_canary(policy=policy, timeout_s=cfg.execution.timeout_s, warmup=True)
    tasks, gated = ec.load_tasks(cfg, args.ungated)
    bench = get_benchmark(cfg)
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    settings = WitnessSettings()
    if args.g2:
        settings = WitnessSettings(**json.loads(args.g2.read_text(encoding="utf-8"))["witness_settings"])
    elif not args.no_witness and set(draft["tasks"]) - set(cfg.extensions.development_tasks):
        raise SystemExit("ERROR: evaluation tasks need --g2 (the witness settings of the passed G2 pilot)")
    site_by_task = defaultdict(list)
    if args.site_records:
        for line in args.site_records.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            site_by_task[r["task"]].append(r)
    labels = sc.select(draft["tasks"], args.tasks)[args.shard::args.shards]
    args.out.mkdir(parents=True, exist_ok=True)
    write_run_manifest(args.out / "manifests" / f"shard_{args.shard}", stage="f1-joint-evaluation",
                       config_path=args.config, settings={"witness": dataclasses.asdict(settings),
                                                          "no_witness": args.no_witness, "no_equivalence": args.no_equivalence,
                                                          "draft_sha256": sc.sha256(args.draft.read_text(encoding="utf-8"))},
                       argv=sys.argv, checks={"canary": report})
    done = failed = 0
    for label in labels:
        path = args.out / label / "evaluation.json"
        if path.is_file():
            continue
        try:
            res = run_task(args, cfg, label, tasks[label], bench, site_by_task.get(label, []), draft["tasks"][label],
                           settings, gated)
            sc.write_json_atomic(path, res)
            done += 1
        except SystemExit:
            raise
        except Exception:
            (args.out / label).mkdir(parents=True, exist_ok=True)
            (args.out / label / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
            failed += 1
    print(json.dumps({"tasks": len(labels), "done": done, "failed": failed}))
    return 1 if failed else 0


def compare(args) -> int:
    """G3b: two runs must give the same verdicts, filter reasons, witness outcomes, flags and edit kinds."""
    diffs = []
    for fa in sorted(args.a.glob("*/evaluation.json")):
        fb = args.b / fa.parent.name / "evaluation.json"
        if not fb.is_file():
            diffs.append(f"{fa.parent.name}: missing in b")
            continue
        ga = {g["group_id"]: g for g in json.loads(fa.read_text(encoding="utf-8"))["groups"]}
        gb = {g["group_id"]: g for g in json.loads(fb.read_text(encoding="utf-8"))["groups"]}
        if set(ga) != set(gb):
            diffs.append(f"{fa.parent.name}: group sets differ")
            continue
        for gid in ga:
            for k in COMPARE_KEYS:
                if ga[gid].get(k) != gb[gid].get(k):
                    diffs.append(f"{fa.parent.name}/{gid}: {k} differs")
    print(f"{len(diffs)} difference(s)")
    for d in diffs[:30]:
        print(" ", d)
    return 1 if diffs else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    r.add_argument("--draft", type=Path, required=True)
    r.add_argument("--site-records", type=Path)
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--g2", type=Path)
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--tasks", default="all", help="all | comma-separated task labels of the draft")
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--shards", type=int, default=1)
    r.add_argument("--no-witness", action="store_true")
    r.add_argument("--no-equivalence", action="store_true")
    r.add_argument("--ungated", action="store_true")
    c = sub.add_parser("compare")
    c.add_argument("a", type=Path)
    c.add_argument("b", type=Path)
    args = ap.parse_args(argv)
    return run(args) if args.cmd == "run" else compare(args)


if __name__ == "__main__":
    sys.exit(main())
