"""Feature 1 (protocol 10.19 §4): expected cost of the development pilot, read-only, no model call.

    python scripts/f1_pilot_cost.py --draft results_tier2_ext/sites/draft_dev.json \
        --rq1-generate results/results_tier2_runs/full_v4/combined/rq1/generate --out results_tier2_ext/sites/pilot_cost.json

Per model, from the stored RQ1 whole-source mutation calls (attempt 1 of every task): tokens per
prompt character (prompt tokens / prompt characters) and thinking tokens per completion
(completion tokens per completion minus the answer's tokens). Per development unit (S = 12 plus
the extension and enriched draws, both arms), the rendered prompt's characters. Tokens per call =
prompt tokens + mean thinking tokens + an answer of ``ANSWER_TOKENS``.

Attempts per unit: 1 (no retry), the expectation (1 − f⁴)/(1 − f) when a share f of attempts has
no ok option (f is an assumption until the pilot measures it), and 4 (every retry used: the bound).
After the gemma pilot, ``--attempts`` adds a row at the measured attempts per unit (the updated
forecast of 10.19 §4; yield only, no kill rate). GPU-hours = tokens / measured tokens per GPU-hour + a server-start allowance per job. The defaults
are RQ5 replicate 1 on freia (10.18): qwen38 5.04M tokens in 8.84 GPU-hours on 2 A100 at client
limit 8; qwen36 4.09M tokens in 1.89 GPU-hours at client limit 16. Thinking on a placeholder
prompt may be shorter or longer than on a whole class; the pilot measures it.
"""

from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_common as sc  # noqa: E402
from site_common import ec  # noqa: E402

from meta_real_eval.rq1 import location_mutator as lm  # noqa: E402

ANSWER_TOKENS = 300                  # three one-line options with a sentence each, and "DONE."
TOKENS_PER_GPU_HOUR = {"qwen38-27b": 5.04e6 / 8.84, "qwen36-35b": 4.09e6 / 1.89}   # RQ5 replicate 1 (10.18)
START_GPU_HOURS = 0.5                # per vLLM job: server start and model load, conservative
RETRY_SHARES = (0.0, 0.25, 0.5)
MAX_ATTEMPTS = sc.MAX_ATTEMPTS


def attempts_per_unit(f: float, max_attempts: int = MAX_ATTEMPTS) -> float:
    """Expected attempts when each attempt independently has no ok option with probability f."""
    return sum(f ** k for k in range(max_attempts))


def model_profile(gen: Path, tasks: dict, system_prompt: str, user_prefix: str) -> dict:
    """{model: {"tokens_per_char", "thinking_mean", "thinking_median", "tasks"}} from RQ1 attempt-1 calls."""
    rows: dict = {}
    for d in sorted(gen.iterdir()):
        meta = d / "generation_meta.json"
        if not meta.is_file() or d.name not in tasks:
            continue
        pchars = len(system_prompt) + len(user_prefix + tasks[d.name].reference_code)
        for model, rec in json.loads(meta.read_text(encoding="utf-8")).items():
            if not isinstance(rec, dict) or not rec.get("attempts"):
                continue
            req = rec["attempts"][0].get("request") or {}
            u = req.get("usage") or {}
            n = (req.get("effective_request") or {}).get("n") or 1
            if not u.get("prompt_tokens") or not u.get("completion_tokens"):
                continue
            answer_chars = [c.get("answer_chars") or 0 for c in req.get("choices") or []]
            rows.setdefault(model, []).append((u["prompt_tokens"] / pchars, u["completion_tokens"] / n,
                                               st.mean(answer_chars) if answer_chars else 0.0))
    out = {}
    for model, rs in rows.items():
        ratio = st.median(r for r, _, _ in rs)
        think = [max(c - a * ratio, 0.0) for _, c, a in rs]
        out[model] = {"tasks": len(rs), "tokens_per_char": ratio, "thinking_mean": st.mean(think),
                      "thinking_median": st.median(think)}
    return out


def estimate(prompt_chars: list, profile: dict, tokens_per_gpu_hour: dict = TOKENS_PER_GPU_HOUR,
             start: float = START_GPU_HOURS, shares=RETRY_SHARES, attempts=None) -> dict:
    out = {}
    for model, p in profile.items():
        per_call = st.mean(prompt_chars) * p["tokens_per_char"] + p["thinking_mean"] + ANSWER_TOKENS
        rows = {}
        grid = [(f"f={f}", attempts_per_unit(f)) for f in shares] + [("bound (4 attempts)", float(MAX_ATTEMPTS))]
        if attempts is not None:
            grid.append((f"measured ({attempts} attempts)", float(attempts)))
        for label, k in grid:
            tok = len(prompt_chars) * per_call * k
            row = {"attempts_per_unit": round(k, 3), "tokens": round(tok)}
            if model in tokens_per_gpu_hour:
                row["gpu_hours"] = round(tok / tokens_per_gpu_hour[model] + start, 2)
            rows[label] = row
        out[model] = {"tokens_per_call": round(per_call), **rows}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    ap.add_argument("--draft", type=Path, required=True)
    ap.add_argument("--rq1-generate", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--s", type=int, default=max(sc.S_CHOICES))
    ap.add_argument("--ungated", action="store_true")
    ap.add_argument("--attempts", type=float, help="measured attempts per unit (after the gemma pilot)")
    args = ap.parse_args(argv)
    from meta_real_eval.benchmarks import get_benchmark
    from meta_real_eval.benchmarks.realclasseval import _LLM_MUTATION_SYSTEM_PROMPT
    cfg = ec.load_ext_config(args.config)
    tasks, _ = ec.load_tasks(cfg, args.ungated)
    bench = get_benchmark(cfg)
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    chars = []
    for t, rec in draft["tasks"].items():
        sites, src = sc.sites_by_id(rec), bench.mutation_source(tasks[t])
        for sid in sc.drawn_site_ids(rec, args.s):
            for arm in lm.ARMS:
                chars.append(sum(len(m["content"]) for m in lm.messages(src, sites[sid], arm)))
    profile = model_profile(args.rq1_generate, tasks, _LLM_MUTATION_SYSTEM_PROMPT,
                            "Introduce one subtle semantic fault into this class:\n\n")
    res = {"units_per_model": len(chars), "tasks": len(draft["tasks"]), "s": args.s,
           "prompt_chars_mean": round(st.mean(chars)), "profile": profile,
           "estimate": estimate(chars, profile, attempts=args.attempts),
           "answer_tokens": ANSWER_TOKENS, "start_gpu_hours_per_job": START_GPU_HOURS,
           "tokens_per_gpu_hour": TOKENS_PER_GPU_HOUR}
    sc.write_json_atomic(args.out, res)
    print(f"{res['units_per_model']} units per model ({res['tasks']} tasks, S = {args.s}), prompt chars mean {res['prompt_chars_mean']}")
    for model, e in res["estimate"].items():
        p = profile[model]
        cells = "; ".join(f"{k}: {v['tokens'] / 1e6:.2f}M" + (f" = {v['gpu_hours']} GPU-h" if "gpu_hours" in v else "")
                          for k, v in e.items() if k != "tokens_per_call")
        print(f"{model}: {p['tokens_per_char']:.3f} tok/char, thinking mean {p['thinking_mean']:.0f}, "
              f"{e['tokens_per_call']} tok/call | {cells}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
