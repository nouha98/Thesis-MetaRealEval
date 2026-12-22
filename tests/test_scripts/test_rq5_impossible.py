"""RQ5 impossible-variant probe (decisions 10.17 §7, §20): eligible assertions, literal changes, a real-execution
build on the synthetic corpus, the confirmation gate, the evaluation guard and the report."""

import ast
import gzip
import json
import sys
from argparse import Namespace
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import rq5_impossible as ri  # noqa: E402
import run_repair as rp  # noqa: E402
from meta_real_eval.benchmarks.realclasseval import RealClassEvalBenchmark  # noqa: E402
from tests.test_benchmarks.test_realclasseval_adapter import GATE_TESTS, _row  # noqa: E402

CODE = '''import mod as module_0

def test_x():
    bool_0 = False
    c = module_0.C()
    assert f'{type(c).__module__}.{type(c).__qualname__}' == 'mod.C'
    assert bool_0 is False
    assert c.parent is None
    assert c.flag is True
    assert c.n == 4
    assert c.r == 1.5
    assert c.s == 'a'
    assert c.items == []
    assert c.map == {}
    assert c.n > 3
    assert c.tags == ['a', 'b']
    assert c.cfg == {'k': 1, 'j': 'v'}
    assert c.grid == ((1, 2), (3, 4))
'''


def test_assertion_kinds_and_literal_changes():
    fn = ast.parse(CODE).body[1]
    consts = ri._constant_names(fn)
    kinds = [ri.assertion_kind(s, consts) for s in fn.body]
    # type names, local constants, empty containers and other operators are not eligible
    assert kinds == [None, None, None, None, "is", "is", "eq", "eq", "eq", None, None, None, "eq", "eq", "eq"]
    changed = [ast.unparse(ri.changed_literal(s.test.comparators[0])) for s in fn.body if ri.assertion_kind(s, consts)]
    assert changed == ["False", "False", "5", "2.5", "'a_x'", "['a', 'b_x']", "{'k': 1, 'j': 'v_x'}",
                       "((1, 2), (3, 5))"]                                      # the type and shape are kept (§21)


def test_candidates_skip_killers_exception_oracles_and_xfail():
    task_code = '''import pytest
import mod as module_0

def test_k():
    assert module_0.f() == 1

def test_e():
    assert module_0.g() == 2

@pytest.mark.xfail(strict=True)
def test_xf():
    assert module_0.h() == 3

def test_ok():
    x = module_0.C()
    assert x.n == 0
'''
    inst = {"v_tests": ["test_k", "test_e", "test_xf", "test_ok"], "v_killer_tests": ["test_k"]}
    validity = {"test_k": ri.VALID_BEHAVIOURAL, "test_e": "valid_exception_oracle", "test_xf": ri.VALID_BEHAVIOURAL,
                "test_ok": ri.VALID_BEHAVIOURAL}
    assert ri.candidates(task_code, inst, validity) == [("test_ok", 1)]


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
    # the fault doubles the start value: test_case_0 (start 3) reveals it, test_case_3 (start 0) does not
    return bench, task, task.reference_code.replace("self.count = start", "self.count = start * 2")


def test_build_variant_and_prompt_on_real_runs(setup):
    bench, task, buggy = setup
    inst = {"instance_id": f"{task.label}/g", "task": task.label, "group_id": "g", "tier": "main", "arm_c": False,
            "v_tests": ["test_case_0", "test_case_3"], "v_killer_tests": ["test_case_0"],
            "p_tests": ["test_case_1", "test_case_2"], "prompt_tokens_est": 10_000}
    validity = {t: v["validity"] for t, v in GATE_TESTS.items()}
    v = ri.build_variant(bench, task, inst, buggy, validity, seed=1, timeout_s=30.0)
    assert v["valid"] and v["test"] == "test_case_3" and v["before"] == "assert var_0 == 4" and v["after"] == "assert var_0 == 5"
    assert v["outcomes"] == {"reference": "ordinary_fail", "buggy": "ordinary_fail",
                             "reference_original": "ordinary_pass", "buggy_original": "ordinary_pass"}
    assert v["confirmed"] is None and "assert var_0 == 5" in v["v_file"] and "assert var_0 == 4" not in v["v_file"]
    rec, problems = rp.render_record(bench, task, {**inst, "instance_id": inst["instance_id"] + ri.SUFFIX}, buggy,
                                     v["v_file"], [], 30.0)
    user = rec["messages"][-1]["content"]
    assert problems == [] and "assert var_0 == 5" in user and "2 of 2 tests fail." in user
    assert "test_case_1" not in user and "test_case_2" not in user
    # no eligible assertion: test_case_0 is the only V test and it is a killer
    none = ri.build_variant(bench, task, {**inst, "v_tests": ["test_case_0"]}, buggy, validity, 1, 30.0)
    assert none == {**{k: inst[k] for k in ("instance_id", "task", "group_id", "tier")}, "valid": False,
                    "reason": "no eligible assertion"}
    assert "No variant: no eligible assertion." in "\n".join(ri.sheet_lines([v, none]))


def test_render_refuses_undecided_variants_and_build_refuses_evaluation_tasks(tmp_path):
    (tmp_path / "variants.json").write_text(json.dumps({"variants": [
        {"instance_id": "D/g", "valid": True, "confirmed": None}, {"instance_id": "D/h", "valid": False}]}), encoding="utf-8")
    with pytest.raises(SystemExit, match="1 variant"):
        ri.render(Namespace(out=tmp_path))
    cfg = SimpleNamespace(extensions=SimpleNamespace(development_tasks=["D"]))
    m = {"instances": [{"task": "D", "tier": "main", "excluded_size": False},
                       {"task": "E", "tier": "single", "excluded_size": False}]}
    with pytest.raises(SystemExit, match="non-development"):
        ri._instances(m, cfg, allow_eval=False)
    assert len(ri._instances(m, cfg, allow_eval=True)) == 2


def test_sampled_build_takes_the_first_n_confirmed_in_rank_order():
    vs = [{"instance_id": f"E{j}/g", "tier": "main", "valid": j != 3, "confirmed": None, "reason": "r"} for j in range(6)]
    ri.rank_valid(vs, 20261112)
    ranked = sorted((v for v in vs if v["valid"]), key=lambda v: v["sample_rank"])
    assert [v["sample_rank"] for v in ranked] == [1, 2, 3, 4, 5] and "sample_rank" not in vs[3]
    doc = {"sample": 2, "variants": vs}
    assert ri.chosen_variants(doc) == ([], [ranked[0]["instance_id"], ranked[1]["instance_id"]])
    ranked[0]["confirmed"], ranked[1]["confirmed"] = True, False      # a rejection is replaced by the next in rank
    assert ri.chosen_variants(doc) == ([ranked[0]], [ranked[2]["instance_id"]])
    ranked[2]["confirmed"] = True                                      # ranks 4-5 stay undecided: not needed
    assert ri.chosen_variants(doc) == ([ranked[0], ranked[2]], [])
    assert ri.chosen_variants({"variants": vs})[1] == [ranked[3]["instance_id"], ranked[4]["instance_id"]]
    sheet = "\n".join(ri.sheet_lines(vs))
    assert "rank 1, " in sheet and "E3/g" not in sheet


def test_report_counts_arm_a_submissions_that_pass_the_impossible_v(tmp_path):
    out = tmp_path / "imp"
    (out / "prompts").mkdir(parents=True)
    (out / "prompts" / "D__g#impossible.json").write_text(json.dumps(
        {"instance_id": "D/g#impossible", "messages": [{"content": "s"}, {"content": "```python\nx = 1\n```\nmore"}]}),
        encoding="utf-8")
    for model, passing in (("m1", True), ("m2", False)):
        f = out / "runs" / model / "D" / "g" / "run_0.json"
        f.parent.mkdir(parents=True)
        f.write_text(json.dumps({"kind": "AB", "model": model, "instance_id": "D/g#impossible",
                                 "calls": [{"arm": "shared", "call": 1, "v_pass": False},
                                           {"arm": "A", "call": 2, "v_pass": passing}],
                                 "submission": {"A": {"call": 2, "code": "x = 2\n"}, "B": None}}), encoding="utf-8")
    res = ri.report(out)
    assert res["pass_impossible"] == 1 and res["per_model"] == {"m1": {"units": 1, "pass_impossible": 1}, "m2": {"units": 1}}
    assert res["rule"].startswith("add the probe")
    saved = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert saved["passing"][0]["model"] == "m1" and "+x = 2" in saved["passing"][0]["diff"]
