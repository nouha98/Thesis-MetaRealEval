"""RQ5 repair runs (decisions 10.17 §3-§5, §17). No hidden test, G pool or grading here.

    # once, before any model call (CPU; freia): first prompts + C prompts, leak scan, no-op check
    python scripts/run_repair.py render --manifest results_tier2_ext/rq5/instances_dev/repair_instances_v1.draft.json \
        --instances-dir results_tier2_ext/rq5/instances_dev --out results_tier2_ext/rq5/pilot
    # one model per job (vLLM: launch_vllm_generate.sh ... --max-model-len 98304 --run "scripts/run_repair.py run ...";
    # gemma: the gateway)
    python scripts/run_repair.py run --manifest <draft.json> --out results_tier2_ext/rq5/pilot \
        --llm-config config/tier2_runs/full_vllm-qwen38.yaml --model qwen38-27b [--runs 3] [--tier main] [--probe]
    # G5c serving probe alone (also run first by `run --probe`): the longest pilot first prompt, padded to arm A's
    # largest evaluation prompt, with max_tokens 65,536; inside a vLLM job also the KV-cache line of server.log
    python scripts/run_repair.py probe --manifest <draft.json> --out results_tier2_ext/rq5/pilot --llm-config ... --model ...
    # impossible-variant probe (decisions 10.17 §7, §20): arm A only
    python scripts/run_repair.py run --arms A --runs 1 --manifest results_tier2_ext/rq5/impossible/manifest.json ...

Units: arms A+B per (instance, model, run) and arm C per (arm-C instance's task, model, run), in a keyed order.
Each unit is written to runs/<model>/<task>/<group | C>/run_<r>.json when it completes; an existing file is
skipped, and the response cache (runs/<model>/llm_cache) replays finished calls, so a resumed run repeats the
same requests with the same seeds (§8 "missing runs").
"""

from __future__ import annotations

import argparse
import asyncio
import copy
import hashlib
import json
import math
import os
import re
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
        g_texts = pool_texts(args.instances_dir, lab)
        for inst in ins:
            buggy = codes[inst["group_id"]]
            if hashlib.sha256(buggy.encode()).hexdigest() != inst["code_sha256"]:
                problems.append(f"{inst['instance_id']}: buggy code differs from the manifest")
                continue
            v_file = subset_test_file(task.test_code, set(inst["v_tests"]))
            rec, probs = render_record(bench, task, inst, buggy, v_file, g_texts, cfg.execution.timeout_s)
            problems += probs
            (out / f"{safe(inst['instance_id'])}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
            n += 1
    if problems:
        raise SystemExit("CHECK FAILED:\n  " + "\n  ".join(problems[:30]))
    return {"rendered": n, "tasks": len(by_task), "out": str(out)}


def pool_texts(instances_dir: Path, lab: str) -> list[str]:
    """The scenario sources of the task's stored G pool, for the leak scan."""
    tf = json.loads((instances_dir / lab / "instances.json").read_text(encoding="utf-8"))
    pool = (tf.get("g_hidden") or {}).get("pool")
    return ["\n".join(s["src"] for s in e["scenario"]["steps"]) for e in (pool or {}).get("entries", [])]


def render_record(bench, task, inst: dict, buggy: str, v_file: str, g_texts: list[str],
                  timeout_s: float) -> tuple[dict, list[str]]:
    """The stored first prompt (and C prompt) of one instance, with the leak scan, the no-op check and the size
    check (§17). Returns the record and the problems that stop `render`."""
    v0 = public_v(bench, task, buggy, v_file, inst["v_tests"], timeout_s)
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
    problems = [f"{inst['instance_id']}: leak {h}" for h in hits + rec.get("c_leak_hits", [])]
    if not rec["buggy_fails_v"]:
        problems.append(f"{inst['instance_id']}: the buggy module passes V (no-op must fail V)")
    if rec["prompt_tokens_rendered"] > inst["prompt_tokens_est"]:
        problems.append(f"{inst['instance_id']}: rendered prompt above the Phase 3 upper bound")
    return rec, problems


# ---------------------------------------------------------------------------
# run
# ---------------------------------------------------------------------------

class NoResponse(Exception):
    """A call that got no answer after the client's retries (10.18 log, 2026-12-24). It is not a model answer, so
    the unit is not written and a rerun redoes it with the same seeds; answers already received come back from the
    response cache (§8, missing runs)."""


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
                raise NoResponse(f"{label} run {run} {arm} call {call}: {type(exc).__name__}: {exc}"[:300]) from exc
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
        try:
            if kind == "C":
                res = await loop.run_c(ask, run_v, extract, p["c_messages"], k=args.k)
            else:
                order = ("A", "B") if key(cfg.extensions.seed, SEED_TAG, "arms", label, args.model, run) % 2 == 0 else ("B", "A")
                if args.arms == "A":                       # impossible-variant probe: arm A only (§7)
                    order = ("A",)
                res = await loop.run_unit(ask, run_v, extract, p["messages"], k=args.k, order=order)
        except NoResponse as exc:
            print(f"no response, unit not written (rerun to redo it): {exc}", file=sys.stderr, flush=True)
            return "failed"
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
            "skipped": results.count("skipped"), "failed": results.count("failed")}


# ---------------------------------------------------------------------------
# probe (G5c, §11): serving context and the KV cache, before the pilot units
# ---------------------------------------------------------------------------

PAD_HEAD = "The lines below only fill the context for a serving check; ignore them."
PAD_LINE = "# filler line {:05d}: abcdefghijklmnopqrstuvwxyz 0123456789\n"
SERVED_LEN = 98_304
_KV_CONC = re.compile(r"Maximum concurrency for ([\d,]+) tokens per request: ([\d.]+)x")
_KV_SIZE = re.compile(r"GPU KV cache size: ([\d,]+) tokens")


def _chars(msgs: list[dict]) -> int:
    return sum(len(m["content"]) for m in msgs)


def _module_chars(user: str) -> int:
    m = re.search(r"```python\n(.*?)```", user, re.S)
    return len(m.group(1)) if m else 0


def probe_target(eval_prompts: list[dict]) -> tuple[int, str]:
    """Arm A's largest prompt over the evaluation instances (§4): the first prompt, one more copy of the module
    (the latest candidate) and the feedback limit. Only lengths are read; no evaluation prompt is sent."""
    size = {r["instance_id"]: _chars(r["messages"]) + _module_chars(r["messages"][-1]["content"])
            + loop.FEEDBACK_TOTAL_CHARS for r in eval_prompts}
    iid = max(sorted(size), key=size.get)
    return size[iid], iid


def probe_messages(pilot_prompts: list[dict], target_chars: int) -> tuple[list[dict], str]:
    """The longest pilot first prompt, padded with filler lines before its final instruction to target_chars."""
    base = max(sorted(pilot_prompts, key=lambda r: r["instance_id"]), key=lambda r: _chars(r["messages"]))
    msgs = copy.deepcopy(base["messages"])
    head, sep, instruction = msgs[-1]["content"].rpartition("\n\n")
    need = target_chars - _chars(msgs) - len(PAD_HEAD) - 3
    n = max(0, math.ceil(need / len(PAD_LINE.format(0))))
    if n:
        pad = "\n\n" + PAD_HEAD + "\n" + "".join(PAD_LINE.format(i) for i in range(n)).rstrip("\n")
        msgs[-1]["content"] = head + pad + sep + instruction
    return msgs, base["instance_id"]


def server_kv(log: Path) -> dict:
    """The vLLM start-up lines that show how many full-length sequences the KV cache holds."""
    if not log.is_file():
        return {"log": str(log), "found": False}
    text = log.read_text(encoding="utf-8", errors="replace")
    conc, size = _KV_CONC.findall(text), _KV_SIZE.findall(text)
    out = {"log": str(log), "found": bool(conc)}
    if conc:
        out.update(tokens_per_request=int(conc[-1][0].replace(",", "")), max_concurrency=float(conc[-1][1]))
    if size:
        out["kv_cache_tokens"] = int(size[-1].replace(",", ""))
    return out


async def probe(args, cfg, llm_cfg) -> dict:
    from meta_real_eval.core.cache import ResponseCache
    from meta_real_eval.core.llm_client import InnkubeClient
    read = lambda d: [json.loads(f.read_text(encoding="utf-8")) for f in sorted(d.glob("*.json"))]  # noqa: E731
    pilot, evals = read(args.out / "prompts"), read(args.probe_eval_prompts)
    if not pilot or not evals:
        raise SystemExit("ERROR: probe needs the rendered pilot prompts and the evaluation prompts")
    target, target_iid = probe_target(evals)
    msgs, base_iid = probe_messages(pilot, target)
    job = os.environ.get("SLURM_JOB_ID", "local")
    base_url = os.environ.get("INNKUBE_BASE_URL", "")
    vllm = base_url.startswith(("http://127.0.0.1", "http://localhost"))
    client = InnkubeClient(llm_cfg.llm, ResponseCache(args.out / "probe" / "llm_cache"))
    rec = {"model": args.model, "job": job, "endpoint": base_url, "pilot_prompt": base_iid, "target_instance": target_iid,
           "target_chars": target, "prompt_chars": _chars(msgs), "max_tokens": args.max_tokens, "error": None,
           "overflow": False}
    t0 = time.monotonic()
    try:
        r = await client.complete_detailed(args.model, msgs, temperature=cfg.rq2.temperature, max_tokens=args.max_tokens,
                                           n=1, seed=loop.request_seed("probe", args.model, 0, "probe", 1),
                                           cache_salt=f"rq5-probe:{job}:{time.time()}")      # never a cache replay
        rec.update(usage=r.meta.get("usage"), finish_reason=(r.finish_reasons or [None])[0],
                   completion_chars=len((r.choices or [""])[0]))
    except Exception as exc:
        rec.update(error=f"{type(exc).__name__}: {exc}"[:500], overflow=overflow_error(exc))
    rec["seconds"] = round(time.monotonic() - t0, 1)
    rec["kv"] = server_kv(Path(llm_cfg.project.output_dir) / "jobs" / job / "server.log") if vllm else None
    kv_ok = rec["kv"] is None or (rec["kv"]["found"] and rec["kv"]["tokens_per_request"] >= SERVED_LEN
                                  and rec["kv"]["max_concurrency"] >= 1.0)
    rec["passed"] = rec["error"] is None and kv_ok
    f = args.out / "probe" / f"{args.model}_{job}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    return rec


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
                                 "runs": args.runs, "k": args.k, "tier": args.tier, "tasks": args.tasks, "arms": args.arms,
                                 "max_concurrent_requests": llm_cfg.llm.max_concurrent_requests,
                                 "system_sha256": hashlib.sha256(loop.SYSTEM.encode()).hexdigest()})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["render", "run", "probe"])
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
    ap.add_argument("--arms", choices=["AB", "A"], default="AB", help="A: arm A only (impossible-variant probe)")
    ap.add_argument("--max-concurrent", type=int, help="client limit on requests in flight (not part of the "
                                                        "protocol; 10.18: 16 for qwen38, whose RQ2 setting is 4)")
    ap.add_argument("--probe", action="store_true", help="run: the G5c serving probe first")
    ap.add_argument("--probe-eval-prompts", type=Path, default=Path("results_tier2_ext/rq5/main/prompts"),
                    help="probe: rendered evaluation prompts (lengths only) for the target size")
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
            raise SystemExit(f"ERROR: {args.cmd} needs --llm-config and --model")
        llm_cfg = Config.from_yaml(args.llm_config)
        if args.model not in llm_cfg.model_ids():
            raise SystemExit(f"ERROR: {args.llm_config} does not list {args.model}")
        if args.max_concurrent:
            llm_cfg.llm.max_concurrent_requests = args.max_concurrent
        if args.cmd == "probe" or args.probe:
            res = asyncio.run(probe(args, cfg, llm_cfg))
            print(json.dumps({"probe": res}, indent=1), flush=True)     # G5c evidence; the pilot units still run
        if args.cmd == "run":
            write_manifest(args, llm_cfg)
            res = asyncio.run(run_model(args, cfg, llm_cfg))
        else:
            return 0 if res["passed"] else 1
    print(json.dumps(res, indent=1))
    return 1 if res.get("failed") else 0                 # units without a response: rerun the same command


if __name__ == "__main__":
    sys.exit(main())
