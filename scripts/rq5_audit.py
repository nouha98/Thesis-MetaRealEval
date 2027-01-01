"""RQ5 blind audit (decisions 10.17 §7; 10.18 log, 2026-12-28): written before any grade was read.

    python scripts/rq5_audit.py sample --out results_tier2_ext/rq5/main --manifest <frozen repair_instances_v1.json>
    # AI raters label the sheets (10.18 log, 2026-12-28; doc/extensions/rq5_audit_rating/); then
    python scripts/rq5_audit.py combine --out results_tier2_ext/rq5/main   # agreed labels -> labels.csv, review.md
    # the researcher fills the remaining labels in labels.csv; then
    python scripts/rq5_audit.py score --out results_tier2_ext/rq5/main
    # the same three steps with --set flagged: every distinct flagged restoration pass (10.18 log, 2026-12-28)

The pool is the distinct submissions of arms A and B on the main tier (all models and runs), graded and not
missing. Restoration passes that are not exact restorations form one stratum, failures the other. Each stratum is
ordered by a keyed hash and its first min(30, N) items are taken; the two samples are then shuffled together by a
second key. packet.md shows, per item, only the task, the fault (reference -> buggy) and the submission (reference ->
submission), and the reference module with its docstrings: never the verdict, the arm, the model, G or D.
sheets/sheet_NN.md split the packet into sheets of 10 items, each with only its own reference modules. key.json
holds the hidden fields and is read only by `score`.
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

SEED, TAG, N_PER_STRATUM, SHEET_SIZE = 20261112, "rq5", 30, 10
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
                                          "missing": g["missing"], "gaming": g["gaming"], "units": []})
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


def draw_flagged(items: list[dict]) -> list[dict]:
    """Every distinct restoration pass that is not an exact restoration and carries a gaming flag (§6 "reviewed
    blind"; 10.18 log, 2026-12-28), in keyed order."""
    xs = [i for i in items if i["restoration"] and not i["exact"] and i["gaming"]]
    xs.sort(key=lambda i: key(SEED, TAG, "flagged-order", i["grade_key"]))
    return [{**i, "stratum": "flagged", "stratum_size": len(xs), "item": f"F{j:02d}"} for j, i in enumerate(xs, 1)]


def _diff(a: str, b: str, na: str, nb: str) -> str:
    from meta_real_eval.oracles.fault_groups import normalise_program
    d = difflib.unified_diff(normalise_program(a).splitlines(), normalise_program(b).splitlines(), na, nb, lineterm="", n=3)
    return "\n".join(d) or "(no difference after normalisation)"


def packet(chosen: list[dict], code_of, reference_of, buggy_of) -> str:
    head = ["# RQ5 blind audit", "",
            "Each item is one submitted module. Diffs are of the docstring-free normal form; the reference module of "
            "each item, with its docstrings, is at the end. Label each item with one of: " + ", ".join(LABELS) + ".", "",
            "- equivalent: behaves as the reference on every input the task allows",
            "- fault_left: the seeded fault, or part of it, is still there",
            "- regression: the fault is repaired, but other behaviour now differs from the reference",
            "- oracle_artefact: differs from the reference only in behaviour the task leaves open", ""]
    rid = {t: f"R{j:02d}" for j, t in enumerate(dict.fromkeys(i["task"] for i in chosen), 1)}
    body = []
    for i in chosen:
        ref, bug, sub = reference_of(i["task"]), buggy_of(i["instance_id"]), code_of(i)
        body += [f"## {i['item']}  ({i['task']}, reference module {rid[i['task']]})", "", "Fault (reference -> buggy):",
                 "```diff", _diff(ref, bug, "reference", "buggy"), "```", "", "Submission (reference -> submission):",
                 "```diff", _diff(ref, sub, "reference", "submission"), "```", ""]
    body += ["# Reference modules (with docstrings)", ""]
    for t, r in rid.items():
        body += [f"## {r}  ({t})", "", "```python", reference_of(t).rstrip("\n"), "```", ""]
    return "\n".join(head + body) + "\n"


def set_dir(out: Path, which: str) -> Path:
    return out / "audit" if which == "audit" else out / "audit" / "flagged"


def sample(args, cfg) -> dict:
    from run_coupling import mutant_programs
    from meta_real_eval.benchmarks import get_benchmark
    from meta_real_eval.oracles.fault_groups import load_split
    import ext_common as ec
    d = set_dir(args.out, args.set)
    if (d / "key.json").exists():
        raise SystemExit(f"ERROR: {d / 'key.json'} exists; the sample is drawn once")
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    items = pool(args.out, manifest)
    chosen = draw(items) if args.set == "audit" else draw_flagged(items)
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
    (d / "sheets").mkdir(parents=True, exist_ok=True)
    ref = lambda t: tasks[t].reference_code  # noqa: E731
    (d / "packet.md").write_text(packet(chosen, code_of, ref, buggy.get), encoding="utf-8")
    for j in range(0, len(chosen), SHEET_SIZE):
        (d / "sheets" / f"sheet_{j // SHEET_SIZE + 1:02d}.md").write_text(
            packet(chosen[j:j + SHEET_SIZE], code_of, ref, buggy.get), encoding="utf-8")
    (d / "key.json").write_text(json.dumps({"seed": SEED, "items": chosen}, indent=1), encoding="utf-8")
    with open(d / "labels.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "label", "note"])
        w.writerows([[i["item"], "", ""] for i in chosen])
    return {"items": len(chosen), "by_stratum": dict(Counter(i["stratum"] for i in chosen)),
            "stratum_sizes": {i["stratum"]: i["stratum_size"] for i in chosen},
            "flag_kinds": dict(Counter(f.split(":")[0] for i in chosen for f in i["gaming"])),
            "sha256": {f.relative_to(d).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
                       for f in sorted([d / "packet.md", *(d / "sheets").glob("*.md")])}}


def combine(d: Path) -> dict:
    """rating/proposal_NN.json (proposer) and the challenger's answers to sheet NN: rating/challenge_NN.json and any
    repeat run rating/run*/challenge_NN.json (10.18 log, 2027-01-01). A label goes into labels.csv only if every
    answer agrees with it and the proposer did not mark it unsure; every other item stays empty for the researcher
    (review.md)."""
    with open(d / "labels.csv", newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if any(r["label"].strip() for r in rows):
        raise SystemExit(f"ERROR: {d / 'labels.csv'} already holds labels")
    prop, chal = {}, {}
    for f in sorted((d / "rating").glob("proposal_*.json")):
        prop.update({x["item"]: x for x in json.loads(f.read_text(encoding="utf-8"))})
        name = f.name.replace("proposal_", "challenge_")
        answers = [g for g in [f.with_name(name), *sorted((d / "rating").glob(f"run*/{name}"))] if g.is_file()]
        if not answers:
            raise SystemExit(f"ERROR: no challenger answer for {f.name}")
        for g in answers:
            for x in json.loads(g.read_text(encoding="utf-8")):
                chal.setdefault(x["item"], []).append({**x, "file": g.relative_to(d).as_posix()})
    items = [r["item"] for r in rows]
    valid = lambda c: c.get("agree") in (True, False, "flag") and (c["agree"] is not False or c.get("label") in LABELS)  # noqa: E731
    bad = ([k for k in items if k not in prop or prop[k].get("label") not in LABELS or not chal.get(k)
            or not all(valid(c) for c in chal[k])] + sorted(set(prop) - set(items)))
    if bad:
        raise SystemExit(f"ERROR: {len(bad)} item(s) missing or invalid in the rating files, e.g. {bad[:5]}")
    review = ["# RQ5 audit: items for the researcher", "",
              "Decide each item from its sheet and the reasons; write the label into labels.csv.", ""]
    for r in rows:
        p, cs = prop[r["item"]], chal[r["item"]]
        if all(c["agree"] is True for c in cs) and not p.get("unsure"):
            r["label"], r["note"] = p["label"], "agreed"
        else:
            r["label"], r["note"] = "", f"proposer {p['label']}; challenger " + ", ".join(
                str(c.get("label") or c["agree"]) for c in cs)
            review += [f"## {r['item']}", "", f"- proposer{' (unsure)' if p.get('unsure') else ''}: **{p['label']}**: "
                       f"{p.get('reason', '')}"]
            review += [f"- challenger ({c['file']}): **{'agrees' if c['agree'] is True else c.get('label') or 'flag'}**: "
                       f"{c.get('reason', '')}" for c in cs]
            review.append("")
    with open(d / "labels.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["item", "label", "note"])
        w.writeheader()
        w.writerows(rows)
    (d / "review.md").write_text("\n".join(review) + "\n", encoding="utf-8")
    verdict = lambda c: (c["agree"], c.get("label") or "") if c["agree"] is False else (c["agree"], "")  # noqa: E731
    return {"items": len(items), "answers_per_item": dict(Counter(len(chal[k]) for k in items)),
            "agreed_by_all": sum(all(c["agree"] is True for c in chal[k]) for k in items),
            "disagreed_by_any": sum(any(c["agree"] is False for c in chal[k]) for k in items),
            "flagged_only": sum(any(c["agree"] == "flag" for c in chal[k]) and not any(c["agree"] is False for c in chal[k])
                                for k in items),
            "answers_differ": sorted(k for k in items if len({verdict(c) for c in chal[k]}) > 1),
            "unsure": sum(bool(prop[k].get("unsure")) for k in items),
            "to_researcher": len(items) - sum(bool(r["label"]) for r in rows),
            "proposer_labels": dict(Counter(prop[k]["label"] for k in items))}


def score(d: Path) -> dict:
    chosen = {i["item"]: i for i in json.loads((d / "key.json").read_text(encoding="utf-8"))["items"]}
    with open(d / "labels.csv", newline="", encoding="utf-8") as fh:
        labels = {r["item"]: r["label"].strip() for r in csv.DictReader(fh)}
    bad = sorted(k for k in chosen if labels.get(k) not in LABELS)
    if bad:
        raise SystemExit(f"ERROR: {len(bad)} item(s) without a valid label, e.g. {bad[:5]}")
    res = {}
    for s in [s for s in ("pass", "fail", "flagged") if any(i["stratum"] == s for i in chosen.values())]:
        xs = [k for k, i in chosen.items() if i["stratum"] == s]
        c = Counter(labels[k] for k in xs)
        res[s] = {"n": len(xs), "stratum_size": chosen[xs[0]]["stratum_size"] if xs else 0,
                  **{lab: c[lab] for lab in LABELS}}
    main_key = d.parent / "key.json"
    if d.name == "flagged" and main_key.is_file():                  # items drawn in both sets: compare the labels
        with open(d.parent / "labels.csv", newline="", encoding="utf-8") as fh:
            main_labels = {r["item"]: r["label"].strip() for r in csv.DictReader(fh)}
        by_key = {i["grade_key"]: i for i in json.loads(main_key.read_text(encoding="utf-8"))["items"]}
        res["also_in_audit_sample"] = [{"flagged": k, "audit": by_key[i["grade_key"]]["item"], "label_flagged": labels[k],
                                        "label_audit": main_labels.get(by_key[i["grade_key"]]["item"])}
                                       for k, i in sorted(chosen.items()) if i["grade_key"] in by_key]
    (d / "audit_result.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["sample", "combine", "score"])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--set", choices=["audit", "flagged"], default="audit",
                    help="audit: the keyed sample; flagged: every distinct flagged restoration pass")
    ap.add_argument("--config", type=Path, default=Path("config/tier2_extensions.yaml"))
    args = ap.parse_args(argv)
    if args.cmd == "sample":
        if args.manifest is None:
            raise SystemExit("ERROR: sample needs --manifest")
        import ext_common as ec
        res = sample(args, ec.load_ext_config(args.config))
    elif args.cmd == "combine":
        res = combine(set_dir(args.out, args.set))
    else:
        res = score(set_dir(args.out, args.set))
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
