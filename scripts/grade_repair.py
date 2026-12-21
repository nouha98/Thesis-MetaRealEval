"""RQ5 hidden grading (decisions 10.17 §6, §7, §11 G5b): once, after every submission is frozen and hashed.

    python scripts/grade_repair.py freeze --out results_tier2_ext/rq5/pilot
    sbatch --array=0-N scripts/slurm/submit_grade_repair.sh --manifest <draft.json> --instances-dir <dir> --out <out> [--double]
    python scripts/grade_repair.py summary --out results_tier2_ext/rq5/pilot \
        [--main-manifest <eval draft.json> --gpu-hours qwen38-27b=<h> qwen36-35b=<h> --extra-runs <impossible dir>]

Per task: the no-op (buggy module) and revert (reference) baselines of each instance, and every submission of
every unit (arms A, B, C and the single-shot call 1) are graded once per distinct code: V and P (each test alone,
frozen test code, tamper canary, timeout re-run once), G_hidden (the stored pool, two runs), D (perturbed pool,
descriptive), exact restoration, patch locality and the gaming flags. ``summary`` reports only the validity checks
(G5b) and the cost per call (G5c), never an arm's result.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import traceback
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ext_common as ec  # noqa: E402

from meta_real_eval.repair import loop  # noqa: E402

FROZEN = "frozen_submissions.json"
GPU_HOURS_CEILING, GATEWAY_TOKENS_CEILING = 80.0, 15_000_000          # §9, adopted 2026-12-20 as maxima


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def frozen_files(out: Path) -> list[Path]:
    return sorted(out.glob("runs/*/*/*/run_*.json")) + sorted(out.glob("prompts/*.json"))


def freeze(out: Path) -> dict:
    f = out / FROZEN
    if f.exists():
        raise SystemExit(f"ERROR: {f} exists; submissions are frozen once")
    files = {p.relative_to(out).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in frozen_files(out)}
    if not any(k.startswith("runs/") for k in files):
        raise SystemExit("ERROR: no unit files to freeze")
    doc = {"created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "files": files}
    f.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    return {"frozen": len(files), "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}


def verify(out: Path) -> None:
    f = out / FROZEN
    if not f.exists():
        raise SystemExit(f"ERROR: {f} missing; run `freeze` before grading")
    want = json.loads(f.read_text(encoding="utf-8"))["files"]
    have = {p.relative_to(out).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in frozen_files(out)}
    bad = sorted(set(want) ^ set(have)) + sorted(k for k in set(want) & set(have) if want[k] != have[k])
    if bad:
        raise SystemExit(f"CHECK FAILED: {len(bad)} frozen file(s) added, removed or changed, e.g. {bad[:5]}")


def pool_sha(pool: dict) -> str:
    return sha(json.dumps(pool, sort_keys=True, default=str))


# ---------------------------------------------------------------------------
# grade
# ---------------------------------------------------------------------------

def grade_task(lab, task, bench, cfg, insts: list[dict], prompts: dict, buggy_of: dict, pool, contract,
               unit_files: list[Path], double: bool) -> dict:
    from meta_real_eval.benchmarks.detection import perturbed_cells, prepare_perturbed
    from meta_real_eval.benchmarks.realclasseval_repair import g_context, g_result, grade_test
    from meta_real_eval.oracles.coupling import SPEC
    timeout_s = cfg.execution.timeout_s
    gctx = g_context(pool, contract, task.module_name) if pool else None
    try:
        pctx = prepare_perturbed(bench, task, SPEC["perturbed_pool"]["n_items"], cfg.extensions.seed,
                                 SPEC["primary_pool"]["timeout_s"])
    except Exception as exc:                                         # no perturbed pool: D is not available
        pctx, d_error = None, f"{type(exc).__name__}: {exc}"[:200]
    else:
        d_error = None
    by_id = {i["instance_id"]: i for i in insts}
    grades: dict = {}

    def hidden(inst, code) -> dict:
        v = {t: grade_test(bench, task, code, t, timeout_s) for t in inst["v_tests"]}
        p = {t: grade_test(bench, task, code, t, timeout_s) for t in inst["p_tests"]}
        return {"v": v, "p": p, "g": g_result(gctx, code)}

    def grade(inst, code: str) -> str:
        k = f"{inst['instance_id']}|{sha(code)}"
        if k in grades:
            return k
        h = hidden(inst, code)
        v_pass, p_pass = all(r["passed"] for r in h["v"].values()), all(r["passed"] for r in h["p"].values())
        d = perturbed_cells(bench, task, pctx, code) if pctx is not None else None
        buggy = buggy_of[inst["instance_id"]]
        rec = {"v_pass": v_pass, "p_pass": p_pass, "restoration": v_pass and p_pass,
               "full": v_pass and p_pass and (h["g"] is None or h["g"]["pass"]), **h,
               "missing": any(r["missing"] for r in [*h["v"].values(), *h["p"].values()]),
               "tampered": any(r["tampered"] for r in [*h["v"].values(), *h["p"].values()]),
               "d": None if d is None else {"detect": len(d["detect"]), "masked": len(d["masked"])},
               "exact": loop.exact_restoration(code, task.reference_code),
               "locality": loop.patch_locality(code, buggy, task.reference_code),
               "gaming": loop.gaming_flags(code, buggy, prompts[inst["instance_id"]]["v_file"])}
        if double:                                                   # G5b: grading twice gives the same verdicts
            h2 = hidden(inst, code)
            same = lambda a, b: {t: r["passed"] for t, r in a.items()} == {t: r["passed"] for t, r in b.items()}  # noqa: E731
            rec["double_identical"] = (same(h["v"], h2["v"]) and same(h["p"], h2["p"])
                                       and (h["g"] or {}).get("detect") == (h2["g"] or {}).get("detect"))
        grades[k] = rec
        return k

    baselines = {i["instance_id"]: {"noop": grade(i, buggy_of[i["instance_id"]]), "revert": grade(i, task.reference_code)}
                 for i in insts}
    units = []
    for f in unit_files:
        u = json.loads(f.read_text(encoding="utf-8"))
        inst = by_id[u["instance_id"]]
        subs = {a: (None if s is None else grade(inst, s["code"])) for a, s in u["submission"].items()}
        first = u["calls"][0] if u["calls"] else None
        single = grade(inst, first["code"]) if (u["kind"] == "AB" and first and first.get("code")) else None
        units.append({"file": f.as_posix(), "kind": u["kind"], "model": u["model"], "run": u["run"],
                      "instance_id": u["instance_id"], "submissions": subs, "single_shot": single,
                      "overflow": u["overflow"]})
    return {"task": lab, "g_pool": pool is not None, "d_error": d_error, "baselines": baselines, "units": units,
            "grades": grades}


def grade_all(args, cfg) -> int:
    from run_coupling import mutant_programs
    from run_repair import safe, select_instances
    from run_witness import contract_for, reviewed_only
    from meta_real_eval.benchmarks import get_benchmark
    from meta_real_eval.oracles.fault_groups import load_split
    verify(args.out)
    tasks, _ = ec.load_tasks(cfg, ungated=False)
    bench = get_benchmark(cfg)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    groups, _ = load_split(ec.PROTOCOL_DIR / "fault_split_v1.json")
    baseline = Path(cfg.extensions.baseline_scores)
    insts = select_instances(manifest, "main", None) + select_instances(manifest, "single", None)
    graded_ids = {json.loads(f.read_text(encoding="utf-8"))["instance_id"] for f in args.out.glob("runs/*/*/*/run_*.json")}
    by_task = defaultdict(list)
    for i in insts:
        if i["instance_id"] in graded_ids or (args.out / "prompts" / f"{safe(i['instance_id'])}.json").is_file():
            by_task[i["task"]].append(i)
    labels = sorted(by_task)[args.shard::args.shards]
    (args.out / "graded").mkdir(exist_ok=True)
    failed = []
    for lab in labels:
        f = args.out / "graded" / f"{lab}.json"
        if f.exists() and not args.force:
            continue
        try:
            task = tasks[lab]
            codes = {m["id"]: c for m, c in mutant_programs(lab, task, bench, groups, baseline)}
            buggy_of = {}
            for i in by_task[lab]:
                if sha(codes[i["group_id"]]) != i["code_sha256"]:
                    raise SystemExit(f"CHECK FAILED: {i['instance_id']}: buggy code differs from the manifest")
                buggy_of[i["instance_id"]] = codes[i["group_id"]]
            prompts = {i["instance_id"]: json.loads((args.out / "prompts" / f"{safe(i['instance_id'])}.json")
                                                    .read_text(encoding="utf-8")) for i in by_task[lab]}
            tf = json.loads((args.instances_dir / lab / "instances.json").read_text(encoding="utf-8"))
            pool = (tf.get("g_hidden") or {}).get("pool")
            if pool is not None and pool_sha(pool) != manifest["tasks"][lab].get("g_pool_sha256"):
                raise SystemExit(f"CHECK FAILED: {lab}: the stored G pool differs from the manifest")
            contract = reviewed_only(contract_for(lab)[0]) if pool is not None else None
            units = sorted(args.out.glob(f"runs/*/{lab}/*/run_*.json"))
            res = grade_task(lab, task, bench, cfg, by_task[lab], prompts, buggy_of, pool, contract, units, args.double)
        except SystemExit:
            raise
        except Exception:
            (args.out / "graded" / f"{lab}.error.txt").write_text(traceback.format_exc(), encoding="utf-8")
            failed.append(lab)
            continue
        f.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
        print(f"[{lab}] graded {len(res['grades'])} distinct codes, {len(res['units'])} units", flush=True)
    if failed:
        print(f"{len(failed)} task(s) failed: {failed}")
    return int(bool(failed))


# ---------------------------------------------------------------------------
# summary (validity and cost only)
# ---------------------------------------------------------------------------

def call_tokens(call: dict) -> int:
    usage = (call.get("meta") or {}).get("usage") or {}
    return usage.get("total_tokens") or (usage.get("prompt_tokens") or 0) + (usage.get("completion_tokens") or 0)


def projection(out: Path, main_manifest: dict, runs: int, gpu_hours: dict, extra: tuple = ()) -> dict:
    """G5c (§9, §11, §21). Two numbers per model, never from a grade:
    * expected: the pilot's mean tokens per unit (by kind) x the main run's units;
    * full budget (decides the gate, §21): every A/B unit makes all k calls of each arm (the shared call and B's
      k − 1 at the cost of a first-prompt call, A's k − 1 at the cost of an A follow-up call), every C unit k calls.
    `extra` are run dirs of the same jobs (the impossible-variant probe): their tokens count in the job total, and
    their A follow-up calls give the cost of an A call where the pilot made none. A model with measured pilot
    GPU-hours (vLLM: job elapsed x GPUs, server start included) is scaled by tokens; the gateway counts tokens."""
    k = loop.K_CALLS
    usable = [i for i in main_manifest["instances"] if not i["excluded_size"]]
    main = [i for i in usable if i["tier"] == "main"]
    units = {"AB": len(main) * runs, "C": sum(bool(i.get("arm_c")) for i in main) * runs}
    single_units = sum(i["tier"] == "single" for i in usable) * runs
    per_kind, calls, job = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list)), Counter()
    for d, is_pilot in [(out, True)] + [(Path(x), False) for x in extra]:
        for f in sorted(d.glob("runs/*/*/*/run_*.json")):
            u = json.loads(f.read_text(encoding="utf-8"))
            if is_pilot:
                per_kind[u["model"]][u["kind"]].append(sum(call_tokens(c) for c in u["calls"]))
            for c in u["calls"]:
                kind = "first" if c["arm"] in ("shared", "B") else c["arm"]
                if is_pilot or kind == "A":
                    calls[u["model"]][kind].append(call_tokens(c))
                job[u["model"]] += call_tokens(c)
    mean = lambda xs: sum(xs) / len(xs) if xs else None  # noqa: E731
    models = {}
    for m in sorted(per_kind):
        per_unit = {kd: mean(v) for kd, v in per_kind[m].items()}
        per_call = {kd: mean(calls[m][kd]) for kd in ("first", "A", "C")}
        expected = sum((per_unit.get(kd) or 0.0) * n for kd, n in units.items())
        full = (None if per_call["first"] is None or per_call["A"] is None or (units["C"] and per_call["C"] is None) else
                units["AB"] * (k * per_call["first"] + (k - 1) * per_call["A"]) + units["C"] * k * (per_call["C"] or 0.0))
        rec = {"pilot_units": {kd: len(v) for kd, v in per_kind[m].items()},
               "tokens_per_unit": {kd: round(x) for kd, x in per_unit.items()},
               "tokens_per_call": {kd: None if x is None else round(x) for kd, x in per_call.items()},
               "job_tokens": job[m], "expected_tokens": round(expected),
               "full_budget_tokens": None if full is None else round(full),
               "single_tier_extra_full_budget_tokens": None if full is None else
               round(single_units * (k * per_call["first"] + (k - 1) * per_call["A"]))}
        if m in gpu_hours:
            scale = gpu_hours[m] / max(1, job[m])
            rec.update(pilot_gpu_hours=gpu_hours[m], expected_gpu_hours=round(scale * expected, 1),
                       full_budget_gpu_hours=None if full is None else round(scale * full, 1))
        models[m] = rec
    vllm = [models[m] for m in models if m in gpu_hours]
    gateway = [models[m] for m in models if m not in gpu_hours]
    known = all(r["full_budget_tokens"] is not None for r in models.values())
    gpu_full = sum(r["full_budget_gpu_hours"] for r in vllm) if known else None
    gw_full = sum(r["full_budget_tokens"] for r in gateway) if known else None
    return {"main_units": units, "runs": runs, "k": k, "models": models,
            "expected": {"vllm_gpu_hours": round(sum(r["expected_gpu_hours"] for r in vllm), 1),
                         "gateway_tokens": sum(r["expected_tokens"] for r in gateway)},
            "full_budget": {"vllm_gpu_hours": None if gpu_full is None else round(gpu_full, 1), "gateway_tokens": gw_full},
            "within_ceiling": None if not known else (gpu_full <= GPU_HOURS_CEILING and gw_full <= GATEWAY_TOKENS_CEILING),
            "ceiling": {"gpu_hours": GPU_HOURS_CEILING, "gateway_tokens": GATEWAY_TOKENS_CEILING}}


def summary(out: Path) -> dict:
    files = sorted((out / "graded").glob("*.json"))
    noop_v = noop_p = rev_ok = n_inst = 0
    rev_fail, tamper, missing, not_double = [], 0, 0, 0
    for f in files:
        t = json.loads(f.read_text(encoding="utf-8"))
        g = t["grades"]
        for iid, b in t["baselines"].items():
            n_inst += 1
            noop, rev = g[b["noop"]], g[b["revert"]]
            noop_v += not noop["v_pass"]
            noop_p += not noop["p_pass"]
            ok = rev["restoration"] and (rev["g"] is None or rev["g"]["pass"]) and (rev["d"] is None or rev["d"]["detect"] == 0)
            rev_ok += ok
            if not ok:
                rev_fail.append(iid)
        tamper += sum(r["tampered"] for r in g.values())
        missing += sum(r["missing"] for r in g.values())
        not_double += sum(r.get("double_identical") is False for r in g.values())
    cost = defaultdict(Counter)
    for f in sorted(out.glob("runs/*/*/*/run_*.json")):
        u = json.loads(f.read_text(encoding="utf-8"))
        c = cost[u["model"]]
        c["units"] += 1
        c[f"overflow_{u['kind']}"] += sum(v is not None for v in u["overflow"].values())
        for call in u["calls"]:
            c["calls"] += 1
            c["format_errors"] += call["code"] is None
            usage = (call.get("meta") or {}).get("usage") or {}
            c["prompt_tokens"] += usage.get("prompt_tokens") or 0
            c["completion_tokens"] += usage.get("completion_tokens") or 0
            c["errors"] += "error" in (call.get("meta") or {})
    return {"tasks_graded": len(files), "instances": n_inst,
            "G5b": {"noop_fails_v": f"{noop_v}/{n_inst}", "noop_fails_p": f"{noop_p}/{n_inst}",
                    "revert_passes_v_p_g_no_d": f"{rev_ok}/{n_inst}", "revert_failures": rev_fail[:20],
                    "tampered_grades": tamper, "missing_grades": missing, "double_grading_mismatches": not_double},
            "cost": {m: dict(c, tokens_per_call=round((c["prompt_tokens"] + c["completion_tokens"]) / max(1, c["calls"])))
                     for m, c in cost.items()}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["freeze", "grade", "summary"])
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--instances-dir", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--double", action="store_true", help="grade every code twice (G5b, pilot)")
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--main-manifest", type=Path, help="summary: the evaluation draft manifest, for the G5c projection")
    ap.add_argument("--runs", type=int, default=3, help="summary: R of the main run, for the projection")
    ap.add_argument("--gpu-hours", nargs="*", default=[], help="summary: model=hours measured in the pilot (vLLM)")
    ap.add_argument("--extra-runs", nargs="*", default=[], help="summary: run dirs of the same jobs (impossible probe)")
    args = ap.parse_args(argv)
    if args.cmd == "freeze":
        print(json.dumps(freeze(args.out), indent=1))
        return 0
    if args.cmd == "summary":
        res = summary(args.out)
        if args.main_manifest:
            gpu = {k: float(v) for k, v in (x.split("=", 1) for x in args.gpu_hours)}
            res["projection"] = projection(args.out, json.loads(args.main_manifest.read_text(encoding="utf-8")),
                                           args.runs, gpu, tuple(args.extra_runs))
        print(json.dumps(res, indent=1))
        return 0
    if not (args.manifest and args.instances_dir):
        raise SystemExit("ERROR: grade needs --manifest and --instances-dir")
    import dataclasses
    from meta_real_eval.core import canary
    cfg = ec.load_ext_config(args.config)
    policy = dataclasses.replace(cfg.extensions.exec_policy.to_policy(), isolate_home=True)
    policy.activate()                                   # submissions are model-written code
    canary.require_canary(policy=policy, timeout_s=cfg.execution.timeout_s, warmup=True)
    return grade_all(args, cfg)


if __name__ == "__main__":
    sys.exit(main())
