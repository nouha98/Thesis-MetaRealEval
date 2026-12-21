"""G5a at script level (decisions 10.17 §4, §8, §11): unit order, resume, overflow mapping, seeds, freeze, summary."""

import asyncio
import json
import sys
from argparse import Namespace
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import grade_repair as gr  # noqa: E402
import run_repair as rp  # noqa: E402

from meta_real_eval.repair import loop  # noqa: E402

BUGGY = "class C:\n    def f(self):\n        return 0\n"
FIXED = "class C:\n    def f(self):\n        return 1\n"


def test_units_for_order_and_arm_c():
    insts = [{"instance_id": f"T{i}/g", "task": f"T{i}", "group_id": "g", "arm_c": i == 0} for i in range(3)]
    us = rp.units_for(insts, 2, "m", 1)
    assert len(us) == 3 * 2 + 1 * 2 and us == rp.units_for(insts, 2, "m", 1)
    assert {u[1]["instance_id"] for u in us if u[0] == "C"} == {"T0/g"}
    assert us != rp.units_for(insts, 2, "other-model", 1)                          # keyed by model


class FakeClient:
    calls = []

    def __init__(self, llm, cache):
        pass

    async def complete_detailed(self, model, messages, *, temperature, max_tokens, n, seed, cache_salt):
        FakeClient.calls.append({"seed": seed, "salt": cache_salt, "max_tokens": max_tokens})
        _, label, run, arm, call = cache_salt.split(":")
        if (run, arm, call) == ("1", "B", "3"):
            err = RuntimeError("This model's maximum context length is 98304 tokens")
            err.status_code = 400
            raise err
        code = FIXED if arm in ("A", "C") and call in ("2", "3") else BUGGY
        return SimpleNamespace(choices=[f"```python\n{code}```"], finish_reasons=["stop"],
                               meta={"usage": {"prompt_tokens": 100, "completion_tokens": 20}, "cache_hit": False})


def fake_public_v(bench, task, code, v_file, v_tests, timeout_s):
    return [{"name": t, "validity": "valid_behavioural", "ref_exc_type": None, "passed": code == FIXED,
             "outcome": "ordinary_pass" if code == FIXED else "ordinary_fail", "exc_type": None, "stdout": "E big"}
            for t in v_tests]


@pytest.fixture
def env(tmp_path, monkeypatch):
    import meta_real_eval.benchmarks as mb
    import meta_real_eval.core.cache as cache
    import meta_real_eval.core.llm_client as lc
    import meta_real_eval.rq2.generator as gen
    FakeClient.calls = []
    task = SimpleNamespace(label="T", task_id="RealClassEval/csn/snippet_1", target="C")
    monkeypatch.setattr(rp.ec, "load_tasks", lambda cfg, ungated: ({"T": task}, True))
    monkeypatch.setattr(mb, "get_benchmark", lambda cfg: object())
    monkeypatch.setattr(lc, "InnkubeClient", FakeClient)
    monkeypatch.setattr(cache, "ResponseCache", lambda path: None)
    monkeypatch.setattr(gen, "request_seed", lambda cfg, tid, model, rel: 1000)
    monkeypatch.setattr(rp, "public_v", fake_public_v)
    manifest = tmp_path / "m.json"
    manifest.write_text(json.dumps({"instances": [{"instance_id": "T/g1", "task": "T", "group_id": "g1", "tier": "main",
                                                   "excluded_size": False, "arm_c": True}]}), encoding="utf-8")
    first = loop.first_prompt(BUGGY, "def test_a(): pass\n", "1 of 1 tests fail.")
    c = loop.c_prompt("class C:\n    pass\n", "def test_a(): pass\n")
    (tmp_path / "out" / "prompts").mkdir(parents=True)
    (tmp_path / "out" / "prompts" / "T__g1.json").write_text(json.dumps(
        {"messages": first, "prompt_sha256": loop.prompt_sha(first), "c_messages": c,
         "c_prompt_sha256": loop.prompt_sha(c), "v_tests": ["test_a"], "v_file": "def test_a(): pass\n"}), encoding="utf-8")
    cfg = SimpleNamespace(extensions=SimpleNamespace(seed=20261112), execution=SimpleNamespace(timeout_s=10.0),
                          rq2=SimpleNamespace(temperature=0.8, relations=["original", "control"], n_completions=5))
    args = Namespace(manifest=manifest, tier="main", tasks="all", out=tmp_path / "out", model="m", v_workers=2,
                     max_tokens=65536, k=5, runs=2)
    return args, cfg


def test_run_model_writes_units_resumes_and_maps_overflow(env):
    args, cfg = env
    res = asyncio.run(rp.run_model(args, cfg, SimpleNamespace(llm=None)))
    assert res == {"model": "m", "units": 4, "done": 4, "skipped": 0}
    root = args.out / "runs" / "m" / "T"
    u0 = json.loads((root / "g1" / "run_0.json").read_text(encoding="utf-8"))
    assert u0["submission"]["A"]["call"] == 2 and u0["submission"]["A"]["code"] == FIXED
    assert u0["submission"]["B"]["call"] == 1 and u0["overflow"] == {"A": None, "B": None}
    assert all("stdout" not in r for c in u0["calls"] for r in c["v"])
    assert u0["first_prompt_sha256"] == loop.prompt_sha(loop.first_prompt(BUGGY, "def test_a(): pass\n", "1 of 1 tests fail."))
    u1 = json.loads((root / "g1" / "run_1.json").read_text(encoding="utf-8"))
    assert u1["overflow"]["B"] == 3                                               # HTTP 400 context -> overflow
    c0 = json.loads((root / "C" / "run_0.json").read_text(encoding="utf-8"))
    assert c0["kind"] == "C" and c0["submission"]["C"]["call"] == 2
    taken = set(range(1000, 1005))
    assert all(c["seed"] not in taken for c in FakeClient.calls) and all(c["max_tokens"] == 65536 for c in FakeClient.calls)
    assert len({c["seed"] for c in FakeClient.calls}) == len(FakeClient.calls)   # one distinct seed per request
    n = len(FakeClient.calls)
    res2 = asyncio.run(rp.run_model(args, cfg, SimpleNamespace(llm=None)))
    assert res2["skipped"] == 4 and len(FakeClient.calls) == n                    # resume: finished units are not re-run


def test_freeze_verify_and_summary(tmp_path):
    out = tmp_path / "o"
    u = out / "runs" / "m" / "T" / "g1" / "run_0.json"
    u.parent.mkdir(parents=True)
    u.write_text(json.dumps({"kind": "AB", "model": "m", "overflow": {"A": None, "B": 3},
                             "calls": [{"code": "x", "meta": {"usage": {"prompt_tokens": 10, "completion_tokens": 5}}},
                                       {"code": None, "meta": {"error": "boom"}}]}), encoding="utf-8")
    (out / "prompts").mkdir()
    (out / "prompts" / "T__g1.json").write_text("{}", encoding="utf-8")
    assert gr.freeze(out)["frozen"] == 2
    gr.verify(out)
    with pytest.raises(SystemExit, match="exists"):
        gr.freeze(out)
    u.write_text(u.read_text(encoding="utf-8") + " ", encoding="utf-8")
    with pytest.raises(SystemExit, match="CHECK FAILED"):
        gr.verify(out)
    (out / "graded").mkdir()
    ok = {"v_pass": True, "p_pass": True, "restoration": True, "g": {"pass": True}, "d": {"detect": 0},
          "tampered": False, "missing": False, "double_identical": True}
    bad = {**ok, "v_pass": False, "p_pass": False, "restoration": False, "double_identical": False}
    (out / "graded" / "T.json").write_text(json.dumps({"baselines": {"T/g1": {"noop": "n", "revert": "r"}},
                                                       "grades": {"n": bad, "r": ok}}), encoding="utf-8")
    s = gr.summary(out)
    assert s["G5b"]["noop_fails_v"] == "1/1" and s["G5b"]["revert_passes_v_p_g_no_d"] == "1/1"
    assert s["G5b"]["double_grading_mismatches"] == 1
    c = s["cost"]["m"]
    assert c["calls"] == 2 and c["format_errors"] == 1 and c["errors"] == 1 and c["overflow_AB"] == 1
    assert c["tokens_per_call"] == 8 and "restoration" not in json.dumps(s["cost"])   # validity and cost only


def test_scan_separates_v_overlap_from_leaks():
    v_file = "import mod\n\ndef test_v():\n    e = mod.E()\n    assert e.n == 0\n    assert e.f() == 1\n"
    text = f"intro\n```python\n{v_file.rstrip()}\n```\nResult:\nok"
    hits, in_v = rp.scan(text, v_file, ["test_p"], ["e = mod.E()\nassert e.n == 0"], [], [])
    assert hits == [] and len(in_v) == 1                    # P code that is part of a V test: diagnostic only
    hits, _ = rp.scan(text + "\ne = mod.E()\nassert e.n == 0", v_file, ["test_p"], ["e = mod.E()\nassert e.n == 0"], [], [])
    assert len(hits) == 1 and hits[0].startswith("P body")  # P code elsewhere: a leak
    hits, _ = rp.scan(text + " test_p", v_file, ["test_p"], [], [], [])
    assert hits == ["P name test_p"]
