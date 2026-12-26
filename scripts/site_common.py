"""Shared helpers of the Feature 1 scripts (location-based LLM mutation, protocol 10.19).

A new file on purpose: ``ext_common.py`` is in RQ5's import closure and must not change while
RQ5 runs (plan rev. 3, isolation rule 1). It is only imported here.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Iterable, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ext_common as ec  # noqa: E402  (read-only use)

from meta_real_eval.oracles.fault_groups import normalise_program  # noqa: E402
from meta_real_eval.rq1.mutation_sites import (  # noqa: E402
    Site, coverage, draw_sites, enumerate_sites, operator_point_spans,
)

SEED_TAG = "f1"
S_CHOICES = (6, 9, 12)
N_EXTENSION = 2
N_ENRICHED = 2
MAX_ATTEMPTS = 4          # as the whole-source mutator (rq1.runner.MAX_GENERATE_ATTEMPTS); no fault hints
SAME_SEED_REDOS = 3       # a call without an answer: redone with the same seed at most this often ...
REDRAWS = 1               # ... then with a re-drawn seed this often, then the unit is missing (transport)
DRAFT_FORMAT = 1


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_json(path: Path, default=None):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write_json_atomic(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def task_sites(bench, task, baseline: Path) -> dict:
    """Sites, Stage 0 operator points and coverage of one task's reference."""
    source = bench.mutation_source(task)
    scope = bench.sdl_scope(task)
    sites = enumerate_sites(source, scope)
    operators = read_json(baseline / "stage0" / task.label / "mutants.json", [])
    points = operator_point_spans(source, operators)
    return {"source": source, "sites": sites, "operator_points": points, "coverage": coverage(source, scope, sites)}


def task_draft(label: str, info: dict, seed: int) -> dict:
    """The draft record of one task: every site, and the draws at the largest S (smaller S are prefixes)."""
    d = draw_sites(label, info["sites"], seed=seed, n_primary=max(S_CHOICES), n_extension=N_EXTENSION,
                   n_enriched=N_ENRICHED, operator_points=info["operator_points"])
    return {"source_sha256": sha256(info["source"]), "n_sites": len(info["sites"]),
            "sites": [s.to_json() for s in info["sites"]], "draws": d.to_json(),
            "operator_points": [list(p) for p in info["operator_points"]], "coverage": info["coverage"]}


def drawn_site_ids(rec: dict, s: int = max(S_CHOICES)) -> list[str]:
    """Unique site ids to generate for a task: primary[:s] + extension + enriched, in that order."""
    out, seen = [], set()
    for sid in rec["draws"]["primary"][:s] + rec["draws"]["extension"] + rec["draws"]["enriched"]:
        if sid not in seen:
            seen.add(sid)
            out.append(sid)
    return out


def site_draws(rec: dict, site_id: str) -> list[str]:
    return [d for d in ("primary", "extension", "enriched") if site_id in rec["draws"][d]]


def sites_by_id(rec: dict) -> dict[str, Site]:
    return {d["site_id"]: Site.from_json(d) for d in rec["sites"]}


def request_seed(seed: int, task: str, site_id: str, arm: str, model: str, attempt: int, redraw: int = 0) -> int:
    parts = [str(seed), SEED_TAG, task, site_id, arm, model, str(attempt)] + ([f"redraw{redraw}"] if redraw else [])
    return int(hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest(), 16) % (2 ** 31)


def unit_path(root: Path, model: str, task: str, site_id: str, arm: str) -> Path:
    return root / "units" / model / task / f"{site_id}__{arm}.json"


def record_id(arm: str, model: str, site_id: str, attempt: int, option: int) -> str:
    return f"SITE-{arm}-{model}-{site_id}-a{attempt}-o{option}"


def site_fault_records(task: str, units: Iterable[dict], rec: dict) -> list[dict]:
    """Fault records (``fault_groups.build_groups`` format, source ``llm_site``) of every ok option."""
    out = []
    for u in units:
        if u.get("status") == "missing_transport":          # units written by the first draft of the runner
            continue
        for a in u["attempts"]:
            for j, r in enumerate(a["results"]):
                if r["status"] != "ok":
                    continue
                out.append({"task": task, "record_id": record_id(u["arm"], u["model"], u["site_id"], a["attempt"], j),
                            "source": "llm_site", "arm": u["arm"], "model": u["model"], "site_id": u["site_id"],
                            "kind": u["kind"], "subkind": u["subkind"], "draws": site_draws(rec, u["site_id"]),
                            "attempt": a["attempt"], "option": j, "flags": r.get("flags"),
                            "code": r["code"], "runnable": True})
    return out


def distinct_programs(codes: Iterable[str]) -> int:
    return len({normalise_program(c) for c in codes})


def protocol_tasks(cfg, which: str, tasks: dict) -> list[str]:
    """dev = the 24 development tasks; eval = the 351 evaluation candidates (cohorts_v1)."""
    if which == "dev":
        labels = list(cfg.extensions.development_tasks)
    elif which == "eval":
        labels = list(read_json(ec.PROTOCOL_DIR / "cohorts_v1.json")["evaluation_candidates"])
    else:
        labels = [t.strip() for t in which.split(",") if t.strip()]
    missing = [t for t in labels if t not in tasks]
    if missing:
        raise SystemExit(f"ERROR: unknown tasks {missing[:5]}")
    return labels


def select(rec_tasks: dict, only: Optional[str]) -> list[str]:
    if not only or only == "all":
        return sorted(rec_tasks)
    want = [t.strip() for t in only.split(",") if t.strip()]
    bad = [t for t in want if t not in rec_tasks]
    if bad:
        raise SystemExit(f"ERROR: tasks not in the draft: {bad}")
    return want
