"""A3 v1 vs v2 on the evaluation cohort, as pre-registered in decisions 10.6.

Inputs per version vN (after `build_a3.py run` for the three models and `build_a3.py merge --targets`):
    results_tier2_ext/a3/eval_vN/a3/<task>/{hidden_tests.py, a2.json}     the A3-only test files
    results_tier2_ext/a3/eval_vN/grading_a3.json   grade_hidden --after-freeze --arm-of results_tier2_ext/hidden_v1
    results_tier2_ext/a3/eval_vN/heldout_a3.json   eval_heldout --after-freeze --arm-of results_tier2_ext/hidden_v1

    # 1. the two review samples (sheets + items.csv to fill in)
    python scripts/analyze_a3.py sample --config config/tier2_extensions.yaml
    # 2. the report (verdicts are used where filled in; counts are always reported)
    python scripts/analyze_a3.py report --config config/tier2_extensions.yaml

Arms on the same completions: (1) P; (2) P + A2 (= P∧H v1, the Stage 5 grading); (3) P + A2 + A3 v1;
(4) P + A2 + A3 v2.
  * primary: erroneous-rejection share per version among the programs that pass P and A2 and fail >= 1 A3 vN test
    (N_v), on k_v = min(30, N_v) programs drawn with random.Random(20261126); lower (unclear = true fault) and upper
    (unclear = erroneous) shares with Clopper-Pearson intervals, the estimated erroneous count, completion counts;
    N_v < 10: counts only (the comparison rests on (a)); N_v = 0: undefined.
  * secondary (a): primary-confirmed held-out groups detected by A3 vN and by neither P nor A2 (timeouts never count);
  * secondary (b): test validity on min(30, T) targets (random.Random(20261127)), each version's own admitted tests;
  * also: tests generated and admitted, coverage (share of targets with >= 1 admitted test), held-out detection per
    arm, attempts, tokens and wall time per model, pass@1 per arm, environment tags, leave-own-model-out.
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ext_common as ec  # noqa: E402

VERSIONS = ("v1", "v2")
SEED_PRIMARY, SEED_VALIDITY, K = 20261126, 20261127, 30
Q2 = ("true fault", "erroneous rejection", "unclear")
VALIDITY = ("valid", "over-specified", "invalid")
ENV_MODULES = {"os", "pathlib", "shutil", "tempfile", "glob", "time", "datetime", "random", "uuid"}
ABS_PATH = re.compile(r"""['"](?:/[^'"\s]+|[A-Za-z]:\\[^'"]*)['"]""")


def read(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def a3_tests(vdir: Path) -> dict:
    """{task: {test name: {model, target, code}}} of one version's merged A3 files."""
    out = {}
    for p in sorted((vdir / "a3").glob("*/a2.json")):
        out[p.parent.name] = {t["name"]: {k: t[k] for k in ("model", "target", "code")} for t in read(p)["a3_tests"]}
    return out


def by_group(grading: dict, cohort: set) -> dict:
    return {(t["task"], r["group_id"]): r for t in grading["tasks"] if t["task"] in cohort for r in t["rows"]}


def primary_population(s5: dict, a3: dict) -> list[dict]:
    """Programs that pass P and A2 and fail >= 1 A3 test of this version (N_v)."""
    out = []
    for key, r in sorted(a3.items()):
        base = s5.get(key)
        if base is None or not r["p_pass"] or not base["h_pass"] or r["h_pass"]:
            continue
        out.append({"program": f"{key[0]}/{key[1]}", "task": key[0], "group_id": key[1], "failing": r["failing"],
                    "completions": len(r["members"]), "models": r["models"], "code": r.get("code", "")})
    return out


def draw(ids: list[str], seed: int, k: int = K) -> list[str]:
    """The pre-registered draw: random.Random(seed).sample(sorted(ids), min(k, n))."""
    ids = sorted(ids)
    return random.Random(seed).sample(ids, min(k, len(ids)))


def admitted_targets(tests: dict) -> set[str]:
    return {f"{lab}/{t['target']}" for lab, ts in tests.items() for t in ts.values()}


def env_tags(reference: str) -> list[str]:
    """Whether the reference uses the file system, the clock or randomness (diagnostic, decisions 10.6)."""
    tree = ast.parse(reference)
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            mods.add(n.module.split(".")[0])
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "open":
            mods.add("open")
    return sorted(mods & (ENV_MODULES | {"open"}))


def exact(k: int, n: int) -> dict | None:
    from scipy.stats import beta
    if not n:
        return None
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return {"k": k, "n": n, "share": k / n, "ci95": [lo, hi]}


def read_items(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


# --- sample ----------------------------------------------------------------------------------------

def sample(args, cfg) -> int:
    tasks, _ = ec.load_tasks(cfg, args.ungated)
    cohort = set(read(args.targets)["cohort"])
    s5 = by_group(read(args.stage5), cohort)
    tests = {v: a3_tests(args.a3 / f"eval_{v}") for v in VERSIONS}
    for v in VERSIONS:
        vdir = args.a3 / f"eval_{v}"
        pop = primary_population(s5, by_group(read(vdir / "grading_a3.json"), cohort))
        chosen = draw([p["program"] for p in pop], SEED_PRIMARY)
        byid = {p["program"]: p for p in pop}
        L = [f"# A3 {v}: erroneous-rejection review (decisions 10.6)", "",
             f"N_{v} = {len(pop)} programs ({sum(p['completions'] for p in pop)} completions) pass P and A2 and fail "
             f">= 1 A3 {v} test; k = {len(chosen)} drawn with random.Random({SEED_PRIMARY}).", "",
             "Judge against the **skeleton docstrings** and the contract only: *true fault* / *erroneous rejection* / "
             "*unclear*. Write the verdicts in `items.csv`.", ""]
        items = []
        for i, pid in enumerate(chosen, 1):
            p = byid[pid]
            iid = f"{v.upper()}-{i}"
            items.append({"id": iid, "program": pid, "completions": p["completions"], "verdict": ""})
            L += [f"## {iid}: {pid[:60]} ({p['completions']} completions; {', '.join(p['models'])})", "",
                  "<details><summary>skeleton</summary>", "", "```python", tasks[p["task"]].prompt.strip(), "```", "",
                  "</details>", ""]
            for name in p["failing"]:
                t = tests[v].get(p["task"], {}).get(name)
                if t:
                    L += [f"Failing A3 test `{name}` (written by {t['model']}):", "", "```python", t["code"].strip(),
                          "```", ""]
            L += ["<details><summary>completion</summary>", "", "```python", p["code"].strip(), "```", "", "</details>",
                  "", "Verdict (true fault / erroneous rejection / unclear): ______", ""]
        write_sheet(vdir / "review", L, items, ["id", "program", "completions", "verdict"])
        print(f"{v}: N = {len(pop)}, k = {len(chosen)} -> {vdir / 'review'}")
    # secondary (b): one draw of targets; each version's own admitted tests, never shown as pairs
    targets = draw(sorted(admitted_targets(tests["v1"]) | admitted_targets(tests["v2"])), SEED_VALIDITY)
    L = ["# A3 test validity (decisions 10.6, secondary b)", "",
         f"{len(targets)} targets drawn with random.Random({SEED_VALIDITY}) from the targets with >= 1 admitted test in "
         "either version. Per test: *valid* (every assertion follows from the docstring) / *over-specified* / "
         "*invalid*. Write the verdicts in `items.csv`.", ""]
    items = []
    for v in VERSIONS:
        L += [f"# Tests of A3 {v}", ""]
        for tid in targets:
            lab, gid = tid.split("/", 1)
            for name, t in sorted(tests[v].get(lab, {}).items()):
                if t["target"] != gid:
                    continue
                iid = f"T{v[1]}-{len(items) + 1}"
                items.append({"id": iid, "version": v, "target": tid, "test": name, "model": t["model"], "verdict": ""})
                L += [f"## {iid}: {lab} ({t['model']})", "", "<details><summary>skeleton</summary>", "", "```python",
                      tasks[lab].prompt.strip(), "```", "", "</details>", "", "```python", t["code"].strip(), "```", "",
                      "Verdict (valid / over-specified / invalid): ______", ""]
    write_sheet(args.a3 / "validity", L, items, ["id", "version", "target", "test", "model", "verdict"])
    print(f"validity: {len(targets)} targets, {len(items)} tests -> {args.a3 / 'validity'}")
    return 0


def write_sheet(out: Path, lines: list[str], items: list[dict], fields: list[str]) -> None:
    if any(i.get("verdict") for i in read_items(out / "items.csv")):
        raise SystemExit(f"ERROR: {out / 'items.csv'} already holds verdicts; it is never overwritten")
    out.mkdir(parents=True, exist_ok=True)
    (out / "sheet.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with (out / "items.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(items)


# --- report ----------------------------------------------------------------------------------------

def generation(vdir: Path) -> dict:
    """Per model: targets, attempts, admitted targets, tokens, wall time (from the run records)."""
    out = {}
    for run in sorted(p for p in (vdir / "runs").iterdir() if p.is_dir()):
        tg = [t for f in run.glob("*/a3.json") for t in read(f)["targets"]]
        att = [a for t in tg for a in t["attempts"]]
        out[run.name] = {"targets": len(tg), "admitted": sum(t["admitted"] for t in tg), "attempts": len(att),
                         "checks": dict(Counter(str(a["verdict"]["check"]) for a in att)),
                         "tokens": sum(((a.get("meta") or {}).get("usage") or {}).get("total_tokens") or 0 for a in att),
                         "seconds": round(sum(t["seconds"] for t in tg), 1)}
    return out


def primary_estimate(pop: list[dict], items: list[dict]) -> dict:
    n = len(pop)
    res = {"N_programs": n, "N_completions": sum(p["completions"] for p in pop)}
    if n == 0:
        return {**res, "note": "N = 0: the rate is undefined (never reported as 0)"}
    done = [i for i in items if i["verdict"].strip() in Q2]
    if len(done) < len(items) or not items:
        return {**res, "k": len(items), "note": "verdicts missing"}
    v = Counter(i["verdict"].strip() for i in done)
    k = len(done)
    lower, upper = exact(v["erroneous rejection"], k), exact(v["erroneous rejection"] + v["unclear"], k)
    res.update(k=k, verdicts=dict(v), sampled_completions=sum(int(i["completions"]) for i in done),
               lower=lower, upper=upper,
               estimated_erroneous_programs={"lower": [round(x * n, 1) for x in [lower["share"], *lower["ci95"]]],
                                             "upper": [round(x * n, 1) for x in [upper["share"], *upper["ci95"]]]})
    if n < 10:
        res["note"] = "N < 10: reported descriptively; the comparison rests on secondary measure (a)"
    return res


def heldout_rows(path: Path, cohort: set) -> dict:
    return {(r["task"], r["group_id"]): r for r in read(path)["rows"]
            if r["task"] in cohort and any(p.startswith("primary") for p in r["populations"])
            and r["p_killed"] is not None and r["h_detected"] is not None}


def detection(a2: dict, a3: dict) -> dict:
    """Held-out detection per arm on the primary-confirmed groups; A3-only gain over P + A2."""
    keys = sorted(a2)
    det = {"p": lambda k: a2[k]["p_killed"], "p_a2": lambda k: a2[k]["p_killed"] or a2[k]["h_detected"]}
    det["p_a2_a3"] = lambda k: det["p_a2"](k) or bool(a3.get(k, {}).get("h_detected"))
    out = {}
    for arm, f in det.items():
        per = defaultdict(list)
        for k in keys:
            per[k[0]].append(bool(f(k)))
        out[arm] = {"groups": sum(sum(v) for v in per.values()), "of": len(keys),
                    "mean_task_rate": sum(sum(v) / len(v) for v in per.values()) / len(per) if per else None}
    gain = [k for k in keys if a3.get(k, {}).get("h_detected") and not det["p_a2"](k)]
    out["beyond_p_a2"] = {"groups": len(gain), "tasks": len({k[0] for k in gain}), "list": [f"{t}/{g}" for t, g in gain]}
    return out


def pass_at_1(s5: dict, a3: dict, tests: dict, models: list[str], loo: bool) -> dict:
    """Mean over tasks of per-(task, model) pass rates on the `original` relation, per arm (leave-own-model-out:
    a completion is not judged by A3 tests its own model wrote)."""
    cells = defaultdict(lambda: defaultdict(list))
    for key, base in s5.items():
        r = a3.get(key)
        for m in base["members"]:
            if m["relation"] != "original" or m["stored_p_pass"] is None:
                continue
            p, a2_ok = bool(m["stored_p_pass"]), base["h_pass"]
            fail = [] if r is None else [n for n in r["failing"]
                                         if not (loo and tests.get(key[0], {}).get(n, {}).get("model") == m["model"])]
            c = cells[m["model"]]
            c[key[0], "p"].append(p)
            c[key[0], "p_a2"].append(p and a2_ok)
            c[key[0], "p_a2_a3"].append(p and a2_ok and not fail)
    out = {}
    for model in models:
        c = cells[model]
        out[model] = {arm: (lambda xs: sum(xs) / len(xs) if xs else None)(
            [sum(v) / len(v) for (t, a), v in c.items() if a == arm]) for arm in ("p", "p_a2", "p_a2_a3")}
    return out


def validity_estimate(items: list[dict]) -> dict:
    out = {}
    for v in VERSIONS:
        its = [i for i in items if i["version"] == v]
        done = [i for i in its if i["verdict"].strip() in VALIDITY]
        out[v] = ({"tests": len(its), "note": "verdicts missing"} if len(done) < len(its) or not its else
                  {"tests": len(its), "verdicts": dict(Counter(i["verdict"].strip() for i in done)),
                   "valid": exact(sum(i["verdict"].strip() == "valid" for i in done), len(done))})
    return out


def report(args, cfg) -> int:
    tasks, _ = ec.load_tasks(cfg, args.ungated)
    tgt = read(args.targets)
    cohort = set(tgt["cohort"])
    s5 = by_group(read(args.stage5), cohort)
    a2_det = heldout_rows(args.heldout_a2, cohort)
    models = sorted({m["model"] for r in s5.values() for m in r["members"]})
    res = {"n_targets": tgt["n_targets"], "cohort": len(cohort), "versions": {}}
    for v in VERSIONS:
        vdir = args.a3 / f"eval_{v}"
        tests = a3_tests(vdir)
        a3 = by_group(read(vdir / "grading_a3.json"), cohort)
        pop = primary_population(s5, a3)
        merge = read(vdir / "merge_summary.json")
        res["versions"][v] = {
            "generation": generation(vdir),
            "admitted_tests": sum(map(len, tests.values())),
            "coverage": len(admitted_targets(tests)) / tgt["n_targets"] if tgt["n_targets"] else None,
            "control_over_specified": {k: x["control_over_specified"] for k, x in merge.items() if x["control_over_specified"]},
            "primary": primary_estimate(pop, read_items(vdir / "review" / "items.csv")),
            "detection": detection(a2_det, heldout_rows(vdir / "heldout_a3.json", cohort)),
            "pass_at_1_original": pass_at_1(s5, a3, tests, models, loo=False),
            "pass_at_1_original_leave_own_model_out": pass_at_1(s5, a3, tests, models, loo=True),
            "env_tags": {lab: env_tags(tasks[lab].reference_code) for lab in sorted(tests) if tests[lab]},
            "absolute_path_literals": {f"{lab}/{n}": ABS_PATH.findall(t["code"]) for lab, ts in tests.items()
                                       for n, t in ts.items() if ABS_PATH.search(t["code"])}}
    res["validity"] = validity_estimate(read_items(args.a3 / "validity" / "items.csv"))
    (args.a3 / "a3_report.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["sample", "report"])
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--a3", type=Path, default=Path("results_tier2_ext/a3"))
    ap.add_argument("--stage5", type=Path, default=Path("results_tier2_ext/stage5/grading.json"))
    ap.add_argument("--heldout-a2", type=Path, default=Path("results_tier2_ext/rq4c/heldout_v1.json"))
    ap.add_argument("--targets", type=Path, default=ec.PROTOCOL_DIR / "a3_targets_v1.json")
    ap.add_argument("--ungated", action="store_true")
    args = ap.parse_args(argv)
    cfg = ec.load_ext_config(args.config)
    return sample(args, cfg) if args.cmd == "sample" else report(args, cfg)


if __name__ == "__main__":
    sys.exit(main())
