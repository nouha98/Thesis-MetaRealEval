"""Cross-model compatibility filter on the existing A3 tests (decisions 10.13; post hoc, read-only).

Rule F: an A3 test is dropped if it fails on at least one program of the pool, where the pool holds programs that
pass P and A2. Passing P and A2 is an assumption of acceptability, not proof of correctness, so a dropped test is
never called invalid. Pools: all 531 programs (only for the cross-tab with the validity verdicts) and, per model m,
the programs with at least one completion from another model (leave-one-model-out, at completion level).

Two outcome rules are kept apart: for filtering, every outcome except `ordinary_pass` is a failure (a persisting
timeout included); for detection, a timeout never counts (10.5).

    python scripts/a3_differential_admission.py --config config/tier2_extensions.yaml
    python scripts/a3_differential_admission.py --config config/tier2_extensions.yaml --strict-pool

--strict-pool (post-hoc sensitivity, added after review): the leave-one-model-out pool of model m leaves out every
program that m also wrote, so an evaluated program never sits in its own pool under another model's label. It
writes differential_admission_strict.json; the pre-registered differential_admission.json is not touched.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_a3 as aa  # noqa: E402
import ext_common as ec  # noqa: E402

# 10.11 / 10.12 numbers the unfiltered run must reproduce (guard of 10.13)
EXPECTED = {"v1": {"tests": 213, "n_v": 193, "p_a2": 150, "p_a2_a3": 177, "documented_gain": 22},
            "v2": {"tests": 160, "n_v": 146, "p_a2": 150, "p_a2_a3": 176, "documented_gain": 20}}
EXPECTED_POOL = {"programs": 531, "completions": 1596}


def fails_for_filter(outcome: str) -> bool:
    """Filtering: any outcome but an ordinary pass is a failure, a persisting timeout included."""
    return outcome != "ordinary_pass"


def detects_fault(outcome: str) -> bool:
    """Held-out detection: a timeout is never a detection (10.5)."""
    return outcome not in ("ordinary_pass", "timeout")


def p_a2_programs(s5: dict) -> dict:
    """Programs (identical normalised code) that pass P and A2 in the Stage 5 grading (the R5 denominator)."""
    return {k: b for k, b in s5.items() if b.get("p_pass") and b["h_pass"]}


def a3_failures(pa2: dict, grading: dict, names: dict) -> tuple[dict, int]:
    """{program: {A3 test: outcome}} for the A3 tests each program fails; and how many non-A3 names were seen."""
    out, unknown = {}, 0
    for key in pa2:
        r = grading.get(key)
        if r is None:
            raise SystemExit(f"ERROR: {key[0]}/{key[1]} passes P and A2 but has no A3 grading row")
        own = names.get(key[0], set())
        fails = {n: o for n, o in (r.get("h_outcomes") or {}).items() if fails_for_filter(o)}
        unknown += sum(n not in own for n in fails)
        out[key] = {n: o for n, o in fails.items() if n in own}
    return out, unknown


def pool(pa2: dict, held_out_model: str | None = None, strict: bool = False) -> set:
    """Pool programs: all, or (leave-one-model-out) those with at least one completion from another model.
    strict (post-hoc sensitivity, 10.13): only programs the held-out model did not also write, so no program
    of the evaluated model is in its own pool under another model's label."""
    if held_out_model is None:
        return set(pa2)
    if strict:
        return {k for k, b in pa2.items() if all(m["model"] != held_out_model for m in b["members"])}
    return {k for k, b in pa2.items() if any(m["model"] != held_out_model for m in b["members"])}


def removed_by(failures: dict, pool_keys: set) -> set:
    """Rule F: every (task, test) that fails on at least one pool program."""
    return {(k[0], n) for k in pool_keys for n in failures[k]}


def rejected(failures: dict, removed: set) -> set:
    """Programs passing P and A2 that still fail at least one kept A3 test."""
    return {k for k, f in failures.items() if any((k[0], n) not in removed for n in f)}


def gain(a2_rows: dict, a3_rows: dict, removed: set) -> list:
    """Held-out primary groups detected by a kept A3 test and by neither P nor A2."""
    out = []
    for k in sorted(a2_rows):
        if a2_rows[k]["p_killed"] or a2_rows[k]["h_detected"]:
            continue
        outs = (a3_rows.get(k) or {}).get("h_outcomes") or {}
        if any(detects_fault(o) for n, o in outs.items() if (k[0], n) not in removed):
            out.append(k)
    return out


def completions_of(pa2: dict, keys, model: str) -> int:
    return sum(m["model"] == model for k in keys for m in pa2[k]["members"])


def removed_only_by(failures: dict, pool_keys: set, removed: set, verdicts: dict) -> dict:
    """Removed tests whose pool failures are all timeouts, or all on reviewed true-fault programs."""
    hits = defaultdict(list)                                  # (task, test) -> [(program, outcome)]
    for k in pool_keys:
        for n, o in failures[k].items():
            hits[k[0], n].append((k, o))
    only_timeout = sorted(f"{t}/{n}" for (t, n) in removed if all(o == "timeout" for _, o in hits[t, n]))
    only_true_fault = sorted(f"{t}/{n}" for (t, n) in removed
                             if all(verdicts.get(k) == "true fault" for k, _ in hits[t, n]))
    return {"only_timeout": only_timeout, "only_reviewed_true_fault": only_true_fault}


def fold(model: str, pa2: dict, failures: dict, a2_rows: dict, a3_rows: dict, documented: set,
         verdicts: dict, strict: bool = False) -> dict:
    """Leave-one-model-out: filter with the other models' programs, evaluate on model's completions."""
    pk = pool(pa2, model, strict)
    removed = removed_by(failures, pk)
    rej0, rej1 = rejected(failures, set()), rejected(failures, removed)
    g0, g1 = gain(a2_rows, a3_rows, set()), gain(a2_rows, a3_rows, removed)
    own = {k for k in pa2 if any(m["model"] == model for m in pa2[k]["members"])}
    shared = rej0 & own & pk                                  # protected through another model's identical program
    reviewed = Counter((verdicts[k], k in rej1) for k in verdicts if k in own)
    per_task = defaultdict(Counter)
    for t, _ in removed:
        per_task[t]["tests_removed"] += 1
    for k in rej0:
        per_task[k[0]]["rejected_original"] += completions_of(pa2, [k], model)
    for k in rej1:
        per_task[k[0]]["rejected_filtered"] += completions_of(pa2, [k], model)
    for name, ks in (("gain_original", g0), ("gain_filtered", g1)):
        for k in ks:
            per_task[k[0]][name] += 1
            per_task[k[0]][name.replace("gain", "documented")] += f"{k[0]}/{k[1]}" in documented
    return {"pool_programs": len(pk), "tests_removed": len(removed),
            "completions_p_a2": completions_of(pa2, own, model),
            "rejected_completions_original": completions_of(pa2, rej0, model),
            "rejected_completions_filtered": completions_of(pa2, rej1, model),
            "rejected_programs_original": len(rej0 & own), "rejected_programs_filtered": len(rej1 & own),
            "protected_through_shared_program": {"programs": len(shared), "completions": completions_of(pa2, shared, model)},
            "gain_original": len(g0), "gain_filtered": len(g1),
            "documented_original": sum(f"{t}/{g}" in documented for t, g in g0),
            "documented_filtered": sum(f"{t}/{g}" in documented for t, g in g1),
            "reviewed_programs": [{"verdict": v, "still_rejected": s, "programs": n} for (v, s), n in sorted(reviewed.items())],
            **removed_only_by(failures, pk, removed, verdicts),
            "per_task": {t: dict(c) for t, c in sorted(per_task.items()) if any(c.values())}}


def check(got: dict, want: dict, what: str) -> list[str]:
    return [f"{what} {k}: got {got[k]}, expected {v}" for k, v in want.items() if got[k] != v]


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--a3", type=Path, default=Path("results_tier2_ext/a3"))
    ap.add_argument("--stage5-v1", type=Path, default=Path("results_tier2_ext/stage5/grading.json"))
    ap.add_argument("--heldout-v1", type=Path, default=Path("results_tier2_ext/rq4c/heldout_v1.json"))
    ap.add_argument("--review", type=Path, default=Path("a3_review"), help="adopted verdicts (v1, v2, validity, detection)")
    ap.add_argument("--targets", type=Path, default=ec.PROTOCOL_DIR / "a3_targets_v1.json")
    ap.add_argument("--out", type=Path, default=Path("results_tier2_ext/robustness"))
    ap.add_argument("--strict-pool", action="store_true",
                    help="post-hoc sensitivity: m's pool excludes programs m also wrote (separate output file)")
    args = ap.parse_args(argv)
    ec.load_ext_config(args.config)
    cohort = set(aa.read(args.targets)["cohort"])
    s5 = aa.by_group(aa.read(args.stage5_v1), cohort)
    pa2 = p_a2_programs(s5)
    a2_rows = aa.heldout_rows(args.heldout_v1, cohort)
    models = sorted({m["model"] for b in pa2.values() for m in b["members"]})
    documented = {r["group"] for r in csv.DictReader((args.review / "detection" / "items.csv").open(encoding="utf-8"))
                  if r["verdict"] == "documented"}
    validity = list(csv.DictReader((args.review / "validity" / "items.csv").open(encoding="utf-8")))

    errors = check({"programs": len(pa2), "completions": sum(len(b["members"]) for b in pa2.values())},
                   EXPECTED_POOL, "pool")
    overlap = sorted(f"{t}/{g}" for t, g in set(pa2) & set(a2_rows))
    if overlap:
        errors.append(f"pool and held-out fault groups share {len(overlap)} programs: {overlap[:5]}")

    res = {"pool_rule": "strict: programs the evaluated model also wrote are left out (post hoc)" if args.strict_pool
           else "pre-registered: programs with at least one completion from another model",
           "models": models, "pool": {"programs": len(pa2), "completions": sum(len(b["members"]) for b in pa2.values())},
           "held_out_groups": len(a2_rows), "versions": {}}
    for v in aa.VERSIONS:
        vdir = args.a3 / f"eval_{v}"
        names = {t: set(ts) for t, ts in aa.a3_tests(vdir).items() if t in cohort}
        grading = aa.by_group(aa.read(vdir / "grading_a3.json"), cohort)
        a3_rows = aa.heldout_rows(vdir / "heldout_a3.json", cohort)
        failures, unknown = a3_failures(pa2, grading, names)
        verdicts = {}
        for r in csv.DictReader((args.review / v / "items.csv").open(encoding="utf-8")):
            t, g = r["program"].split("/")
            verdicts[t, g] = r["verdict"].strip()

        # guard: the unfiltered run reproduces 10.11 / 10.12
        n_v = {(p["task"], p["group_id"]) for p in aa.primary_population(s5, grading)}
        det = aa.detection(a2_rows, a3_rows)
        g0 = gain(a2_rows, a3_rows, set())
        base = {"tests": sum(map(len, names.values())), "n_v": len(rejected(failures, set())),
                "p_a2": det["p_a2"]["groups"], "p_a2_a3": det["p_a2"]["groups"] + len(g0),
                "documented_gain": sum(f"{t}/{g}" in documented for t, g in g0)}
        errors += check(base, EXPECTED[v], v)
        if rejected(failures, set()) != n_v:
            errors.append(f"{v}: rejected programs differ from analyze_a3.primary_population ({len(n_v)}); "
                          f"non-A3 test names in the grading: {unknown}")
        if [f"{t}/{g}" for t, g in g0] != det["beyond_p_a2"]["list"]:
            errors.append(f"{v}: per-test detection differs from analyze_a3.detection")
        missing = [f"{t}/{g}" for t, g in verdicts if (t, g) not in n_v]
        if missing:
            errors.append(f"{v}: reviewed programs outside N_v: {missing[:5]}")

        # full pool: rule F must leave no program rejected; cross-tab with the validity verdicts
        full = pool(pa2)
        removed_full = removed_by(failures, full)
        if rejected(failures, removed_full):
            errors.append(f"{v}: full pool leaves programs rejected")
        cross = Counter((it["verdict"].strip(), (it["target"].split("/")[0], it["test"]) in removed_full)
                        for it in validity if it["version"] == v)
        res["versions"][v] = {
            "baseline": base, "unknown_test_names_in_grading": unknown,
            "full_pool": {"tests_removed": len(removed_full),
                          "validity_cross_tab": [{"verdict": a, "dropped": d, "tests": n} for (a, d), n in sorted(cross.items())],
                          **removed_only_by(failures, full, removed_full, verdicts)},
            "leave_one_model_out": {m: fold(m, pa2, failures, a2_rows, a3_rows, documented, verdicts, args.strict_pool)
                                    for m in models}}
    if errors:
        raise SystemExit("ERROR (guards of 10.13; no number is reported):\n  " + "\n  ".join(errors))

    args.out.mkdir(parents=True, exist_ok=True)
    out = args.out / ("differential_admission_strict.json" if args.strict_pool else "differential_admission.json")
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    brief = {**{k: res[k] for k in ("pool_rule", "models", "pool", "held_out_groups")},
             "versions": {v: {**{k: x[k] for k in ("baseline", "unknown_test_names_in_grading", "full_pool")},
                              "leave_one_model_out": {m: {k: f[k] for k in f if k != "per_task"}
                                                      for m, f in x["leave_one_model_out"].items()}}
                          for v, x in res["versions"].items()}}
    print("guards passed (baseline reproduced, pool and fault groups disjoint, full pool rejects nothing)")
    print(json.dumps(brief, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
