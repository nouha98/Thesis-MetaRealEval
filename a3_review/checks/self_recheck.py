"""Blind self re-check of the A3 review verdicts (decisions 10.12, R6): intra-rater consistency, not inter-rater.

    python a3_review/checks/self_recheck.py draw    # writes a3_review/recheck/{sheet.md, answers.csv, key_DO_NOT_OPEN.csv}
    python a3_review/checks/self_recheck.py score   # after answers.csv is filled in (not before 2026-12-16)

20 items, seed 20261209: 8 primary programs (of the 48 distinct ones), 6 validity tests, 6 detection groups.
The sheet holds the original review sections (skeleton, test, program or diff) without any verdict.
"""
import csv
import random
import re
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "recheck"
SEED, STRATA = 20261209, {"primary": 8, "validity": 6, "detection": 6}
SOURCES = {"primary": [("v1/sheet.md", "v1/items.csv"), ("v2/sheet.md", "v2/items.csv")],
           "validity": [("validity/sheet.md", "validity/items.csv")],
           "detection": [("detection/sheet.md", "detection/items.csv")]}


def sections(sheet: Path) -> dict:
    parts = re.split(r"^## ((?:V\d|T\d|D)-\d+):", sheet.read_text(encoding="utf-8"), flags=re.M)
    return {parts[i]: parts[i + 1].rstrip() for i in range(1, len(parts), 2)}


def draw():
    if (OUT / "answers.csv").is_file():
        sys.exit("ERROR: recheck/answers.csv exists; the draw is never repeated")
    rng = random.Random(SEED)
    picked = []
    for stratum, srcs in SOURCES.items():
        pool, seen = [], set()
        for sheet, items in srcs:
            sec = sections(BASE / sheet)
            for r in csv.DictReader((BASE / items).open(encoding="utf-8")):
                unit = r.get("program") or r["id"]          # a program drawn in both samples counts once
                if unit not in seen:
                    seen.add(unit)
                    pool.append((stratum, r["id"], r["verdict"], sec[r["id"]]))
        picked += rng.sample(sorted(pool, key=lambda x: x[1]), STRATA[stratum])
    rng.shuffle(picked)
    OUT.mkdir(exist_ok=True)
    L = ["# A3 blind self re-check (decisions 10.12, R6)", "",
         "Judge each item against the skeleton only, without opening any earlier sheet, items.csv or reasons file.",
         "Not before 2026-12-16. Write the verdict in `answers.csv` with the words given on the item's verdict line.", ""]
    for i, (_, _, _, text) in enumerate(picked, 1):
        body = re.sub(r"^[^\n]*\n", "", text, count=1)        # drop the original heading (it names the source item)
        L += [f"## R-{i}", "", body.strip(), ""]
    (OUT / "sheet.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    with (OUT / "answers.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "verdict"])
        w.writerows([[f"R-{i}", ""] for i in range(1, len(picked) + 1)])
    with (OUT / "key_DO_NOT_OPEN.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "stratum", "source_id", "adopted_verdict"])
        w.writerows([[f"R-{i}", s, sid, v] for i, (s, sid, v, _) in enumerate(picked, 1)])
    print(f"{len(picked)} items -> {OUT}")


def score():
    key = {r["id"]: r for r in csv.DictReader((OUT / "key_DO_NOT_OPEN.csv").open(encoding="utf-8"))}
    ans = {r["id"]: r["verdict"].strip() for r in csv.DictReader((OUT / "answers.csv").open(encoding="utf-8"))}
    if any(not v for v in ans.values()):
        sys.exit("ERROR: answers.csv has empty verdicts")
    pairs = [(key[i]["adopted_verdict"], ans[i], key[i]["stratum"]) for i in key]
    agree = sum(a == b for a, b, _ in pairs)
    n = len(pairs)
    pa, pb = Counter(a for a, _, _ in pairs), Counter(b for _, b, _ in pairs)
    pe = sum(pa[c] * pb[c] for c in set(pa) | set(pb)) / n ** 2
    kappa = (agree / n - pe) / (1 - pe) if pe < 1 else None
    print({"items": n, "agreement": agree / n, "cohen_kappa": kappa,
           "by_stratum": {s: f"{sum(a == b for a, b, t in pairs if t == s)}/{sum(t == s for *_, t in pairs)}"
                          for s in STRATA},
           "disagreements": [(i, key[i]["source_id"], key[i]["adopted_verdict"], ans[i])
                             for i in key if key[i]["adopted_verdict"] != ans[i]]})


if __name__ == "__main__":
    {"draw": draw, "score": score}[sys.argv[1]]()
