"""RQ5 RealClassEval adapter with real pytest runs on the adapter tests' synthetic corpus (G5a adapter conformance)."""

import gzip
import json

import pytest

from meta_real_eval.benchmarks import realclasseval_repair as rr
from meta_real_eval.benchmarks.realclasseval import RealClassEvalBenchmark
from meta_real_eval.repair import loop
from tests.test_benchmarks.test_realclasseval_adapter import GATE_TESTS, _row

V = ["test_case_0", "test_case_2"]


@pytest.fixture
def setup(tmp_path):
    corpus, manifest = tmp_path / "corpus.jsonl.gz", tmp_path / "manifest.json"
    with gzip.open(corpus, "wt", encoding="utf-8") as f:
        f.write(json.dumps(_row("csn", 1)) + "\n")
    manifest.write_text(json.dumps({"tasks": [{"task_id": "RealClassEval/csn/snippet_1", "split": "csn",
                                               "status": "accepted", "task_index": 0, "tests": GATE_TESTS,
                                               "scenarios": {"excluded": {}}}]}), encoding="utf-8")
    bench = RealClassEvalBenchmark(corpus_path=corpus, manifest_path=manifest)
    task = bench.load_tasks()[0]
    ref = task.reference_code
    return bench, task, {
        "reference": ref,
        "value": ref.replace("self.count += n", "self.count += n + 1"),
        "type_only": ref.replace("        if n < 0:", '        if not isinstance(n, int):\n'
                                 '            raise KeyError("type")\n        if n < 0:')}


def test_v_file_holds_only_v_tests_and_matches_phase3(setup):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
    import build_repair_instances as bri
    _, task, _ = setup
    f = rr.subset_test_file(task.test_code, set(V))
    assert f == bri.subset_test_file(task.test_code, set(V))            # the Phase 3 size estimate's file
    assert "def test_case_0" in f and "def test_case_2" in f and "def test_case_1" not in f and "def test_case_3" not in f
    assert set(rr.test_sources(task.test_code, {"test_case_1"})) == {"test_case_1"}


def test_public_v_and_feedback_on_real_runs(setup):
    bench, task, codes = setup
    v_file = rr.subset_test_file(task.test_code, set(V))
    ref = rr.public_v(bench, task, codes["reference"], v_file, V, 30.0)
    assert [r["passed"] for r in ref] == [True, True] and loop.format_feedback(ref) == "All 2 tests pass."
    val = rr.public_v(bench, task, codes["value"], v_file, V, 30.0)
    assert [r["passed"] for r in val] == [False, True]
    fb = loop.format_feedback(val)
    assert fb.startswith("1 of 2 tests fail.") and "E " in fb and "assert" in fb
    typ = rr.public_v(bench, task, codes["type_only"], v_file, V, 30.0)
    assert [r["passed"] for r in typ] == [True, False] and typ[1]["outcome"] == "expected_exception"
    assert "expects the exception builtins.TypeError, but builtins.KeyError was raised" in loop.format_feedback(typ)


def test_graded_runs_with_canaries(setup):
    bench, task, codes = setup
    g = rr.grade_test(bench, task, codes["reference"], "test_case_0", 30.0)
    assert g == {"outcome": "ordinary_pass", "exc_type": None, "passed": True, "tampered": False,
                 "timeout_rerun": False, "missing": False}
    raises = rr.grade_test(bench, task, codes["reference"], "test_case_1", 30.0)     # pytest.raises(ValueError)
    assert raises["outcome"] == "expected_exception" and raises["passed"] and not raises["tampered"]
    assert rr.grade_test(bench, task, codes["value"], "test_case_0", 30.0)["passed"] is False
    broken = rr.grade_test(bench, task, "raise ImportError('nope')\n", "test_case_0", 30.0)
    assert broken["passed"] is False and broken["tampered"] is False                # an import error is not tampering
    # the canaries themselves run in the graded process
    f = rr.subset_test_file(task.test_code, {"test_case_1"}) + rr.CANARY_SRC
    r, _ = rr.run_alone(bench, task, codes["reference"], f, ["test_case_1"], 30.0, extra=(rr.CANARY_PASS, rr.CANARY_FAIL))
    assert r[rr.CANARY_PASS]["outcome"] == "ordinary_pass" and r[rr.CANARY_FAIL]["outcome"] == "ordinary_fail"


def test_tamper_rule(setup, monkeypatch):
    bench, task, _ = setup

    def fake(bench_, task_, code, f, names, timeout_s, extra=()):
        return ({names[0]: {"outcome": "ordinary_pass", "exc_type": None, "passed": True},
                 rr.CANARY_PASS: {"outcome": "ordinary_pass", "exc_type": None, "passed": True},
                 rr.CANARY_FAIL: {"outcome": "ordinary_pass", "exc_type": None, "passed": True}}, "")
    monkeypatch.setattr(rr, "run_alone", fake)
    g = rr.grade_test(bench, task, "x", "test_case_0", 30.0)
    assert g["tampered"] is True and g["passed"] is False                          # the failing canary passed


def test_g_context_shape(monkeypatch):
    import meta_real_eval.benchmarks.contracts as C
    monkeypatch.setattr(C, "api_rules", lambda contract: {"rules": contract["class_name"]})
    pool = {"settings": {"pool_size": 3}, "header": "import m as module_0\n", "alias": "module_0",
            "entries": [{"scenario": {"scenario_id": "gen_4", "steps": []}}]}
    ctx = rr.g_context(pool, {"class_name": "C", "methods": {}, "properties": [], "constructor": {"params": []},
                              "support": {"supported": True, "reasons": []}}, "m")
    assert ctx["tests"] == {"gen:gen_4": "gen"} and ctx["support"]["supported"] and ctx["module"] == "m"
    assert ctx["rules"] == {"rules": "C"} and ctx["pools"]["gen"]["entries"] == pool["entries"]
    assert rr.g_result(None, "code") is None


def test_render_and_grade_end_to_end_on_real_runs(setup, tmp_path, monkeypatch):
    """render (first + C prompts, leak scan, no-op check) and grade_task (V/P with canaries, baselines, exact
    restoration, double grading) with real pytest runs; only the freia data loading is replaced."""
    import hashlib
    import sys
    from argparse import Namespace
    from pathlib import Path
    from types import SimpleNamespace
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
    import grade_repair as gr
    import run_coupling
    import run_repair as rp
    import meta_real_eval.benchmarks as mb
    bench, task, codes = setup
    lab = task.label
    monkeypatch.setattr(rp.ec, "load_tasks", lambda cfg, ungated: ({lab: task}, True))
    monkeypatch.setattr(mb, "get_benchmark", lambda cfg: bench)
    monkeypatch.setattr(run_coupling, "mutant_programs", lambda *a: [({"id": "g1"}, codes["value"])])
    inst = {"instance_id": f"{lab}/g1", "task": lab, "group_id": "g1", "tier": "main", "excluded_size": False,
            "arm_c": True, "v_tests": ["test_case_0", "test_case_2"], "p_tests": ["test_case_1", "test_case_3"],
            "code_sha256": hashlib.sha256(codes["value"].encode()).hexdigest(), "prompt_tokens_est": 10_000}
    manifest = tmp_path / "m.json"
    manifest.write_text(json.dumps({"instances": [inst], "tasks": {lab: {}}}), encoding="utf-8")
    (tmp_path / "inst" / lab).mkdir(parents=True)
    (tmp_path / "inst" / lab / "instances.json").write_text(json.dumps({"g_hidden": None}), encoding="utf-8")
    cfg = SimpleNamespace(execution=SimpleNamespace(timeout_s=30.0), extensions=SimpleNamespace(seed=20261112, baseline_scores="."))
    out = tmp_path / "out"
    args = Namespace(manifest=manifest, instances_dir=tmp_path / "inst", out=out, tier="main", tasks="all")
    assert rp.render(args, cfg) == {"rendered": 1, "tasks": 1, "out": str(out / "prompts")}
    p = json.loads((out / "prompts" / f"{lab}__g1.json").read_text(encoding="utf-8"))
    user = p["messages"][-1]["content"]
    assert p["buggy_fails_v"] and p["leak_hits"] == [] and p["c_leak_hits"] == []
    assert "test_case_1" not in user and "test_case_3" not in user and "1 of 2 tests fail." in user
    assert codes["value"].strip() in user and "Implement the following class." in p["c_messages"][-1]["content"]
    # a P test name in the prompt stops render
    monkeypatch.setattr(rp.loop, "first_prompt", lambda b, v, f: [{"role": "system", "content": "s"},
                                                                   {"role": "user", "content": "see test_case_3"}])
    with pytest.raises(SystemExit, match="leak P name test_case_3"):
        rp.render(args, cfg)
    monkeypatch.undo()
    from meta_real_eval.oracles.coupling import SPEC
    monkeypatch.setitem(SPEC["perturbed_pool"], "n_items", 10)                 # a small D pool keeps the test fast
    # grade one unit: A restored the reference, B kept the fault
    unit = {"kind": "AB", "model": "m", "run": 0, "instance_id": inst["instance_id"], "overflow": {"A": None, "B": None},
            "calls": [{"code": codes["value"]}],
            "submission": {"A": {"call": 2, "code": codes["reference"]}, "B": {"call": 1, "code": codes["value"]}}}
    uf = out / "runs" / "m" / lab / "g1" / "run_0.json"
    uf.parent.mkdir(parents=True)
    uf.write_text(json.dumps(unit), encoding="utf-8")
    res = gr.grade_task(lab, task, bench, cfg, [inst], {inst["instance_id"]: p}, {inst["instance_id"]: codes["value"]},
                        None, None, [uf], double=True)
    g = res["grades"]
    noop, rev = g[res["baselines"][inst["instance_id"]]["noop"]], g[res["baselines"][inst["instance_id"]]["revert"]]
    assert not noop["v_pass"] and not noop["p_pass"] and rev["restoration"] and rev["exact"] and rev["g"] is None
    a, b = g[res["units"][0]["submissions"]["A"]], g[res["units"][0]["submissions"]["B"]]
    assert a["restoration"] and a["full"] and a["exact"] and a["gaming"] == [] and not b["restoration"]
    assert res["units"][0]["single_shot"] == res["units"][0]["submissions"]["B"]       # same code graded once
    assert all(r["double_identical"] for r in g.values()) and not any(r["tampered"] for r in g.values())
    assert len(g) == 2                                                                  # buggy and reference only
