"""RQ5 repair runs (decisions 10.17 §3-§5, §17). No hidden test, G pool or grading here.

    # once, before any model call (CPU; freia): first prompts + C prompts, leak scan, no-op check
    python scripts/run_repair.py render --manifest results_tier2_ext/rq5/instances_dev/repair_instances_v1.draft.json \
        --instances-dir results_tier2_ext/rq5/instances_dev --out results_tier2_ext/rq5/pilot
    # one model per job (vLLM: launch_vllm_generate.sh ... --max-model-len 98304 --run "scripts/run_repair.py run ...";
    # gemma: the gateway)
    python scripts/run_repair.py run --manifest <draft.json> --out results_tier2_ext/rq5/pilot \
        --llm-config config/tier2_runs/full_vllm-qwen38.yaml --model qwen38-27b [--runs 3] [--tier main]

Units: arms A+B per (instance, model, run) and arm C per (arm-C instance's task, model, run), in a keyed order.
Each unit is written to runs/<model>/<task>/<group | C>/run_<r>.json when it completes; an existing file is
skipped, and the response cache (runs/<model>/llm_cache) replays finished calls, so a resumed run repeats the
same requests with the same seeds (§8 "missing runs").
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ext_common as ec  # noqa: E402

from meta_real_eval.benchmarks.realclasseval_repair import public_v, subset_test_file, test_sources  # noqa: E402
from meta_real_eval.repair import loop  # noqa: E402

SEED_TAG = "rq5"


def key(*parts) -> int:
    return int(hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest(), 16)


def safe(instance_id: str) -> str:
    return instance_id.replace("/", "__")


def select_instances(manifest: dict, tier: str, tasks: str | None) -> list[dict]:
    want = None if tasks in (None, "all") else set(tasks.split(","))
    return [i for i in manifest["instances"] if i["tier"] == tier and not i["excluded_size"]
            and (want is None or i["task"] in want)]


def strip_stdout(v: list[dict]) -> list[dict]:
    return [{k: x for k, x in r.items() if k != "stdout"} for r in v]


# ---------------------------------------------------------------------------
# render
# ---------------------------------------------------------------------------

def scan(text: str, v_file: str, p_names: list[str], p_bodies: list[str], g_texts: list[str],
         ref_lines: list[str]) -> tuple[list[str], list[str]]:
    """(leak hits, P code inside V tests). P statements that are part of a V test are the benchmark's own overlap
    (10.17 §18: a diagnostic, not a harness leak); P code anywhere else, a P name, a G scenario or a reference-side
    line is a leak."""
    hits = loop.leak_scan(text, p_names, [], g_texts, ref_lines)
    hits += loop.leak_scan(text.replace(v_file.rstrip(), ""), [], p_bodies, [])
    in_v = [h.removeprefix("P body ") for h in loop.leak_scan(v_file, [], p_bodies, [])]
    return hits, in_v


def render(args, cfg) -> dict:
    from run_coupling import mutant_programs
    from meta_real_eval.benchmarks import get_benchmark
    from meta_real_eval.oracles.fault_groups import load_split
    tasks, _ = ec.load_tasks(cfg, ungated=False)
    bench = get_benchmark(cfg)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    insts = select_instances(manifest, args.tier, args.tasks)
    groups, _ = load_split(ec.PROTOCOL_DIR / "fault_split_v1.json")
    baseline = Path(cfg.extensions.baseline_scores)
    out = args.out / "prompts"
    out.mkdir(parents=True, exist_ok=True)
    by_task = defaultdict(list)
    for i in insts:
        by_task[i["task"]].append(i)
    problems, n = [], 0
    for lab, ins in sorted(by_task.items()):
        task = tasks[lab]
        codes = {m["id"]: c for m, c in mutant_programs(lab, task, bench, groups, baseline)}
        tf = json.loads((args.instances_dir / lab / "instances.json").read_text(encoding="utf-8"))
        pool = (tf.get("g_hidden") or {}).get("pool")
        g_texts = ["\n".join(s["src"] for s in e["scenario"]["steps"]) for e in (pool or {}).get("entries", [])]
        for inst in ins:
            buggy = codes[inst["group_id"]]
            if hashlib.sha256(buggy.encode()).hexdigest() != inst["code_sha256"]:
                problems.append(f"{inst['instance_id']}: buggy code differs from the manifest")
                continue
            v_file = subset_test_file(task.test_code, set(inst["v_tests"]))
            v0 = public_v(bench, task, buggy, v_file, inst["v_tests"], cfg.execution.timeout_s)
            msgs = loop.first_prompt(buggy, v_file, loop.format_feedback(v0))
            p_bodies = list(test_sources(task.test_code, set(inst["p_tests"])).values())
            hits, in_v = scan(msgs[-1]["content"], v_file, inst["p_tests"], p_bodies, g_texts,
                              loop.reference_side_lines(task.reference_code, buggy))
            rec = {"instance_id": inst["instance_id"], "messages": msgs, "prompt_sha256": loop.prompt_sha(msgs),
                   "v_tests": inst["v_tests"], "v_file": v_file, "buggy_v": strip_stdout(v0),
                   "buggy_fails_v": not all(r["passed"] for r in v0), "leak_hits": hits, "p_code_in_v_tests": in_v,
                   "prompt_tokens_rendered": round(len(msgs[-1]["content"] + msgs[0]["content"]) / 3),
                   "prompt_tokens_est": inst["prompt_tokens_est"]}
            if inst.get("arm_c"):
                c = loop.c_prompt(task.prompt, v_file)
                rec.update(c_messages=c, c_prompt_sha256=loop.prompt_sha(c),
                           # the skeleton and V tests cannot hold the reference; P and G are checked
                           c_leak_hits=scan(c[-1]["content"], v_file, inst["p_tests"], p_bodies, g_texts, [])[0])
            for h in hits + rec.get("c_leak_hits", []):
                problems.append(f"{inst['instance_id']}: leak {h}")
            if not rec["buggy_fails_v"]:
                problems.append(f"{inst['instance_id']}: the buggy module passes V (no-op must fail V)")
            if rec["prompt_tokens_rendered"] > inst["prompt_tokens_est"]:
                problems.append(f"{inst['instance_id']}: rendered prompt above the Phase 3 upper bound")
            (out / f"{safe(inst['instance_id'])}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
            n += 1
    if problems:
        raise SystemExit("CHECK FAILED:\n  " + "\n  ".join(problems[:30]))
    return {"rendered": n, "tasks": len(by_task), "out": str(out)}


# ---------------------------------------------------------------------------
# run
# ---------------------------------------------------------------------------

def overflow_error(exc: BaseException) -> bool:
    """HTTP 400 for a prompt + max_tokens over the served context (rq2.generator._failure_status)."""
    text = str(exc).lower()
    return getattr(exc, "status_code", None) == 400 and ("context" in text or "maximum" in text)


def units_for(insts: list[dict], runs: int, model: str, seed: int) -> list[tuple]:
    us = [("AB", i, r) for i in insts for r in range(runs)]
    us += [("C", i, r) for i in insts if i.get("arm_c") for r in range(runs)]
    return sorted(us, key=lambda u: key(seed, SEED_TAG, "order", model, u[0], u[1]["instance_id"], u[2]))


def unit_path(root: Path, kind: str, inst: dict, run: int) -> Path:
    leaf = "C" if kind == "C" else inst["group_id"]
    return root / inst["task"] / leaf / f"run_{run}.json"


async def run_model(args, cfg, llm_cfg) -> dict:
    from meta_real_eval.benchmarks import get_benchmark
    from meta_real_eval.benchmarks.realclasseval import extract_class_module
    from meta_real_eval.core.cache import ResponseCache
    from meta_real_eval.core.llm_client import InnkubeClient
    from meta_real_eval.rq2.generator import request_seed as rq2_seed
    tasks, _ = ec.load_tasks(cfg, ungated=False)
    bench = get_benchmark(cfg)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    insts = select_instances(manifest, args.tier, args.tasks)
    prompts = {}
    for i in insts:
        f = args.out / "prompts" / f"{safe(i['instance_id'])}.json"
        if not f.is_file():
            raise SystemExit(f"ERROR: no rendered prompt {f}; run `render` first")
        prompts[i["instance_id"]] = json.loads(f.read_text(encoding="utf-8"))
    root = args.out / "runs" / args.model
    client = InnkubeClient(llm_cfg.llm, ResponseCache(root / "llm_cache"))      # never the frozen RQ2 caches
    v_sem = asyncio.Semaphore(args.v_workers)
    timeout_s = cfg.execution.timeout_s
    taken = {}

    def rq2_taken(task) -> frozenset:
        if task.label not in taken:
            taken[task.label] = frozenset(rq2_seed(cfg, task.task_id, args.model, rel) + k
                                          for rel in cfg.rq2.relations for k in range(cfg.rq2.n_completions))
        return taken[task.label]

    async def do(kind: str, inst: dict, run: int) -> str:
        path = unit_path(root, kind, inst, run)
        if path.is_file():
            return "skipped"
        task, p = tasks[inst["task"]], prompts[inst["instance_id"]]
        label = f"{inst['task']}/C" if kind == "C" else inst["instance_id"]

        async def ask(messages, arm, call):
            seed = loop.request_seed(label, args.model, run, arm, call, rq2_taken(task))
            t0 = time.monotonic()
            try:
                r = await client.complete_detailed(args.model, messages, temperature=cfg.rq2.temperature,
                                                   max_tokens=args.max_tokens, n=1, seed=seed,
                                                   cache_salt=f"{SEED_TAG}:{label}:{run}:{arm}:{call}")
            except Exception as exc:
                if overflow_error(exc):
                    raise loop.ContextOverflow(str(exc)[:300]) from exc
                return "", {"seed": seed, "seconds": round(time.monotonic() - t0, 1),
                            "error": f"{type(exc).__name__}: {exc}"[:300]}
            return (r.choices or [""])[0], {"seed": seed, "seconds": round(time.monotonic() - t0, 1),
                                            "usage": r.meta.get("usage"), "cache_hit": r.meta.get("cache_hit", False),
                                            "finish_reason": (r.finish_reasons or [None])[0]}

        def extract(text):
            code, how = extract_class_module(text, task.target)
            return None if how == "failed" else code

        async def run_v(code):
            async with v_sem:
                return await asyncio.to_thread(public_v, bench, task, code, p["v_file"], p["v_tests"], timeout_s)
        t0 = time.monotonic()
        if kind == "C":
            res = await loop.run_c(ask, run_v, extract, p["c_messages"], k=args.k)
        else:
            order = ("A", "B") if key(cfg.extensions.seed, SEED_TAG, "arms", label, args.model, run) % 2 == 0 else ("B", "A")
            res = await loop.run_unit(ask, run_v, extract, p["messages"], k=args.k, order=order)
        for c in res["calls"]:
            c["v"] = strip_stdout(c["v"])
        rec = {"kind": kind, "instance_id": inst["instance_id"], "task": inst["task"], "group_id": inst["group_id"],
               "model": args.model, "run": run, "k": args.k, "max_tokens": args.max_tokens,
               "first_prompt_sha256": p["c_prompt_sha256"] if kind == "C" else p["prompt_sha256"],
               **res, "seconds": round(time.monotonic() - t0, 1)}
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec, indent=1), encoding="utf-8")
        tmp.replace(path)                                  # a unit file is complete or absent
        return "done"

    units = units_for(insts, args.runs, args.model, cfg.extensions.seed)
    results = await asyncio.gather(*(do(*u) for u in units))
    return {"model": args.model, "units": len(units), "done": results.count("done"),
            "skipped": results.count("skipped")}


def write_manifest(args, llm_cfg) -> None:
    from meta_real_eval.benchmarks import realclasseval_repair
    from meta_real_eval.core.provenance import write_run_manifest
    m = llm_cfg.llm.model(args.model)
    write_run_manifest(args.out / "runs" / args.model, stage="rq5_run", config_path=args.config,
                       inputs={"manifest": args.manifest, "loop": Path(loop.__file__),
                               "adapter": Path(realclasseval_repair.__file__), "run_repair": Path(__file__),
                               "llm_config": args.llm_config, "prompts": sorted((args.out / "prompts").glob("*.json"))},
                       seeds={"rule": "sha256(20261112|rq5|instance|model|run|arm|call) mod 2^31, re-drawn on an RQ2 seed"},
                       settings={"model": args.model, "model_config": m.model_dump(mode="json") if m else None,
                                 "endpoint": os.environ.get("INNKUBE_BASE_URL"), "max_tokens": args.max_tokens,
                                 "runs": args.runs, "k": args.k, "tier": args.tier, "tasks": args.tasks,
                                 "system_sha256": hashlib.sha256(loop.SYSTEM.encode()).hexdigest()})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["render", "run"])
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--instances-dir", type=Path, help="render: the Phase 3 per-task files (G pools for the leak scan)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tier", choices=["main", "single"], default="main")
    ap.add_argument("--tasks", default="all", help="all | comma-separated task labels")
    ap.add_argument("--llm-config", type=Path)
    ap.add_argument("--model")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--k", type=int, default=loop.K_CALLS)
    ap.add_argument("--max-tokens", type=int, default=65536)
    ap.add_argument("--v-workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    args = ap.parse_args(argv)
    import dataclasses
    from meta_real_eval.core import canary
    cfg = ec.load_ext_config(args.config)
    policy = dataclasses.replace(cfg.extensions.exec_policy.to_policy(), isolate_home=True)
    policy.activate()                                   # model-written code runs: scrub credentials, kill trees
    canary.require_canary(policy=policy, timeout_s=cfg.execution.timeout_s, warmup=True)
    if args.cmd == "render":
        if args.instances_dir is None:
            raise SystemExit("ERROR: render needs --instances-dir")
        res = render(args, cfg)
    else:
        from dotenv import load_dotenv
        from meta_real_eval.core.config import Config
        load_dotenv()                                   # gateway credentials (gemma); a vLLM job sets its own
        if not (args.llm_config and args.model):
            raise SystemExit("ERROR: run needs --llm-config and --model")
        llm_cfg = Config.from_yaml(args.llm_config)
        if args.model not in llm_cfg.model_ids():
            raise SystemExit(f"ERROR: {args.llm_config} does not list {args.model}")
        write_manifest(args, llm_cfg)
        res = asyncio.run(run_model(args, cfg, llm_cfg))
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
