"""Feature 1 (protocol 10.19): generate location-based LLM mutants (arms S1 and S2).

    # render the prompts of every drawn site (no model call)
    python scripts/run_site_mutation.py render --draft results_tier2_ext/sites/draft_dev.json \
        --out results_tier2_ext/sites/pilot
    # generate for one model (resumes: finished units are skipped)
    python scripts/run_site_mutation.py run --draft ... --out results_tier2_ext/sites/pilot \
        --llm-config config/tier2_runs/full_innkube.yaml --model gemma4-31b-it --max-concurrent 4
    # funnel, cost and the coverage rule for S (yield only)
    python scripts/run_site_mutation.py summary --draft ... --out results_tier2_ext/sites/pilot
    # G3b: every ok option re-checked on the stored code (a single one-line edit inside its site)
    python scripts/run_site_mutation.py recheck --draft ... --out results_tier2_ext/sites/pilot
    # fault records of every ok option, for scripts/evaluate_fault_populations.py
    python scripts/run_site_mutation.py export --draft ... --out results_tier2_ext/sites/pilot

One unit = (task, site, arm, model). Its attempts: send the prompt, parse at most three options,
validate each (``location_mutator.validate``); stop at the first attempt with an ok option, at
most 4 attempts, each with its own seed. A call without an answer is not an attempt: it is
redone with the same seed (at most 3 times), then once with a re-drawn seed. If none of these
answers, the unit is NOT written (as RQ5, 10.18 log of 2026-12-24): it is not a model outcome, so a
later run of the same command redoes it with the same seeds, and the answers already received
come back from the response cache. The run then exits with code 4 and names the units. Drawn
units that still have no file when the pilot ends are reported by ``summary`` as missing
(transport), by model and arm. No generated code is executed here.

Only a call that got no answer is redone: a timeout, a connection error, HTTP 408/409/429/5xx, or
the client's ``TransportFailure`` after its own retries (``is_transport``). A request that the
client or the gateway refuses (missing credentials, HTTP 400/401/403/404, ...) would fail the same
way on every redo, so the run stops at once and exits with code 5; units already written are kept.
Credentials come from ``.env`` at the checkout root, as in ``run_repair.py``; a vLLM job exports its
own. The run refuses to start without ``INNKUBE_API_KEY`` and ``INNKUBE_BASE_URL`` (10.19 pilot log
of 2026-12-26: the first gemma pilot job loaded no credentials and made no model call).

Pilot ceiling (10.19 §4): ``--token-budget N`` stops the run before a unit would start once the
model's units in ``--out`` have used N tokens (prompt + completion, cache hits not counted).
Units already running finish, so the overshoot is at most ``--max-concurrent`` units. Units not
started are written nowhere and are picked up by a later run. The run then exits with code 3 and
says so: the author is told and decides; nothing is resumed without that decision.

Isolation (plan rev. 3): this script changes no file RQ5 loads; gemma runs only while no RQ5
gemma job runs, with a client limit of 4; vLLM jobs are named ``f1-...``.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Awaitable, Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_common as sc  # noqa: E402
from site_common import ec  # noqa: E402

from meta_real_eval.rq1 import location_mutator as lm  # noqa: E402
from meta_real_eval.rq1.mutation_sites import parse  # noqa: E402

Ask = Callable[[list, int], Awaitable[tuple[str, dict]]]


class MissingTransport(Exception):
    """A call that got no answer after the redo policy (10.19 §4)."""


class RequestRefused(Exception):
    """A request the client or the gateway refused: redoing it cannot help, so the run stops."""


def is_transport(exc: BaseException) -> bool:
    """True if the call got no answer (redone under 10.19 §4), False if the request was refused."""
    import openai
    from meta_real_eval.core.llm_client import TransportFailure
    if isinstance(exc, (TransportFailure, openai.APIConnectionError, openai.RateLimitError, TimeoutError,
                        ConnectionError)):
        return True
    return isinstance(exc, openai.APIStatusError) and (exc.status_code >= 500 or exc.status_code in (408, 409))


def require_credentials(env=None) -> None:
    """Refuse to start without the gateway settings (a vLLM job exports its own)."""
    env = os.environ if env is None else env
    missing = [v for v in ("INNKUBE_API_KEY", "INNKUBE_BASE_URL") if not env.get(v)]
    if missing:
        raise SystemExit(f"ERROR: {' and '.join(missing)} not set. The checkout has no .env with them (link the "
                         "main checkout's .env into this one) and the job did not export them; no call was made.")


# ---------------------------------------------------------------------------
# one unit (pure apart from the injected ``ask``; tested with a fake model)
# ---------------------------------------------------------------------------

async def run_unit(ask: Ask, source: str, site, arm: str, *, max_attempts: int = sc.MAX_ATTEMPTS,
                   reference_tree=None) -> dict:
    msgs = lm.messages(source, site, arm)
    rtree = reference_tree if reference_tree is not None else parse(source)
    attempts = []
    for attempt in range(1, max_attempts + 1):
        text, meta = await ask(msgs, attempt)
        options = lm.parse_options(text)
        results = []
        for opt in options:
            r = lm.validate(source, site, opt, rtree)
            if r["status"] == "ok":
                r["flags"] = lm.site_flags(r["code"], site)
                r["code_sha256"] = sc.sha256(r["code"])
            results.append(r)
        attempts.append({"attempt": attempt, "answer": text, "answer_sha256": sc.sha256(text or ""),
                         "n_options": len(options), "results": results, "meta": meta})
        if any(r["status"] == "ok" for r in results):
            break
    n_ok = sum(r["status"] == "ok" for a in attempts for r in a["results"])
    return {"status": "ok" if n_ok else "no_ok", "n_ok": n_ok, "prompt_sha256": sc.sha256(json.dumps(msgs)),
            "attempts": attempts}


def make_ask(client, model: str, seed: int, task: str, site_id: str, arm: str, max_tokens: int, temperature: float):
    """The real ``ask``: seeds per attempt, and the no-answer policy of 10.19 §4."""
    async def ask(messages, attempt):
        tries = [(0, i) for i in range(1 + sc.SAME_SEED_REDOS)] + [(r, 0) for r in range(1, 1 + sc.REDRAWS)]
        errors = []
        for redraw, _ in tries:
            s = sc.request_seed(seed, task, site_id, arm, model, attempt, redraw)
            t0 = time.monotonic()
            try:
                r = await client.complete_detailed(model, messages, temperature=temperature, max_tokens=max_tokens, n=1,
                                                   seed=s, cache_salt=f"{sc.SEED_TAG}:{task}:{site_id}:{arm}:{attempt}:{redraw}")
            except Exception as exc:
                if not is_transport(exc):                # refused: every redo would fail the same way
                    raise RequestRefused(f"{task} {site_id} {arm}: {type(exc).__name__}: {exc}"[:400]) from exc
                errors.append(f"{type(exc).__name__}: {exc}"[:300])   # transport: no answer
                continue
            return (r.choices or [""])[0], {"seed": s, "redraw": redraw, "transport_errors": errors,
                                            "seconds": round(time.monotonic() - t0, 1), "usage": r.meta.get("usage"),
                                            "cache_hit": r.meta.get("cache_hit", False),
                                            "finish_reason": (r.finish_reasons or [None])[0]}
        raise MissingTransport(" | ".join(errors[-2:]))
    return ask


# ---------------------------------------------------------------------------
# commands
# ---------------------------------------------------------------------------

def load_draft(path: Path) -> dict:
    d = json.loads(path.read_text(encoding="utf-8"))
    if d.get("prompt_hashes") != lm.prompt_hashes():
        raise SystemExit("ERROR: the draft was made with other prompt texts (prompt hashes differ)")
    return d


def sources_for(cfg, args, draft) -> dict:
    from meta_real_eval.benchmarks import get_benchmark
    tasks, _ = ec.load_tasks(cfg, args.ungated)
    bench = get_benchmark(cfg)
    out = {}
    for t in sc.select(draft["tasks"], args.tasks):
        src = bench.mutation_source(tasks[t])
        if sc.sha256(src) != draft["tasks"][t]["source_sha256"]:
            raise SystemExit(f"ERROR: {t}: reference differs from the draft (sha256)")
        out[t] = src
    return out


def render(args, cfg) -> dict:
    draft = load_draft(args.draft)
    srcs = sources_for(cfg, args, draft)
    n, problems = 0, []
    for t, src in srcs.items():
        rec = draft["tasks"][t]
        sites = sc.sites_by_id(rec)
        for sid in sc.drawn_site_ids(rec):
            for arm in lm.ARMS:
                msgs = lm.messages(src, sites[sid], arm)
                user = msgs[1]["content"]
                if user.count(lm.PLACEHOLDER) != 1:
                    problems.append(f"{t}/{sid}/{arm}: placeholder count {user.count(lm.PLACEHOLDER)}")
                sc.write_json_atomic(args.out / "prompts" / t / f"{sid}__{arm}.json",
                                     {"messages": msgs, "prompt_sha256": sc.sha256(json.dumps(msgs)),
                                      "draws": sc.site_draws(rec, sid)})
                n += 1
    if problems:
        raise SystemExit("ERROR: " + "; ".join(problems[:10]))
    return {"prompts": n, "tasks": len(srcs)}


def unit_tokens(u: dict) -> int:
    """Tokens a unit cost: prompt + completion of every attempt that was not a response-cache hit."""
    n = 0
    for a in u.get("attempts", []):
        meta = a.get("meta") or {}
        if meta.get("cache_hit"):
            continue
        usage = meta.get("usage") or {}
        n += (usage.get("prompt_tokens") or 0) + (usage.get("completion_tokens") or 0)
    return n


async def run(args, cfg, llm_cfg) -> dict:
    from meta_real_eval.core.cache import ResponseCache
    from meta_real_eval.core.llm_client import InnkubeClient
    draft = load_draft(args.draft)
    srcs = sources_for(cfg, args, draft)
    client = InnkubeClient(llm_cfg.llm, ResponseCache(args.out / "llm_cache" / args.model))
    sem = asyncio.Semaphore(args.max_concurrent)
    seed = cfg.extensions.seed
    budget = getattr(args, "token_budget", None)
    spent = {"tokens": sum(unit_tokens(u) for u in iter_units(args.out, args.model))}

    async def one(t, site, arm, rtree):
        path = sc.unit_path(args.out, args.model, t, site.site_id, arm)
        if path.is_file():
            return "skipped"
        ask = make_ask(client, args.model, seed, t, site.site_id, arm, args.max_tokens, args.temperature)
        base = {"task": t, "site_id": site.site_id, "kind": site.kind, "subkind": site.subkind, "arm": arm,
                "model": args.model, "draws": sc.site_draws(draft["tasks"][t], site.site_id)}
        async with sem:
            if budget is not None and spent["tokens"] >= budget:
                return "not_started_budget"            # no file: a later run (after the author decides) does it
            try:
                res = await run_unit(ask, srcs[t], site, arm, reference_tree=rtree)
            except MissingTransport as exc:            # no file: a rerun redoes it with the same seeds (10.18)
                print(f"no answer, unit not written (rerun to redo it): {t} {site.site_id} {arm}: {exc}",
                      file=sys.stderr, flush=True)
                return "no_answer_not_written"
            spent["tokens"] += unit_tokens(res)
        sc.write_json_atomic(path, {**base, **res})
        return res["status"]

    jobs = []
    for t, src in srcs.items():
        rec = draft["tasks"][t]
        sites = sc.sites_by_id(rec)
        rtree = parse(src)
        jobs += [one(t, sites[sid], arm, rtree) for sid in sc.drawn_site_ids(rec, args.s) for arm in lm.ARMS]
    statuses = await asyncio.gather(*jobs)
    return {"model": args.model, "units": len(jobs), "tokens_spent_no_cache": spent["tokens"],
            "token_budget": budget, **Counter(statuses)}


def iter_units(out: Path, model: str = "*"):
    for f in sorted((out / "units").glob(f"{model}/*/*.json")):
        yield json.loads(f.read_text(encoding="utf-8"))


def args_s(args) -> int:
    return getattr(args, "s", None) or max(sc.S_CHOICES)


def summary(args) -> dict:
    draft = load_draft(args.draft)
    funnel = defaultdict(Counter)
    tokens = Counter()
    ok_codes = defaultdict(list)            # (model, task, site, arm) -> codes
    spent = Counter()
    for u in iter_units(args.out):
        spent[u["model"]] += unit_tokens(u)
        key = (u["model"], u["arm"], u["kind"])
        funnel[key]["units"] += 1
        funnel[key][f"unit_{u['status']}"] += 1
        for a in u.get("attempts", []):
            funnel[key]["attempts"] += 1
            funnel[key]["options"] += a["n_options"]
            for r in a["results"]:
                funnel[key][r["status"]] += 1
                if r["status"] == "ok":
                    ok_codes[(u["model"], u["task"], u["site_id"], u["arm"])].append(r["code"])
            usage = (a.get("meta") or {}).get("usage") or {}
            tokens[u["model"]] += (usage.get("prompt_tokens") or 0) + (usage.get("completion_tokens") or 0)
    models = sorted({m for m, *_ in ok_codes} | {k[0] for k in funnel})
    # coverage rule (10.19 §8): smallest S with >= 90% of tasks having >= 2 distinct ok S2 programs for every model
    rule = {}
    for s in sc.S_CHOICES:
        eligible = qualified = 0
        for t, rec in draft["tasks"].items():
            prim = rec["draws"]["primary"][:s]
            if not prim:
                continue
            eligible += 1
            if models and all(sc.distinct_programs(c for sid in prim for c in ok_codes.get((m, t, sid, "S2"), [])) >= 2
                              for m in models):
                qualified += 1
        rule[s] = {"tasks": eligible, "qualified": qualified, "share": round(qualified / eligible, 4) if eligible else None}
    # if no S meets the rule, S = 12 and the coverage reached is reported (10.19 §8)
    met = next((s for s in sc.S_CHOICES if rule[s]["share"] is not None and rule[s]["share"] >= 0.9), None)
    chosen = met if met is not None else max(sc.S_CHOICES)
    present, per_arm = Counter(), defaultdict(Counter)     # (model, arm) -> units on file; attempts, ok units
    for (m, a, _k), c in funnel.items():
        present[(m, a)] += c["units"]
        per_arm[(m, a)].update({"units": c["units"], "attempts": c["attempts"], "units_ok": c["unit_ok"]})
    attempts = {f"{m}|{a}": {"units": c["units"], "attempts_per_unit": round(c["attempts"] / c["units"], 3),
                              "share_units_ok": round(c["units_ok"] / c["units"], 3)}
                for (m, a), c in sorted(per_arm.items()) if c["units"]}
    expected = sum(len(sc.drawn_site_ids(rec, args_s(args))) for rec in draft["tasks"].values())
    missing = {f"{m}|{a}": expected - present[(m, a)] for m in models for a in lm.ARMS if expected - present[(m, a)]}
    res = {"funnel": {f"{m}|{a}|{k}": dict(c) for (m, a, k), c in sorted(funnel.items())},
           "units_expected_per_model_arm": expected, "units_missing_transport": missing, "attempts": attempts,
           "tokens": dict(tokens), "tokens_spent_no_cache": dict(spent), "coverage_rule": rule,
           "coverage_rule_met": met is not None, "chosen_S": chosen, "coverage_at_chosen_S": rule[chosen]["share"],
           "models": models}
    sc.write_json_atomic(args.out / "summary.json", res)
    return res


def recheck_option(reference: str, rtree, site, r: dict) -> str | None:
    """Why a stored ok option is not a single edit at its site, or None. Independent of the run's own check:
    the stored code must equal the reference byte for byte outside the site's span, with the stored
    replacement (one line) inside it; it must parse, pass the scope check and differ from the reference."""
    ref, code = reference.encode("utf-8"), r["code"].encode("utf-8")
    tail = ref[site.end:]
    if code[:site.start] != ref[:site.start] or not code.endswith(tail) or len(code) - len(tail) < site.start:
        return "bytes outside the site differ"
    middle = code[site.start:len(code) - len(tail)]
    if middle != r["replacement"].encode("utf-8") or b"\n" in middle or b"\r" in middle:
        return "the span does not hold the stored one-line replacement"
    try:
        mtree = parse(r["code"])
    except (SyntaxError, ValueError):
        return "does not parse"
    if not lm.scope_ok(rtree, mtree, site):
        return "scope"
    import ast
    if ast.dump(mtree, include_attributes=False) == ast.dump(rtree, include_attributes=False):
        return "same program as the reference"
    return None


def recheck(args, cfg) -> dict:
    """G3b (10.19 §10): every ok option re-checked on the stored code; the pilot passes with 0 violations."""
    draft = load_draft(args.draft)
    srcs = sources_for(cfg, args, draft)
    trees = {t: parse(s) for t, s in srcs.items()}
    checked, bad = Counter(), []
    for u in iter_units(args.out):
        t = u["task"]
        if t not in srcs:
            continue
        site = sc.sites_by_id(draft["tasks"][t])[u["site_id"]]
        for a in u.get("attempts", []):
            for i, r in enumerate(a["results"]):
                if r["status"] != "ok":
                    continue
                checked[u["model"]] += 1
                why = recheck_option(srcs[t], trees[t], site, r)
                if why:
                    bad.append({"model": u["model"], "task": t, "site_id": u["site_id"], "arm": u["arm"],
                                "attempt": a["attempt"], "option": i + 1, "why": why})
    res = {"ok_options_checked": dict(checked), "violations": len(bad), "first_violations": bad[:20]}
    sc.write_json_atomic(args.out / "recheck.json", {**res, "all_violations": bad})
    return res


def export(args) -> dict:
    draft = load_draft(args.draft)
    by_task = defaultdict(list)
    for u in iter_units(args.out):
        by_task[u["task"]].append(u)
    n = 0
    path = args.out / "site_records.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for t in sorted(by_task):
            for r in sc.site_fault_records(t, by_task[t], draft["tasks"][t]):
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                n += 1
    return {"records": n, "tasks": len(by_task), "file": str(path)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["render", "run", "summary", "recheck", "export"])
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    ap.add_argument("--draft", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tasks", default="all")
    ap.add_argument("--s", type=int, default=max(sc.S_CHOICES), choices=sc.S_CHOICES, help="primary sites per task")
    ap.add_argument("--llm-config", type=Path)
    ap.add_argument("--model")
    ap.add_argument("--max-concurrent", type=int, default=4)
    ap.add_argument("--max-tokens", type=int, help="default: rq1.max_tokens of the config")
    ap.add_argument("--temperature", type=float, default=0.9,
                    help="fallback only, as the whole-source mutator: a profiled model's own temperature wins")
    ap.add_argument("--ungated", action="store_true")
    ap.add_argument("--token-budget", type=int, help="run: stop starting units once the model's units used this many tokens")
    args = ap.parse_args(argv)
    cfg = ec.load_ext_config(args.config)
    if args.cmd == "render":
        res = render(args, cfg)
    elif args.cmd == "run":
        if not args.llm_config or not args.model:
            raise SystemExit("ERROR: run needs --llm-config and --model")
        from dotenv import load_dotenv
        from meta_real_eval.core.config import Config
        from meta_real_eval.core.provenance import write_run_manifest
        load_dotenv()                                    # gateway credentials (gemma), as run_repair.py
        require_credentials()
        llm_cfg = Config.from_yaml(args.llm_config)
        if args.model not in llm_cfg.model_ids():
            raise SystemExit(f"ERROR: {args.model} is not in {args.llm_config}")
        args.max_tokens = args.max_tokens or cfg.rq1.max_tokens
        write_run_manifest(args.out / "manifests" / args.model, stage="f1-site-mutation", config_path=args.config,
                           seeds={"sites": cfg.extensions.seed},
                           settings={"model": args.model, "s": args.s, "max_tokens": args.max_tokens,
                                     "max_concurrent": args.max_concurrent, "prompt_hashes": lm.prompt_hashes(),
                                     "max_attempts": sc.MAX_ATTEMPTS, "same_seed_redos": sc.SAME_SEED_REDOS,
                                     "redraws": sc.REDRAWS, "token_budget": args.token_budget,
                                     "draft_sha256": sc.sha256(args.draft.read_text(encoding="utf-8"))},
                           argv=sys.argv)
        try:
            res = asyncio.run(run(args, cfg, llm_cfg))
        except RequestRefused as exc:
            print(f"STOP: a request was refused ({exc}). Redoing it cannot help, so the run stopped; units "
                  "already written are kept. Fix the cause, then rerun the same command (10.19 §4).", file=sys.stderr)
            return 5
    elif args.cmd == "summary":
        res = summary(args)
    elif args.cmd == "recheck":
        res = recheck(args, cfg)
    else:
        res = export(args)
    print(json.dumps(res, indent=1)[:4000])
    if args.cmd == "recheck" and res["violations"]:
        print(f"G3b FAILS: {res['violations']} ok option(s) are not a single edit at their site (recheck.json).",
              file=sys.stderr)
        return 1
    if args.cmd == "run" and res.get("not_started_budget"):
        print(f"STOP: token budget {args.token_budget} reached; {res['not_started_budget']} units not started. "
              "Report the spend and ask the author before any further run (10.19 §4).", file=sys.stderr)
        return 3
    if args.cmd == "run" and res.get("no_answer_not_written"):
        print(f"{res['no_answer_not_written']} units got no answer and were not written; rerun the same command "
              "to redo them (10.19 §4).", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
