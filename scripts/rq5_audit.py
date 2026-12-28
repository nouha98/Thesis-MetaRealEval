"""RQ5 blind audit (decisions 10.17 §7; 10.18 log, 2026-12-28): written before any grade was read.

    python scripts/rq5_audit.py sample --out results_tier2_ext/rq5/main --manifest <frozen repair_instances_v1.json>
    # label every item in <out>/audit/labels.csv, looking only at packet.md; then
    python scripts/rq5_audit.py score --out results_tier2_ext/rq5/main

The pool is the distinct submissions of arms A and B on the main tier (all models and runs), graded and not
missing. Restoration passes that are not exact restorations form one stratum, failures the other. Each stratum is
ordered by a keyed hash and its first min(30, N) items are taken; the two samples are then shuffled together by a
second key. packet.md shows, per item, only the task, the fault (reference -> buggy) and the submission (reference ->
submission): never the verdict, the arm, the model, G or D. key.json holds those and is read only by `score`.
"""

from __future__ import annotations

import argparse
import csv
import difflib
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

SEED, TAG, N_PER_STRATUM = 20261112, "rq5", 30
LABELS = ("equivalent", "fault_left", "regression", "oracle_artefact")


def key(*parts) -> int:
    return int(hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest(), 16)


def pool(out: Path, manifest: dict) -> list[dict]:
    """Distinct graded A/B submissions on the main tier, with the units that submitted each one."""
    insts = {i["instance_id"]: i for i in manifest["instances"]}
    items: dict = {}
    for f in sorted((out / "graded").glob("*.json")):
        t = json.loads(f.read_text(encoding="utf-8"))
        for u in t["units"]:
            if u["kind"] != "AB" or insts[u["instance_id"]]["tier"] != "main":
                continue
            for a in ("A", "B"):
                k = u["submissions"].get(a)
                if k is None:
                    continue
                g = t["grades"][k]
                it = items.setdefault(k, {"grade_key": k, "instance_id": u["instance_id"], "task": t["task"],
                                          "restoration": g["restoration"], "exact": g["exact"],
                                          "missing": g["missing"], "units": []})
                it["units"].append({"model": u["model"], "run": u["run"], "arm": a, "file": u["file"]})
    return [i for i in items.values() if not i["missing"]]


def draw(items: list[dict], n: int = N_PER_STRATUM) -> list[dict]:
    strata = {"pass": [i for i in items if i["restoration"] and not i["exact"]],
              "fail": [i for i in items if not i["restoration"]]}
    chosen = []
    for name, xs in strata.items():
        xs = sorted(xs, key=lambda i: key(SEED, TAG, "audit", name, i["grade_key"]))
        chosen += [{**i, "stratum": name, "stratum_size": len(xs)} for i in xs[:min(n, len(xs))]]
    chosen.sort(key=lambda i: key(SEED, TAG, "audit-order", i["grade_key"]))
    for j, i in enumerate(chosen, 1):
        i["item"] = f"Q{j:02d}"
    return chosen


def _diff(a: str, b: str, na: str, nb: str) -> str:
    from meta_real_eval.oracles.fault_groups import normalise_program
    d = difflib.unified_diff(normalise_program(a).splitlines(), normalise_program(b).splitlines(), na, nb, lineterm="", n=3)
    return "\n".join(d) or "(no difference after normalisation)"


def packet(chosen: list[dict], code_of, reference_of, buggy_of) -> str:
    head = ["# RQ5 blind audit", "",
            "Each item is one submitted module. Diffs are of the docstring-free normal form. Label each item in "
            "labels.csv with one of: " + ", ".join(LABELS) + ".", "",
            "- equivalent: behaves as the reference on every input the task allows",
            "- fault_left: the seeded fault, or part of it, is still there",
            "- regression: the fault is repaired, but other behaviour now differs from the reference",
            "- oracle_artefact: differs from the reference only in behaviour the task leaves open", ""]
    body = []
    for i in chosen:
        ref, bug, sub = reference_of(i["task"]), buggy_of(i["instance_id"]), code_of(i)
        body += [f"## {i['item']}  ({i['task']})", "", "Fault (reference -> buggy):", "```diff",
                 _diff(ref, bug, "reference", "buggy"), "```", "", "Submission (reference -> submission):", "```diff",
                 _diff(ref, sub, "reference", "submission"), "```", ""]
    return "\n".join(head + body) + "\n"


def sample(args, cfg) -> dict:
    from run_coupling import mutant_programs
    from meta_real_eval.benchmarks import get_benchmark
    from meta_real_eval.oracles.fault_groups import load_split
    import ext_common as ec
    d = args.out / "audit"
    if (d / "key.json").exists():
        raise SystemExit(f"ERROR: {d / 'key.json'} exists; the sample is drawn once")
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    chosen = draw(pool(args.out, manifest))
    tasks, _ = ec.load_tasks(cfg, ungated=False)
    bench = get_benchmark(cfg)
    groups, _ = load_split(ec.PROTOCOL_DIR / "fault_split_v1.json")
    baseline = Path(cfg.extensions.baseline_scores)
    insts = {i["instance_id"]: i for i in manifest["instances"]}
    buggy = {}
    for lab in sorted({i["task"] for i in chosen}):
        codes = {m["id"]: c for m, c in mutant_programs(lab, tasks[lab], bench, groups, baseline)}
        for i in chosen:
            if i["task"] == lab:
                buggy[i["instance_id"]] = codes[insts[i["instance_id"]]["group_id"]]

    def code_of(i):
        u = json.loads(Path(i["units"][0]["file"]).read_text(encoding="utf-8"))
        return u["submission"][i["units"][0]["arm"]]["code"]
    d.mkdir(exist_ok=True)
    (d / "packet.md").write_text(packet(chosen, code_of, lambda t: tasks[t].reference_code, buggy.get), encoding="utf-8")
    (d / "key.json").write_text(json.dumps({"seed": SEED, "items": chosen}, indent=1), encoding="utf-8")
    with open(d / "labels.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "label", "note"])
        w.writerows([[i["item"], "", ""] for i in chosen])
    return {"items": len(chosen), "by_stratum": dict(Counter(i["stratum"] for i in chosen)),
            "stratum_sizes": {i["stratum"]: i["stratum_size"] for i in chosen}}


def score(out: Path) -> dict:
    d = out / "audit"
    chosen = {i["item"]: i for i in json.loads((d / "key.json").read_text(encoding="utf-8"))["items"]}
    with open(d / "labels.csv", newline="", encoding="utf-8") as fh:
        labels = {r["item"]: r["label"].strip() for r in csv.DictReader(fh)}
    bad = sorted(k for k in chosen if labels.get(k) not in LABELS)
    if bad:
        raise SystemExit(f"ERROR: {len(bad)} item(s) without a valid label, e.g. {bad[:5]}")
    res = {}
    for s in ("pass", "fail"):
        xs = [k for k, i in chosen.items() if i["stratum"] == s]
        c = Counter(labels[k] for k in xs)
        res[s] = {"n": len(xs), "stratum_size": chosen[xs[0]]["stratum_size"] if xs else 0,
                  **{lab: c[lab] for lab in LABELS}}
    (d / "audit_result.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["sample", "score"])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    args = ap.parse_args(argv)
    if args.cmd == "sample":
        if args.manifest is None:
            raise SystemExit("ERROR: sample needs --manifest")
        import ext_common as ec
        res = sample(args, ec.load_ext_config(args.config))
    else:
        res = score(args.out)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
