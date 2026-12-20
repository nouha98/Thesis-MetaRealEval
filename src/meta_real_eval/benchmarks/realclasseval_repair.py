"""RQ5 on RealClassEval (decisions 10.17 §3, §6, §15-§17): the public V runner, graded test runs with the tamper
canary, and the stored G_hidden pools. Benchmark-specific; the loop itself is ``meta_real_eval.repair.loop``.

* Public runner: one V test per process, on a test file that holds only the V tests (P is never on disk while a
  candidate runs), scored exactly (``score_outcomes``); the pytest output is kept for the feedback.
* Graded run: one test per process from a file with only that test plus two canary tests (``assert True`` /
  ``assert False``) that run after the submission is imported; a timed-out test is re-run once alone.
* G_hidden: the pool stored by Phase 3 is replayed (never regenerated) with ``primary_cells`` (two runs).
"""

from __future__ import annotations

import ast
from typing import Optional

from ..core.sandbox import execute_pytest
from .outcomes import classify_run, static_test_info

CANARY_PASS, CANARY_FAIL = "test_rq5_canary_pass", "test_rq5_canary_fail"
CANARY_SRC = f"\n\ndef {CANARY_PASS}():\n    assert True\n\n\ndef {CANARY_FAIL}():\n    assert False\n"


def subset_test_file(test_code: str, keep: set[str]) -> str:
    """The test module with every top-level test function not in `keep` removed (imports and helpers stay).
    Identical to the Phase 3 size estimate's function (build_repair_instances.subset_test_file)."""
    tree = ast.parse(test_code)
    tree.body = [n for n in tree.body if not (isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                                              and n.name.startswith("test") and n.name not in keep)]
    return ast.unparse(tree) + "\n"


def test_sources(test_code: str, names: set[str]) -> dict[str, str]:
    """The body text (statements after the def line, dedented) of each named test function, for the leak scan."""
    out = {}
    for n in ast.parse(test_code).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in names:
            out[n.name] = "\n".join(ast.unparse(s) for s in n.body)
    return out


def run_alone(bench, task, code: str, test_file: str, names: list[str], timeout_s: float,
              extra: tuple[str, ...] = ()) -> tuple[dict, str]:
    """One pytest process selecting `names` (+ `extra`, e.g. the canaries) from `test_file`. Each gate-valid
    name is scored exactly on its own; any other name passes iff its outcome is ordinary_pass."""
    gated = {g.nodeid: g for g in bench._gated(task)}
    sel = list(names) + list(extra)
    run = execute_pytest(task.module_name, code, test_file, timeout_s=timeout_s, select=sel)
    outs = classify_run(run, static_test_info(test_file), requested=sel,
                        ref_exc_types={n: g.ref_exc_type for n, g in gated.items() if g.ref_exc_type})
    res = {}
    for n in sel:
        o = outs.get(n)
        if o is None:
            res[n] = {"outcome": "missing", "exc_type": None, "passed": False}
            continue
        passed = (bench.score_outcomes(task, {n: o}, subset=frozenset({n}))["passed_all"] == 1.0
                  if n in gated else o.outcome == "ordinary_pass")
        res[n] = {"outcome": o.outcome, "exc_type": o.exc_type, "passed": bool(passed)}
    return res, run.stdout or ""


def public_v(bench, task, code: str, v_file: str, v_tests: list[str], timeout_s: float) -> list[dict]:
    """The public V run of one candidate: each V test alone, with its gate record and its pytest output."""
    gated = {g.nodeid: g for g in bench._gated(task)}
    out = []
    for t in v_tests:
        r, stdout = run_alone(bench, task, code, v_file, [t], timeout_s)
        out.append({"name": t, "validity": gated[t].validity, "ref_exc_type": gated[t].ref_exc_type,
                    **r[t], "stdout": stdout[-6000:]})
    return out


def grade_test(bench, task, code: str, test: str, timeout_s: float) -> dict:
    """Hidden grading of one test (V or P): alone, from the frozen test code, with the two canaries."""
    f = subset_test_file(task.test_code, {test}) + CANARY_SRC
    r, _ = run_alone(bench, task, code, f, [test], timeout_s, extra=(CANARY_PASS, CANARY_FAIL))
    rerun = r[test]["outcome"] == "timeout"
    if rerun:
        r, _ = run_alone(bench, task, code, f, [test], timeout_s, extra=(CANARY_PASS, CANARY_FAIL))
    # a canary that reports the wrong pytest verdict means the submission interfered with the runner; an
    # import or collection error makes every test (canaries included) an error, which is not tampering
    tampered = r[CANARY_FAIL]["outcome"] == "ordinary_pass" or r[CANARY_PASS]["outcome"] == "ordinary_fail"
    return {"outcome": r[test]["outcome"], "exc_type": r[test]["exc_type"],
            "passed": r[test]["passed"] and not tampered, "tampered": tampered, "timeout_rerun": rerun,
            "missing": r[test]["outcome"] == "missing"}


def g_context(pool: dict, contract: dict, module: str) -> dict:
    """The ``primary_cells`` context of a stored G pool."""
    from . import contracts as C
    return {"module": module, "rules": C.api_rules(contract), "settings": pool["settings"],
            "support": {"supported": True, "reasons": []},
            "pools": {"gen": {"header": pool["header"], "alias": pool["alias"], "entries": pool["entries"]}},
            "tests": {f"gen:{e['scenario']['scenario_id']}": "gen" for e in pool["entries"]}}


def g_result(ctx: Optional[dict], code: str) -> Optional[dict]:
    """G_hidden on one submission: pass = no detected cell (two runs; masked cells counted)."""
    if ctx is None:
        return None
    from .detection import primary_cells
    c = primary_cells(ctx, code)
    return {"detect": len(c["detect"]), "masked": len(c["masked"]), "import_error": c["import_error"],
            "pass": not c["detect"]}
