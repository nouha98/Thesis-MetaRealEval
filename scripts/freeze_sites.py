"""Feature 1 (protocol 10.19): enumerate and draw the mutation sites, read-only.

    # draft for the development pilot / the evaluation tasks
    python scripts/freeze_sites.py draw --config config/tier2_extensions.yaml --tasks dev \
        --out results_tier2_ext/sites/draft_dev.json [--ungated]
    # G3a: the same draft under Python 3.11 (freia) and 3.12 (laptop) must be identical
    python scripts/freeze_sites.py compare a.json b.json

Writes one JSON with, per task: the reference's sha256, every eligible site (span, kind,
original text, anchor), the draws at the largest S (primary sites in keyed order, so S = 6 and
9 are prefixes), the Stage 0 operator points used by the enriched draw, and the coverage
diagnostics. Nothing is generated or executed. The evaluation draft becomes the frozen
``config/extensions_protocol/sites_v1.json`` only at the freeze entry of 10.19.
"""

from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_common as sc  # noqa: E402
from site_common import ec  # noqa: E402

from meta_real_eval.benchmarks import get_benchmark  # noqa: E402
from meta_real_eval.core.provenance import write_run_manifest  # noqa: E402
from meta_real_eval.rq1 import location_mutator as lm  # noqa: E402
from meta_real_eval.rq1.mutation_sites import FORMAT as SITES_FORMAT, check_spans, splice  # noqa: E402


def summarise(tasks: dict) -> dict:
    kinds, prim = Counter(), Counter()
    agg = Counter()
    n_llm = []
    for rec in tasks.values():
        by_id = {s["site_id"]: s for s in rec["sites"]}
        kinds.update(s["kind"] for s in rec["sites"])
        prim.update(by_id[i]["kind"] for i in rec["draws"]["primary"][:min(sc.S_CHOICES)])
        n_llm.append(sum(s["kind"] != "py_expr" for s in rec["sites"]))
        c = rec["coverage"]
        agg["statements"] += c["statements"]
        agg["operator_points"] += c["operator_points"]
        for k in ("llmorpheus", "with_py_expr"):
            agg[f"{k}_statements"] += c[k]["statements_covered"]
            agg[f"{k}_operator_points"] += c[k]["operator_points_covered"]
    share = lambda a, b: round(a / b, 4) if b else None  # noqa: E731
    return {
        "tasks": len(tasks), "sites_by_kind": dict(kinds), "primary_kind_mix_at_S6": dict(prim),
        "llmorpheus_sites_per_task_median": st.median(n_llm) if n_llm else None,
        "tasks_without_llmorpheus_site": sum(n == 0 for n in n_llm),
        "tasks_with_fewer_than": {s: sum(n < s for n in n_llm) for s in sc.S_CHOICES},
        "tasks_without_py_expr_or_llmorpheus_site": sum(r["n_sites"] == 0 for r in tasks.values()),
        "statement_coverage": {k: share(agg[f"{k}_statements"], agg["statements"]) for k in ("llmorpheus", "with_py_expr")},
        "operator_point_coverage": {k: share(agg[f"{k}_operator_points"], agg["operator_points"])
                                    for k in ("llmorpheus", "with_py_expr")},
        "enriched_tasks": sum(bool(r["draws"]["enriched"]) for r in tasks.values()),
    }


def draw(args) -> int:
    cfg = ec.load_ext_config(args.config)
    tasks, gated = ec.load_tasks(cfg, args.ungated)
    bench = get_benchmark(cfg)
    baseline = Path(cfg.extensions.baseline_scores)
    labels = sc.protocol_tasks(cfg, args.tasks, tasks)
    out, problems = {}, []
    for label in labels:
        info = sc.task_sites(bench, tasks[label], baseline)
        p = check_spans(info["source"], info["sites"])
        p += [f"{s.site_id}: splice is not the identity" for s in info["sites"] if splice(info["source"], s, s.original) != info["source"]]
        problems += [f"{label}: {x}" for x in p]
        out[label] = sc.task_draft(label, info, cfg.extensions.seed)
    if problems:
        print("\n".join(problems[:20]), file=sys.stderr)
        raise SystemExit(f"ERROR: {len(problems)} span problem(s); nothing written")
    doc = {"format": sc.DRAFT_FORMAT, "sites_format": SITES_FORMAT, "protocol": "10.19", "which": args.tasks,
           "seed": cfg.extensions.seed, "s_choices": list(sc.S_CHOICES), "n_extension": sc.N_EXTENSION,
           "n_enriched": sc.N_ENRICHED, "prompt_hashes": lm.prompt_hashes(), "gated": gated,
           "python": sys.version.split()[0], "summary": summarise(out), "tasks": out}
    sc.write_json_atomic(args.out, doc)
    write_run_manifest(args.out.parent / f"{args.out.stem}_manifest", stage="f1-freeze-sites", config_path=args.config,
                       seeds={"sites": cfg.extensions.seed}, settings={"which": args.tasks, "gated": gated},
                       argv=sys.argv)
    print(json.dumps(doc["summary"], indent=1))
    print(f"wrote {args.out} ({len(out)} tasks{'' if gated else ', NON-AUTHORITATIVE: no gate manifest'})")
    return 0


def compare(args) -> int:
    a, b = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (args.a, args.b))
    diffs = []
    if set(a["tasks"]) != set(b["tasks"]):
        diffs.append(f"task sets differ: {sorted(set(a['tasks']) ^ set(b['tasks']))[:5]}")
    for t in sorted(set(a["tasks"]) & set(b["tasks"])):
        ra, rb = a["tasks"][t], b["tasks"][t]
        for key in ("source_sha256", "sites", "draws", "operator_points", "coverage"):
            if ra[key] != rb[key]:
                diffs.append(f"{t}: {key} differs")
    print(f"python {a.get('python')} vs {b.get('python')}: {len(diffs)} difference(s)")
    for d in diffs[:20]:
        print(" ", d)
    return 1 if diffs else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draw")
    d.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    d.add_argument("--tasks", required=True, help="dev | eval | comma-separated labels")
    d.add_argument("--out", type=Path, required=True)
    d.add_argument("--ungated", action="store_true", help="local run without the gate manifest (non-authoritative)")
    c = sub.add_parser("compare")
    c.add_argument("a", type=Path)
    c.add_argument("b", type=Path)
    args = ap.parse_args(argv)
    return draw(args) if args.cmd == "draw" else compare(args)


if __name__ == "__main__":
    sys.exit(main())
