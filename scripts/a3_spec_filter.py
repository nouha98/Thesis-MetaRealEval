"""Rule S: drop an A3 test that reads a key or attribute its skeleton never names (decisions 10.15, part B; post hoc,
read-only).

    python scripts/a3_spec_filter.py --config config/tier2_extensions.yaml

Rule S is the static screen of 10.11 (a3_review/checks/validity_static.py) used as a filter, with one change: the
skeleton is read from the task instead of being parsed back out of the review sheet. One rule, no variants. It uses no
pool, so one filtered suite judges all three models. Reported with the denominators of 10.13: tests removed, rejected
completions per model, held-out and documented gain, per task; agreement with the review labels (the 143 tests of
10.11 and, separately, the 29 tests of part A) is reported but is not a score of the rule.

It runs only after every verdict of a3_review/dropped/items.csv (part A) is filled in. Guards: the 10.13 baseline is
reproduced, and on the 143 reviewed tests rule S flags exactly the tests in validity_static_out.txt, except that it
may flag fewer where the skeleton contains a code fence. Writes results_tier2_ext/robustness/spec_filter.json.
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a3_differential_admission as da  # noqa: E402
import analyze_a3 as aa  # noqa: E402
import ext_common as ec  # noqa: E402

# the fixed lists of validity_static.py (10.11); not extended (10.15)
IGNORED = frozenset({"append", "items", "values", "keys", "get", "count", "startswith", "split", "strip", "lower",
                     "upper", "join", "raises", "approx", "inf", "isclose", "splitlines"})
SKIP_BASES = frozenset({"module_0", "pytest", "math"})
EXPECTED_DROPPED_ITEMS = 29


def undocumented_names(code: str, skeleton: str) -> list[str]:
    """Keys (x['k'], x.get('k')) and attributes (x.name) the test reads that the skeleton never names as a word."""
    tree = ast.parse(code)
    local = {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    found = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str):
            found.add(("key", n.slice.value))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args \
                and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
            found.add(("key", n.args[0].value))
        if isinstance(n, ast.Attribute) and not (isinstance(n.value, ast.Name) and n.value.id in SKIP_BASES):
            found.add(("attr", n.attr))
    return sorted(f"{k}:{v}" for k, v in found
                  if v not in IGNORED and v not in local and not re.search(rf"\b{re.escape(v)}\b", skeleton))


def static_screen_ids(path: Path) -> set[str]:
    """Item ids flagged by the 10.11 static screen (first column of validity_static_out.txt)."""
    return {line.split()[0] for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def screen_guard(validity: list[dict], flagged: set, skeletons: dict, static_ids: set) -> list[str]:
    """Rule S on the 143 reviewed tests must reproduce the static screen; it may flag fewer only where the skeleton
    holds a code fence (parsing the sheet cut such skeletons short, 10.15)."""
    errors = []
    for it in validity:
        test = (it["version"], it["target"].split("/")[0], it["test"])
        now, before = test in flagged, it["id"] in static_ids
        if now and not before:
            errors.append(f"{it['id']}: flagged by rule S but not by the static screen")
        if before and not now and "```" not in skeletons[test[1]]:
            errors.append(f"{it['id']}: flagged by the static screen but not by rule S, and its skeleton has no code fence")
    return errors


def read_dropped(path: Path) -> list[dict]:
    """Part A verdicts; rule S may not run before all of them are filled in (10.15)."""
    if not path.is_file():
        raise SystemExit(f"ERROR: {path} not found; part A (10.15) comes first")
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    open_ = [r["id"] for r in rows if r["verdict"].strip() not in aa.VALIDITY]
    if len(rows) != EXPECTED_DROPPED_ITEMS or open_:
        raise SystemExit(f"ERROR: part A is not complete ({len(rows)} items, open or unknown verdicts: {open_[:5]}); "
                         "rule S runs only after every verdict is adopted (10.15)")
    return rows


def cross_tab(rows: list[dict], flagged: set, key) -> list[dict]:
    c = Counter((r["verdict"].strip(), key(r) in flagged) for r in rows)
    return [{"verdict": v, "flagged": f, "tests": n} for (v, f), n in sorted(c.items())]


def outcomes(pa2: dict, failures: dict, a2_rows: dict, a3_rows: dict, documented: set, removed: set,
             models: list[str]) -> dict:
    """Before -> after for one filtered suite that judges every model (rule S has no pool)."""
    rej0, rej1 = da.rejected(failures, set()), da.rejected(failures, removed)
    g0, g1 = da.gain(a2_rows, a3_rows, set()), da.gain(a2_rows, a3_rows, removed)
    per_model = {}
    for m in models:
        own = {k for k in pa2 if any(x["model"] == m for x in pa2[k]["members"])}
        per_model[m] = {"completions_p_a2": da.completions_of(pa2, own, m),
                        "rejected_completions_original": da.completions_of(pa2, rej0, m),
                        "rejected_completions_filtered": da.completions_of(pa2, rej1, m)}
    per_task = defaultdict(Counter)
    for t, _ in removed:
        per_task[t]["tests_removed"] += 1
    for name, keys in (("rejected_programs_original", rej0), ("rejected_programs_filtered", rej1)):
        for k in keys:
            per_task[k[0]][name] += 1
            per_task[k[0]][name.replace("programs", "completions")] += len(pa2[k]["members"])
    for name, ks in (("gain_original", g0), ("gain_filtered", g1)):
        for k in ks:
            per_task[k[0]][name] += 1
            per_task[k[0]][name.replace("gain", "documented")] += f"{k[0]}/{k[1]}" in documented
    return {"tests_removed": len(removed), "per_model": per_model,
            "rejected_completions_original": sum(len(pa2[k]["members"]) for k in rej0),
            "rejected_completions_filtered": sum(len(pa2[k]["members"]) for k in rej1),
            "gain_original": len(g0), "gain_filtered": len(g1),
            "documented_original": sum(f"{t}/{g}" in documented for t, g in g0),
            "documented_filtered": sum(f"{t}/{g}" in documented for t, g in g1),
            "per_task": {t: dict(c) for t, c in sorted(per_task.items()) if any(c.values())}}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--a3", type=Path, default=Path("results_tier2_ext/a3"))
    ap.add_argument("--stage5-v1", type=Path, default=Path("results_tier2_ext/stage5/grading.json"))
    ap.add_argument("--heldout-v1", type=Path, default=Path("results_tier2_ext/rq4c/heldout_v1.json"))
    ap.add_argument("--review", type=Path, default=Path("a3_review"))
    ap.add_argument("--targets", type=Path, default=ec.PROTOCOL_DIR / "a3_targets_v1.json")
    ap.add_argument("--out", type=Path, default=Path("results_tier2_ext/robustness"))
    ap.add_argument("--ungated", action="store_true")
    args = ap.parse_args(argv)
    dropped_items = read_dropped(args.review / "dropped" / "items.csv")       # part A first (10.15)
    cfg = ec.load_ext_config(args.config)
    tasks, _ = ec.load_tasks(cfg, args.ungated)
    cohort = set(aa.read(args.targets)["cohort"])
    s5 = aa.by_group(aa.read(args.stage5_v1), cohort)
    pa2 = da.p_a2_programs(s5)
    a2_rows = aa.heldout_rows(args.heldout_v1, cohort)
    models = sorted({m["model"] for b in pa2.values() for m in b["members"]})
    documented = {r["group"] for r in csv.DictReader((args.review / "detection" / "items.csv").open(encoding="utf-8"))
                  if r["verdict"] == "documented"}
    validity = list(csv.DictReader((args.review / "validity" / "items.csv").open(encoding="utf-8")))
    static_ids = static_screen_ids(args.review / "checks" / "validity_static_out.txt")
    skeletons = {t: tasks[t].prompt for t in cohort | {it["target"].split("/")[0] for it in validity}}

    errors = da.check({"programs": len(pa2), "completions": sum(len(b["members"]) for b in pa2.values())},
                      da.EXPECTED_POOL, "pool")
    flagged_all, res = set(), {"rule": "S (decisions 10.15)", "models": models, "held_out_groups": len(a2_rows),
                               "versions": {}}
    for v in aa.VERSIONS:
        vdir = args.a3 / f"eval_{v}"
        tests = {t: ts for t, ts in aa.a3_tests(vdir).items() if t in cohort}
        names = {t: set(ts) for t, ts in tests.items()}
        grading = aa.by_group(aa.read(vdir / "grading_a3.json"), cohort)
        a3_rows = aa.heldout_rows(vdir / "heldout_a3.json", cohort)
        failures, _ = da.a3_failures(pa2, grading, names)

        # guard: the unfiltered run reproduces 10.11 / 10.12 (as in 10.13)
        det = aa.detection(a2_rows, a3_rows)
        g0 = da.gain(a2_rows, a3_rows, set())
        base = {"tests": sum(map(len, names.values())), "n_v": len(da.rejected(failures, set())),
                "p_a2": det["p_a2"]["groups"], "p_a2_a3": det["p_a2"]["groups"] + len(g0),
                "documented_gain": sum(f"{t}/{g}" in documented for t, g in g0)}
        errors += da.check(base, da.EXPECTED[v], v)

        flags = {(t, n): undocumented_names(info["code"], skeletons[t]) for t, ts in tests.items()
                 for n, info in ts.items()}
        removed = {k for k, f in flags.items() if f}
        flagged_all |= {(v, *k) for k in removed}
        rule_f = da.removed_by(failures, da.pool(pa2))
        res["versions"][v] = {
            "baseline": base,
            **outcomes(pa2, failures, a2_rows, a3_rows, documented, removed, models),
            "also_dropped_by_rule_f_full_pool": len(removed & rule_f), "rule_f_full_pool": len(rule_f),
            "flags": {f"{t}/{n}": flags[t, n] for t, n in sorted(removed)},
            "agreement_reviewed_143": cross_tab([it for it in validity if it["version"] == v], removed,
                                                lambda r: (r["target"].split("/")[0], r["test"])),
            "agreement_part_a": cross_tab([r for r in dropped_items if r["version"] == v], removed,
                                          lambda r: (r["task"], r["test"]))}
    errors += screen_guard(validity, flagged_all, skeletons, static_ids)
    if errors:
        raise SystemExit("ERROR (guards of 10.15 part B; no number is reported):\n  " + "\n  ".join(errors))

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "spec_filter.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("guards passed (part A complete, baseline reproduced, static screen reproduced on the 143)")
    print(json.dumps({v: {k: x[k] for k in x if k not in ("per_task", "flags")} for v, x in res["versions"].items()},
                     indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
