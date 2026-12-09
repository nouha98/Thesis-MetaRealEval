"""Executable screen for the A3 validity verdicts (decisions 10.6, secondary b; post hoc, local, ungated).

Every validity-sample test is run on every distinct RQ2 program of its task (the frozen baseline the
Stage 5 grading uses). All tests of a task run together per program; every failure is re-run alone
(one process per test, as in decisions 10.5). Output per test: programs, P-passing programs, and which
P-passing programs it rejects. A valid test should not reject a program that satisfies the docstring,
so every rejection of a P-passing program is inspected by hand.

    python a3_review/checks/validity_exec.py --config config/tier2_extensions.yaml [--tasks RCE_...]
"""
import argparse
import csv
import dataclasses
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import ext_common as ec  # noqa: E402

from meta_real_eval.benchmarks import get_benchmark  # noqa: E402
from meta_real_eval.benchmarks.witness import GEN_ALIAS  # noqa: E402
from meta_real_eval.oracles.admission import run_tests, run_tests_isolated  # noqa: E402
from meta_real_eval.oracles.solution_groups import build_solution_groups  # noqa: E402

REVIEW = REPO / "a3_review" / "validity"


def items():
    txt = (REVIEW / "sheet.md").read_text(encoding="utf-8")
    verd = {r["id"]: r for r in csv.DictReader((REVIEW / "items.csv").open(encoding="utf-8"))}
    parts = re.split(r"^## (T\d-\d+): (\S+) \(([^)]+)\)\n", txt, flags=re.M)
    out = []
    for i in range(1, len(parts), 4):
        iid, task, model, body = parts[i:i + 4]
        code = re.search(r"</details>\s*\n```python\n(.*?)```", body, flags=re.S).group(1)
        out.append({"id": iid, "task": task, "model": model, "code": code, "verdict": verd[iid]["verdict"],
                    "version": verd[iid]["version"], "target": verd[iid]["target"]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--tasks", nargs="*")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", type=Path, default=REPO / "a3_review" / "checks" / "validity_exec.json")
    args = ap.parse_args()
    cfg = ec.load_ext_config(args.config)
    from meta_real_eval.core import canary                      # model-written code runs: same protection as build_a3
    policy = dataclasses.replace(cfg.extensions.exec_policy.to_policy(), isolate_home=True)
    policy.activate()
    canary.require_canary(policy=policy, timeout_s=cfg.execution.timeout_s, warmup=True)
    tasks, _ = ec.load_tasks(cfg, True)
    bench = get_benchmark(cfg)
    base = Path(cfg.extensions.baseline_scores)
    timeout_s = cfg.execution.timeout_s
    its = items()
    by_task = {}
    for it in its:
        by_task.setdefault(it["task"], []).append(it)
    result = json.loads(args.out.read_text(encoding="utf-8")) if args.out.is_file() else {}
    for lab, tl in sorted(by_task.items()):
        if (args.tasks and lab not in args.tasks) or lab in result:
            continue
        task = tasks[lab]
        names = {it["id"]: f"test_v_{it['id'].replace('-', '_')}" for it in tl}
        body = "\n\n".join(re.sub(r"\bdef test_a3\(", f"def {names[it['id']]}(", it["code"], count=1) for it in tl)
        test_code = f"import pytest\nimport {task.module_name} as {GEN_ALIAS}\n\n\n{body}\n"
        comps = ec.read_json(base / "rq2" / "generate" / lab / "completions.json", {})
        rates = ec.read_json(base / "rq2" / "evaluate" / lab / "pass_rates.json", {})
        groups = build_solution_groups(lab, comps, rates, lambda c: bench.build_solution(task, c))
        ref = run_tests_isolated(task.module_name, task.reference_code, test_code, list(names.values()), timeout_s)

        def one(item):
            gid, g = item
            r = g["representative"]
            code = bench.build_solution(task, comps[r["relation"]][r["model"]][r["index"]])
            outs = run_tests(task.module_name, code, test_code, list(names.values()), timeout_s)
            bad = [n for n, o in outs.items() if o != "ordinary_pass"]
            if bad:                                          # confirm alone, so leaked state cannot cause a failure
                outs.update(run_tests_isolated(task.module_name, code, test_code, bad, timeout_s))
            p = {m["stored_p_pass"] for m in g["members"]}
            return gid, {"p_pass": p.pop() if len(p) == 1 else None, "completions": len(g["members"]),
                         "fail": {n: o for n, o in outs.items() if o != "ordinary_pass"}}
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            rows = dict(ex.map(one, groups.items()))
        per = {}
        for it in tl:
            n = names[it["id"]]
            per[it["id"]] = {"verdict": it["verdict"], "version": it["version"], "model": it["model"],
                             "reference": ref.get(n), "programs": len(rows),
                             "p_pass_programs": sum(bool(r["p_pass"]) for r in rows.values()),
                             "rejects_p_pass": sorted(g for g, r in rows.items() if r["p_pass"] and n in r["fail"]),
                             "rejects_any": sum(n in r["fail"] for r in rows.values())}
        result[lab] = per
        args.out.write_text(json.dumps(result, indent=1), encoding="utf-8")
        print(f"{lab}: {len(rows)} programs, {sum(bool(r['p_pass']) for r in rows.values())} P-pass; "
              + ", ".join(f"{i}={len(v['rejects_p_pass'])}/{v['rejects_any']}" for i, v in per.items()), flush=True)


if __name__ == "__main__":
    main()
