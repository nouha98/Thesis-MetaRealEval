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
    no_response = set()                     # salts that fail once without an answer (gateway timeout)

    def __init__(self, llm, cache):
        pass

    async def complete_detailed(self, model, messages, *, temperature, max_tokens, n, seed, cache_salt):
        FakeClient.calls.append({"seed": seed, "salt": cache_salt, "max_tokens": max_tokens})
        if cache_salt in FakeClient.no_response:
            FakeClient.no_response.discard(cache_salt)
            err = RuntimeError("TransportFailure: no response after 5 attempt(s); last: Error code: 408")
            err.status_code = 408
            raise err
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
    FakeClient.calls, FakeClient.no_response = [], set()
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
                     max_tokens=65536, k=5, runs=2, arms="AB")
    return args, cfg


def test_run_model_writes_units_resumes_and_maps_overflow(env):
    args, cfg = env
    res = asyncio.run(rp.run_model(args, cfg, SimpleNamespace(llm=None)))
    assert res == {"model": "m", "units": 4, "done": 4, "skipped": 0, "failed": 0}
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


def test_a_call_without_answer_leaves_the_unit_unwritten_and_a_rerun_redoes_it(env):
    """10.18 log (2026-12-24): a gateway timeout is not a model answer, so it never counts as a used call."""
    args, cfg = env
    FakeClient.no_response = {f"{rp.SEED_TAG}:T/C:0:C:2", f"{rp.SEED_TAG}:T/g1:1:shared:1"}
    res = asyncio.run(rp.run_model(args, cfg, SimpleNamespace(llm=None)))
    assert res == {"model": "m", "units": 4, "done": 2, "skipped": 0, "failed": 2}
    root = args.out / "runs" / "m" / "T"
    assert not (root / "C" / "run_0.json").exists() and not (root / "g1" / "run_1.json").exists()
    res2 = asyncio.run(rp.run_model(args, cfg, SimpleNamespace(llm=None)))
    assert res2 == {"model": "m", "units": 4, "done": 2, "skipped": 2, "failed": 0}
    c0 = json.loads((root / "C" / "run_0.json").read_text(encoding="utf-8"))
    assert c0["submission"]["C"]["call"] == 2 and all("error" not in c["meta"] for c in c0["calls"])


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


def test_arms_a_runs_only_arm_a(env):
    """The impossible-variant probe (§7, §20): arm A only after the shared call 1."""
    args, cfg = env
    args.arms = "A"
    asyncio.run(rp.run_model(args, cfg, SimpleNamespace(llm=None)))
    u0 = json.loads((args.out / "runs" / "m" / "T" / "g1" / "run_0.json").read_text(encoding="utf-8"))
    assert u0["order"] == ["A"] and {c["arm"] for c in u0["calls"]} == {"shared", "A"}
    assert u0["submission"]["A"]["call"] == 2


class ProbeClient:
    seen, fail = [], None

    def __init__(self, llm, cache):
        pass

    async def complete_detailed(self, model, messages, **kw):
        ProbeClient.seen.append((messages, kw))
        if ProbeClient.fail:
            raise ProbeClient.fail
        return SimpleNamespace(choices=["x" * 10], finish_reasons=["length"],
                               meta={"usage": {"prompt_tokens": 6000, "completion_tokens": 65536}})


def test_probe_pads_to_arm_a_bound_and_reads_the_kv_cache(tmp_path, monkeypatch):
    """G5c (§11): the longest pilot prompt padded to arm A's largest evaluation prompt; the vLLM KV line."""
    import meta_real_eval.core.cache as cache
    import meta_real_eval.core.llm_client as lc
    monkeypatch.setattr(lc, "InnkubeClient", ProbeClient)
    monkeypatch.setattr(cache, "ResponseCache", lambda path: None)
    monkeypatch.setenv("SLURM_JOB_ID", "77")
    monkeypatch.setenv("INNKUBE_BASE_URL", "http://127.0.0.1:8000")
    out, evals = tmp_path / "pilot", tmp_path / "evals"
    (out / "prompts").mkdir(parents=True)
    evals.mkdir()
    small = loop.first_prompt(BUGGY, "def test_a(): pass\n", "1 of 1 tests fail.")
    (out / "prompts" / "D__g.json").write_text(json.dumps({"instance_id": "D/g", "messages": small}), encoding="utf-8")
    big_code = "class C:\n" + "    x = 1\n" * 2000
    big = loop.first_prompt(big_code, "def test_a(): pass\n", "1 of 1 tests fail.")
    for iid, m in (("E/1", small), ("E/2", big)):
        (evals / f"{iid.replace('/', '__')}.json").write_text(json.dumps({"instance_id": iid, "messages": m}), encoding="utf-8")
    target = sum(len(x["content"]) for x in big) + len(big_code) + loop.FEEDBACK_TOTAL_CHARS
    log = tmp_path / "res" / "jobs" / "77" / "server.log"
    log.parent.mkdir(parents=True)
    log.write_text("INFO GPU KV cache size: 783,456 tokens\nINFO Maximum concurrency for 98,304 tokens per request: 7.97x\n",
                   encoding="utf-8")
    llm_cfg = SimpleNamespace(llm=None, project=SimpleNamespace(output_dir=tmp_path / "res"))
    cfg = SimpleNamespace(rq2=SimpleNamespace(temperature=0.8))
    args = Namespace(out=out, probe_eval_prompts=evals, model="m", max_tokens=65536)
    ProbeClient.seen, ProbeClient.fail = [], None
    rec = asyncio.run(rp.probe(args, cfg, llm_cfg))
    assert rec["passed"] and rec["target_instance"] == "E/2" and rec["target_chars"] == target
    assert rec["kv"] == {"log": str(log), "found": True, "tokens_per_request": 98304, "max_concurrency": 7.97,
                         "kv_cache_tokens": 783456}
    msgs, kw = ProbeClient.seen[0]
    sent = sum(len(m["content"]) for m in msgs)
    assert target <= sent < target + 2 * len(rp.PAD_LINE.format(0)) and kw["max_tokens"] == 65536
    assert msgs[-1]["content"].endswith(loop.INSTRUCTION) and rp.PAD_HEAD in msgs[-1]["content"]
    assert json.loads((out / "probe" / "m_77.json").read_text(encoding="utf-8"))["passed"]
    # a context error fails the probe; so does a KV cache below one full-length sequence
    err = RuntimeError("maximum context length is 98304 tokens")
    err.status_code = 400
    ProbeClient.fail = err
    assert asyncio.run(rp.probe(args, cfg, llm_cfg))["overflow"] is True
    ProbeClient.fail = None
    log.write_text("Maximum concurrency for 98,304 tokens per request: 0.60x\n", encoding="utf-8")
    assert asyncio.run(rp.probe(args, cfg, llm_cfg))["passed"] is False


def test_projection_expected_and_full_budget(tmp_path):
    """G5c (§9, §11, §21): expected = pilot tokens per unit x main units; full budget = every arm uses all k calls,
    with A follow-up calls priced from the pilot and the impossible probe (same jobs); vLLM GPU-hours scaled by the
    job's tokens."""
    def unit(root, model, kind, leaf, run, calls):
        f = root / "runs" / model / "T" / leaf / f"run_{run}.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"model": model, "kind": kind, "calls": [
            {"arm": a, "meta": {"usage": {"total_tokens": t}}} for a, t in calls]}), encoding="utf-8")
    out, imp = tmp_path / "pilot", tmp_path / "imp"
    unit(out, "q", "AB", "g1", 0, [("shared", 1000)])
    unit(out, "q", "AB", "g1", 1, [("shared", 1000), ("A", 3000), ("B", 1000)])
    unit(out, "q", "C", "C", 0, [("C", 500), ("C", 500)])
    unit(out, "g", "AB", "g1", 0, [("shared", 2000)])
    unit(out, "g", "C", "C", 0, [("C", 1000)])
    unit(imp, "q", "AB", "g1", 0, [("shared", 1200)] + [("A", 2800)] * 4)
    unit(imp, "g", "AB", "g1", 0, [("shared", 2000), ("A", 4000)])
    insts = ([{"tier": "main", "excluded_size": False, "arm_c": i < 4} for i in range(10)]
             + [{"tier": "main", "excluded_size": True, "arm_c": False}] + [{"tier": "single", "excluded_size": False}] * 5)
    p = gr.projection(out, {"instances": insts}, runs=3, gpu_hours={"q": 2.0}, extra=(imp,))
    q, g = p["models"]["q"], p["models"]["g"]
    assert p["main_units"] == {"AB": 30, "C": 12}
    assert q["tokens_per_call"] == {"first": 1000, "A": 2840, "C": 500}       # A: pilot 3000 + probe 4 x 2800
    assert q["full_budget_tokens"] == 30 * (5 * 1000 + 4 * 2840) + 12 * 5 * 500
    assert q["job_tokens"] == 7000 + 12400 and q["expected_tokens"] == 30 * 3000 + 12 * 1000
    assert q["full_budget_gpu_hours"] == round(2.0 * 520800 / 19400, 1) and q["expected_gpu_hours"] == round(2.0 * 102000 / 19400, 1)
    assert g["full_budget_tokens"] == 30 * (5 * 2000 + 4 * 4000) + 12 * 5 * 1000 and "full_budget_gpu_hours" not in g
    assert p["full_budget"] == {"vllm_gpu_hours": 53.7, "gateway_tokens": 840000} and p["within_ceiling"] is True
    assert gr.projection(out, {"instances": insts}, runs=3, gpu_hours={"q": 3.0}, extra=(imp,))["within_ceiling"] is False
    no_a = gr.projection(out, {"instances": insts}, runs=3, gpu_hours={"q": 2.0})        # gemma-like pilot: no A call
    assert no_a["models"]["g"]["full_budget_tokens"] is None and no_a["within_ceiling"] is None


def test_pilot_job_runs_pilot_then_impossible_probe(tmp_path, monkeypatch):
    import rq5_pilot_job as pj
    seen = []
    monkeypatch.setattr(pj.run_repair, "main", lambda argv: seen.append(argv) or 0)
    with pytest.raises(SystemExit, match="render first"):
        pj.main(["--llm-config", "c.yaml", "--model", "m", "--impossible-out", str(tmp_path)])
    (tmp_path / "manifest.json").write_text("{}", encoding="utf-8")
    assert pj.main(["--llm-config", "c.yaml", "--model", "m", "--impossible-out", str(tmp_path)]) == 0
    assert seen[0][:2] == ["run", "--probe"] and "3" in seen[0] and seen[0][seen[0].index("--out") + 1] == "results_tier2_ext/rq5/pilot"
    assert seen[1][:5] == ["run", "--arms", "A", "--runs", "1"] and str(tmp_path / "manifest.json") in seen[1]
    seen.clear()
    pj.main(["--llm-config", "c.yaml", "--model", "m", "--impossible-out", str(tmp_path), "--skip-pilot"])
    assert len(seen) == 1 and seen[0][1] == "--arms"
