"""Category shares of the qualitative coupling review (protocol 9.5 analysis; read-only).

    python scripts/coupling_review_shares.py --dir results_tier2_ext/coupling/full/qualitative \
        [--labels classification_final.csv] [--column final] [--second 15] [--out shares.json]

Joins the labels (by case number) with the identity and design weights written by
coupling_review_sheet.py (classification.csv / sample.json) and reports per frozen category:
(a) the unweighted share of the 50 cases and (b) the share re-weighted to the 98-class population
with the design weights, each with a 95% task-cluster bootstrap interval (tasks resampled with
replacement). Also: counts by model stratum, number of tasks per category, and per category the
median pc of the nearest operator and the nearest LLM mutant and how many cases share no failing test
with any mutant of a source (descriptive and unequalised: operators have more goals). Labels are joined
on the case number, or on (task, class_id) when the labels file has those columns (a revised file from
coupling_operator_reach.py). ``--second N`` writes a blind sheet for a second rater: N cases in a fixed
hash order (sha256("second" | case)), taken from the unlabelled sheet.md.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

CATEGORIES = ("reference-specific / not a real fault", "no applicable operator", "missing operator",
              "weak operator", "unclear")
ALIASES = {"reference-specific": CATEGORIES[0]}
B, SEED = 2000, 20261122


def norm(label: str) -> str:
    lab = ALIASES.get(label.strip().lower(), label.strip().lower())
    if lab not in CATEGORIES:
        raise SystemExit(f"unknown category {label!r}; expected one of {CATEGORIES}")
    return lab


def shares(cases: list[dict]) -> dict:
    n, wsum = len(cases), sum(c["weight"] for c in cases)
    return {cat: (sum(c["cat"] == cat for c in cases) / n,
                  sum(c["weight"] for c in cases if c["cat"] == cat) / wsum) for cat in CATEGORIES}


def cluster_ci(cases: list[dict]) -> dict:
    by_task = defaultdict(list)
    for c in cases:
        by_task[c["task"]].append(c)
    tasks, rng = sorted(by_task), random.Random(SEED)
    draws = [shares([c for t in rng.choices(tasks, k=len(tasks)) for c in by_task[t]]) for _ in range(B)]
    out = {}
    for cat in CATEGORIES:
        ci = []
        for i in (0, 1):
            v = sorted(d[cat][i] for d in draws)
            ci.append((v[int(0.025 * B)], v[int(0.975 * B) - 1]))
        out[cat] = ci
    return out


def second_sheet(folder: Path, cases: list[dict], n: int) -> list[int]:
    picked = sorted(c["case"] for c in cases)
    picked = sorted(picked, key=lambda k: hashlib.sha256(f"second|{k}".encode()).hexdigest())[:n]
    evidence = folder / "review_evidence.md"          # one pool for every program shown (protocol 9.10)
    if evidence.exists():
        head, *tasks = re.split(r"(?m)^(?=## )", evidence.read_text(encoding="utf-8"))
        out = [head]
        for t in tasks:
            top, *blocks = re.split(r"(?m)^(?=### Case \d+)", t)
            keep = [b for b in blocks if int(re.match(r"### Case (\d+)", b).group(1)) in picked]
            out += [top, *keep] if keep else []
        text = "".join(out)
    else:
        head, *blocks = re.split(r"(?m)^(?=## Case \d+:)", (folder / "sheet.md").read_text(encoding="utf-8"))
        keep = [b for b in blocks if int(re.match(r"## Case (\d+):", b).group(1)) in picked]
        text = re.split(r"\d+ of \d+ uncoupled", head)[0] + head[head.index("**Guide"):] + "".join(keep)
    (folder / "second_rater.md").write_text(text, encoding="utf-8")
    with open(folder / "second_rater.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case", "category", "note"])
        w.writerows([k, "", ""] for k in sorted(picked))
    return sorted(picked)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", type=Path, default=Path("results_tier2_ext/coupling/full/qualitative"))
    ap.add_argument("--labels", default="classification_final.csv")
    ap.add_argument("--column", default="final")
    ap.add_argument("--second", type=int, default=0)
    ap.add_argument("--out", default="shares.json", help="output file, relative to --dir")
    args = ap.parse_args()

    ident = {int(r["case"]): r for r in csv.DictReader(open(args.dir / "classification.csv", encoding="utf-8"))}
    sample = {c["case"]: c for c in json.loads((args.dir / "sample.json").read_text(encoding="utf-8"))}
    rows = list(csv.DictReader(open(args.dir / args.labels, encoding="utf-8-sig")))
    if rows and {"task", "class_id"} <= set(rows[0]):          # joined on the class, not the case number
        case_of = {(s["task"], s["class_id"]): k for k, s in sample.items()}
        labels = {case_of[(r["task"], r["class_id"])]: r for r in rows if (r["task"], r["class_id"]) in case_of}
    else:
        labels = {int(r["case"]): r for r in rows}
    if set(labels) != set(ident) or set(ident) != set(sample):
        raise SystemExit(f"case sets differ: labels {len(labels)}, sheet {len(ident)}, sample {len(sample)}")
    pending = sorted(k for k, r in labels.items() if not r[args.column].strip())
    if pending:
        raise SystemExit(f"no label yet in column {args.column!r} for cases {pending}")
    cases = []
    for k, r in sorted(ident.items()):
        s = sample[k]
        if (r["task"], r["class_id"]) != (s["task"], s["class_id"]):
            raise SystemExit(f"case {k}: classification.csv and sample.json disagree")
        cases.append({"case": k, "task": r["task"], "stratum": r["stratum"], "weight": float(r["weight"]),
                      "cat": norm(labels[k][args.column]), "op_pc": s["nearest"]["operator"]["pc"],
                      "llm_pc": s["nearest"]["llm_whole"]["pc"]})

    est, ci = shares(cases), cluster_ci(cases)
    n_tasks = len({c["task"] for c in cases})
    print(f"{len(cases)} cases, {n_tasks} tasks; labels {args.labels}:{args.column}; "
          f"95% task-cluster bootstrap, B = {B}\n")
    print("| category | n | tasks | unweighted | re-weighted to the population | median nearest pc: operator / LLM "
          "| no shared failing test: operator / LLM |")
    print("|---|---|---|---|---|---|---|")

    def nearest(sub):
        med = {s: statistics.median(c[s] for c in sub) if sub else None for s in ("op_pc", "llm_pc")}
        zero = {s: sum(c[s] == 0 for c in sub) for s in ("op_pc", "llm_pc")}
        txt = " / ".join("-" if med[s] is None else f"{med[s]:.3f}" for s in ("op_pc", "llm_pc"))
        return med, zero, txt, f"{zero['op_pc']} / {zero['llm_pc']}"

    result = {}
    for cat in CATEGORIES:
        sub = [c for c in cases if c["cat"] == cat]
        (u, w), ((ul, uh), (wl, wh)) = est[cat], ci[cat]
        med, zero, txt, ztxt = nearest(sub)
        print(f"| {cat} | {len(sub)} | {len({c['task'] for c in sub})} | {u:.2f} [{ul:.2f}, {uh:.2f}] "
              f"| {w:.2f} [{wl:.2f}, {wh:.2f}] | {txt} | {ztxt} |")
        result[cat] = {"n": len(sub), "tasks": sorted({c["task"] for c in sub}),
                       "unweighted": u, "unweighted_ci": [ul, uh], "weighted": w, "weighted_ci": [wl, wh],
                       "median_nearest_operator_pc": med["op_pc"], "median_nearest_llm_pc": med["llm_pc"],
                       "no_shared_test": {"operator": zero["op_pc"], "llm_whole": zero["llm_pc"]}}
    med, zero, txt, ztxt = nearest(cases)
    print(f"| all | {len(cases)} | {n_tasks} | | | {txt} | {ztxt} |")
    result["all"] = {"n": len(cases), "median_nearest_operator_pc": med["op_pc"], "median_nearest_llm_pc": med["llm_pc"],
                     "no_shared_test": {"operator": zero["op_pc"], "llm_whole": zero["llm_pc"]}}
    strata = sorted({c["stratum"] for c in cases})
    by_stratum = {s: dict(Counter(c["cat"] for c in cases if c["stratum"] == s)) for s in strata}
    print("\nby model stratum:", json.dumps(by_stratum, indent=1))
    out = {"labels": f"{args.labels}:{args.column}", "n_cases": len(cases), "n_tasks": n_tasks,
           "bootstrap": {"B": B, "seed": SEED, "unit": "task"}, "categories": result, "by_stratum": by_stratum}
    if args.second:
        out["second_rater_cases"] = second_sheet(args.dir, cases, args.second)
        print(f"\nsecond rater: {out['second_rater_cases']} -> second_rater.md / second_rater.csv")
    (args.dir / args.out).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"\nwrote {args.dir / args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
