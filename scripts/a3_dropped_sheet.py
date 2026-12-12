"""Review sheet for the A3 tests that rule F drops and that were never reviewed (decisions 10.15, part A; read-only).

    python scripts/a3_dropped_sheet.py --config config/tier2_extensions.yaml

Rule F with the full pool (10.13) drops 24 (v1) and 12 (v2) A3 tests; 4 and 3 of them are among the 143 reviewed
tests of 10.11. The other 20 and 9 go on one sheet. Per test: the skeleton, the test, and the pool programs that fail
it (models, completions, outcome; the code of at most three, most completions first). Held-out detection is not shown,
so a verdict cannot lean on whether the test catches faults. Writes a3_review/dropped/{sheet.md, items.csv}; an
items.csv that already holds verdicts is never overwritten.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_differential_admission as da  # noqa: E402
import analyze_a3 as aa  # noqa: E402
import ext_common as ec  # noqa: E402

# 10.13 full pool: tests dropped, and how many of them are among the reviewed tests; 10.15: the rest
EXPECTED = {"v1": {"dropped": 24, "reviewed": 4, "unreviewed": 20},
            "v2": {"dropped": 12, "reviewed": 3, "unreviewed": 9}}
SHOWN = 3
FIELDS = ["id", "version", "task", "test", "model", "verdict"]


def reviewed_tests(validity: list[dict], version: str) -> set:
    """(task, test name) of the 143 reviewed tests of one version (10.11 secondary b)."""
    return {(it["target"].split("/")[0], it["test"]) for it in validity if it["version"] == version}


def failing_programs(failures: dict, pa2: dict, test: tuple) -> list:
    """Pool programs (all programs passing P and A2) that fail the test: most completions first, then by id."""
    task, name = test
    keys = [k for k, f in failures.items() if k[0] == task and name in f]
    return sorted(keys, key=lambda k: (-len(pa2[k]["members"]), k[1]))


def models_of(block: dict) -> list[str]:
    return sorted({m["model"] for m in block["members"]})


def test_block(iid: str, test: tuple, info: dict, skeleton: str, failures: dict, pa2: dict, grading: dict,
               shown: int = SHOWN) -> list[str]:
    """Sheet lines for one dropped test."""
    task, name = test
    progs = failing_programs(failures, pa2, test)
    on_task = sum(k[0] == task for k in pa2)
    outcomes = Counter(failures[k][name] for k in progs)
    L = [f"## {iid}: {task} (`{name}`, written by {info['model']})", "",
         "<details><summary>skeleton</summary>", "", "```python", skeleton.strip(), "```", "", "</details>", "",
         "```python", info["code"].strip(), "```", "",
         f"Fails on {len(progs)} of the {on_task} pool programs of this task "
         f"({sum(len(pa2[k]['members']) for k in progs)} completions; models: "
         f"{', '.join(sorted({m for k in progs for m in models_of(pa2[k])}))}). "
         f"Outcomes: {', '.join(f'{o} {n}' for o, n in sorted(outcomes.items()))}.", ""]
    for i, k in enumerate(progs[:shown], 1):
        code = (grading.get(k) or {}).get("code")
        if not code:
            raise SystemExit(f"ERROR: {k[0]}/{k[1]} fails {name} but its A3 grading row has no code")
        L += [f"<details><summary>pool program {i} of {len(progs)}: group {k[1][:12]}, "
              f"{len(pa2[k]['members'])} completions ({', '.join(models_of(pa2[k]))}), outcome "
              f"{failures[k][name]}</summary>", "", "```python", code.strip(), "```", "", "</details>", ""]
    return L + ["Verdict (valid / over-specified / invalid): ______", ""]


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--a3", type=Path, default=Path("results_tier2_ext/a3"))
    ap.add_argument("--stage5-v1", type=Path, default=Path("results_tier2_ext/stage5/grading.json"))
    ap.add_argument("--review", type=Path, default=Path("a3_review"))
    ap.add_argument("--targets", type=Path, default=ec.PROTOCOL_DIR / "a3_targets_v1.json")
    ap.add_argument("--out", type=Path, default=Path("a3_review/dropped"))
    ap.add_argument("--ungated", action="store_true")
    args = ap.parse_args(argv)
    cfg = ec.load_ext_config(args.config)
    tasks, _ = ec.load_tasks(cfg, args.ungated)
    cohort = set(aa.read(args.targets)["cohort"])
    pa2 = da.p_a2_programs(aa.by_group(aa.read(args.stage5_v1), cohort))
    validity = list(csv.DictReader((args.review / "validity" / "items.csv").open(encoding="utf-8")))
    errors = da.check({"programs": len(pa2), "completions": sum(len(b["members"]) for b in pa2.values())},
                      da.EXPECTED_POOL, "pool")

    L = ["# A3 tests dropped by rule F and never reviewed (decisions 10.15, part A)", "",
         "Rule F (10.13, full pool: all programs passing P and A2) drops these tests; none of them is among the 143 "
         "reviewed tests of 10.11. Per test: *valid* (every assertion follows from the docstring) / *over-specified* / "
         "*invalid*. The pool programs that fail a test are shown as evidence; they pass P and A2, which is not proof "
         "that they are correct. Write the verdicts in `items.csv`.", ""]
    items, per_task = [], Counter()
    for v in aa.VERSIONS:
        vdir = args.a3 / f"eval_{v}"
        tests = {t: ts for t, ts in aa.a3_tests(vdir).items() if t in cohort}
        names = {t: set(ts) for t, ts in tests.items()}
        grading = aa.by_group(aa.read(vdir / "grading_a3.json"), cohort)
        failures, _ = da.a3_failures(pa2, grading, names)
        dropped = da.removed_by(failures, da.pool(pa2))
        seen = reviewed_tests(validity, v)
        todo = sorted(dropped - seen)
        errors += da.check({"dropped": len(dropped), "reviewed": len(dropped & seen), "unreviewed": len(todo)},
                           EXPECTED[v], v)
        L += [f"# Tests of A3 {v}", ""]
        for i, test in enumerate(todo, 1):
            iid = f"D{v[1]}-{i}"
            info = tests[test[0]][test[1]]
            items.append({"id": iid, "version": v, "task": test[0], "test": test[1], "model": info["model"],
                          "verdict": ""})
            per_task[v, test[0]] += 1
            L += test_block(iid, test, info, tasks[test[0]].prompt, failures, pa2, grading)
    if errors:
        raise SystemExit("ERROR (guards of 10.15 part A; no sheet is written):\n  " + "\n  ".join(errors))
    aa.write_sheet(args.out, L, items, FIELDS)
    print(f"{len(items)} tests -> {args.out}")
    for (v, t), n in sorted(per_task.items()):
        print(f"  {v} {t}: {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
