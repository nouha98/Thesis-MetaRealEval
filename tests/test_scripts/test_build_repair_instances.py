"""RQ5 Phase 3 instance build (decisions 10.17 §2, §6, §14-§15): rules, timeout re-run, wiring, combine checks."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import build_repair_instances as bri  # noqa: E402

BEH, EXC = "valid_behavioural", "valid_exception_oracle"
P, F, T = ({"outcome": "ordinary_pass", "passed": True}, {"outcome": "ordinary_fail", "passed": False},
           {"outcome": "timeout", "passed": False})

TESTS = '''import pytest
import mod as module_0

def helper():
    return 1

def test_a():
    assert module_0.C(1).f(2) == 3

def test_b():
    assert module_0.C(1).f(5) == 6

def test_c():
    assert module_0.C(2).g() == 0

def test_d():
    with pytest.raises(ValueError):
        module_0.C(-1)
'''


def test_classify_runs():
    assert bri.classify_runs([F] * 5) == "kill"
    assert bri.classify_runs([P] * 5) == "pass"
    assert bri.classify_runs([T] * 5) == "timeout"
    assert bri.classify_runs([F] * 4 + [T]) == "flaky"            # a timeout is never a kill
    assert bri.classify_runs([F] * 4 + [P]) == "flaky"
    assert bri.classify_runs([F] * 4 + [{"outcome": "missing", "passed": False}]) == "missing"
    # an exception-oracle test with the wrong type: string says expected_exception, exact scoring fails -> kill
    assert bri.classify_runs([{"outcome": "expected_exception", "passed": False}] * 5) == "kill"


def test_split_units_partition_and_killer_sides():
    for k in (1, 2, 3, 4, 5):
        ks, os_ = [f"k{i}" for i in range(k)], [f"o{i}" for i in range(4)]
        v, p = bri.split_units(20261112, "T", "g", ks, os_)
        assert v | p == set(ks + os_) and not v & p
        kv, kp = len(v & set(ks)), len(p & set(ks))
        assert (kv, kp) == ((1, 0) if k == 1 else (k // 2, k - k // 2))
        assert abs(len(v - set(ks)) - len(p - set(ks))) <= 1          # the others alternate
    assert bri.split_units(1, "T", "g", ["a", "b"], ["c"]) == bri.split_units(1, "T", "g", ["b", "a"], ["c"])


def test_subset_test_file_keeps_helpers_and_only_listed_tests():
    out = bri.subset_test_file(TESTS, {"test_b", "test_d"})
    assert "def helper" in out and "import mod as module_0" in out
    assert "def test_b" in out and "def test_d" in out
    assert "def test_a" not in out and "def test_c" not in out


def _units():
    names = ["test_a", "test_b", "test_c", "test_d"]
    unit_of, skel_of, _ = bri.test_units(TESTS, names)
    return {n: (EXC if n == "test_d" else BEH) for n in names}, unit_of, skel_of


def test_build_instance_tiers_split_and_diagnostics():
    valid, unit_of, skel_of = _units()
    g = {"source": "operator"}
    main = bri.build_instance(7, "T", "g1", g, valid, unit_of, skel_of,
                              {"test_a": "kill", "test_b": "kill", "test_c": "pass", "test_d": "flaky"})
    assert main["tier"] == "main" and main["killer_units"] == 2 and main["flaky_tests"] == ["test_d"]
    assert len(main["v_killer_tests"]) == 1 and len(main["p_killer_tests"]) == 1
    assert main["structurally_distinct"] is False          # test_a / test_b differ only in literals
    assert main["crash_fault"] is False
    assert sorted(main["v_tests"] + main["p_tests"]) == sorted(valid)
    distinct = bri.build_instance(7, "T", "g2", g, valid, unit_of, skel_of,
                                  {"test_a": "kill", "test_b": "pass", "test_c": "kill", "test_d": "pass"})
    assert distinct["structurally_distinct"] is True
    single = bri.build_instance(7, "T", "g3", g, valid, unit_of, skel_of,
                                {"test_a": "pass", "test_b": "pass", "test_c": "kill", "test_d": "pass"})
    assert single["tier"] == "single" and single["v_killer_tests"] == ["test_c"] and single["p_killer_tests"] == []
    assert single["structurally_distinct"] is None
    none = bri.build_instance(7, "T", "g4", g, valid, unit_of, skel_of, {t: "pass" for t in valid})
    assert none["tier"] is None and "v_tests" not in none
    crash = bri.build_instance(7, "T", "g5", g, valid, unit_of, skel_of, {t: "kill" for t in valid})
    assert crash["crash_fault"] is True and crash["visibility_v"] == 1.0


def test_p_strength_and_p_informative():
    valid = {"a": BEH, "b": BEH, "c": EXC}
    inst = {"group_id": "g", "v_tests": ["a"], "p_tests": ["b", "c"]}
    assert bri.p_strength(["b", "c"], {"x": {"b"}, "y": {"a"}, "z": set()}) == pytest.approx(1 / 3)
    assert bri.p_strength(["b"], {}) is None
    classes = {"g": {"a": "kill", "b": "kill", "c": "pass"},
               "x": {"a": "pass", "b": "kill", "c": "pass"},        # passes V, fails P -> informative
               "y": {"a": "flaky", "b": "kill", "c": "pass"}}       # flaky on V does not count as passing V
    sols = [{"p_outcomes": {"a": "ordinary_pass", "b": "ordinary_pass", "c": "unexpected_pass"}},
            {"p_outcomes": {"a": "ordinary_pass", "b": "ordinary_pass", "c": "expected_exception"}},
            {"p_outcomes": {"a": "ordinary_pass", "b": "timeout", "c": "expected_exception"}}]
    r = bri.p_informative(inst, classes, sols, valid)
    assert r == {"flag": True, "fault_groups": 1, "solutions": 1}
    assert bri.p_informative(inst, {"g": classes["g"]}, sols[1:], valid)["flag"] is False


def test_scenario_key_normalises_the_test_alias():
    contract = {"class_name": "C"}
    a = bri.scenario_key({"steps": [{"src": "m.C(1)"}, {"src": "obj.m.x(m.K)"}]}, contract, "m")
    assert a == ("module_0.C(1)", "obj.m.x(module_0.K)")
    assert bri.scenario_key({"steps": [{"src": "module_0.C(1)"}]}, contract, "module_0") == ("module_0.C(1)",)


def test_run_jobs_reruns_a_timeout_once_and_the_rerun_counts(monkeypatch):
    calls = {"n": 0}

    def fake_init(cfg, task, codes, timeout_s):
        pass

    def fake_run_one(job):
        calls["n"] += 1
        prog, test = job
        if test == "slow" and calls["n"] <= 2:
            return dict(T)
        return dict(F if prog == "mut" else P)
    monkeypatch.setattr(bri, "_init", fake_init)
    monkeypatch.setattr(bri, "_run_one", fake_run_one)
    res = bri.run_jobs(None, None, {}, [("mut", "slow"), ("mut", "fast")], 1.0, workers=1)
    assert res[0]["outcome"] == "ordinary_fail" and res[0]["rerun_after_timeout"] is True
    assert res[1]["outcome"] == "ordinary_fail" and "rerun_after_timeout" not in res[1]


def test_run_task_wiring(monkeypatch):
    """run_task with fakes for the freia-only parts: candidates, verdicts, tiers, selection, covariates."""
    import run_coupling
    import run_witness
    import meta_real_eval.benchmarks as mb
    import meta_real_eval.rq2.evaluator as ev
    valid = {"test_a": BEH, "test_b": BEH, "test_c": BEH, "test_d": EXC}
    task = SimpleNamespace(test_code=TESTS, reference_code="class C: pass\n",
                           meta={"tests": {n: {"validity": v} for n, v in valid.items()} | {"test_x": {"validity": "invalid"}}})
    groups = {"T": {"g_main": {"source": "operator", "members": []}, "g_main2": {"source": "operator", "members": []},
                    "g_single": {"source": "llm_whole", "members": []}, "g_pass": {"source": "llm_whole", "members": []},
                    "g_mixed": {"source": "mixed", "members": []}, "g_tout": {"source": "operator", "members": []}}}
    kills = {"g_main": {"test_a", "test_c"}, "g_main2": {"test_a", "test_c"}, "g_single": {"test_b"}, "g_mixed": {"test_a"}}
    codes = {g: f"# {g}\nclass C: pass\n" for g in groups["T"]}
    monkeypatch.setattr(run_coupling, "mutant_programs", lambda *a: [
        ({"id": g, "models": ["m1"] if g == "g_single" else [], "representative": g}, codes[g]) for g in groups["T"]])
    monkeypatch.setattr(run_witness, "contract_for", lambda lab: (_ for _ in ()).throw(SystemExit("no contract")))
    monkeypatch.setattr(mb, "get_benchmark", lambda cfg: SimpleNamespace(mutation_source=lambda t: "class C:\n    def f(self): pass\n"))
    monkeypatch.setattr(ev, "_warm_up", lambda *a: None)
    seen = []

    def fake_jobs(cfg, task_, codes_, jobs, timeout_s, workers):
        seen.extend(jobs)
        return [dict(F) if prog != "reference" and test in kills.get(prog, set()) else dict(P) for prog, test in jobs]
    monkeypatch.setattr(bri, "run_jobs", fake_jobs)
    det = {"programs": [{"kind": "reference", "id": "reference", "p_passed_all": True},
                        {"kind": "mutant", "id": "g_main", "p_passed_all": False, "p_outcomes": {"test_a": "ordinary_fail"}},
                        {"kind": "mutant", "id": "g_main2", "p_passed_all": False, "p_outcomes": {"test_a": "ordinary_fail"}},
                        {"kind": "mutant", "id": "g_single", "p_passed_all": False, "p_outcomes": {"test_b": "ordinary_fail"}},
                        {"kind": "mutant", "id": "g_pass", "p_passed_all": True, "p_outcomes": {"test_a": "ordinary_pass"}},
                        {"kind": "mutant", "id": "g_mixed", "p_passed_all": False, "p_outcomes": {"test_a": "ordinary_fail"}},
                        {"kind": "mutant", "id": "g_tout", "p_passed_all": False, "p_outcomes": {n: "timeout" for n in valid}},
                        {"kind": "solution", "id": "s1", "p_outcomes": {"test_a": "ordinary_pass", "test_b": "ordinary_pass",
                                                                         "test_c": "ordinary_fail", "test_d": "expected_exception"}}]}
    cfg = SimpleNamespace(extensions=SimpleNamespace(seed=20261112), execution=SimpleNamespace(timeout_s=10.0))
    split = {g: "held_out" for g in groups["T"]}
    out = bri.run_task("T", task, cfg, groups, split, Path("."), det, None, {"pool_size": 40, "max_calls": 6}, True, 1)
    assert out["excluded"] is None
    assert set(out["candidates"]) == {"g_main", "g_main2", "g_single"}           # no mixed, no timeout, no passed-P
    assert {p for p, _ in seen} == {"reference", "g_main", "g_main2", "g_single"}
    assert sum(p == "reference" for p, _ in seen) == 2 * len(valid) and sum(p == "g_main" for p, _ in seen) == 5 * len(valid)
    assert out["groups_with_verdict"] == 4                                       # g_main, g_main2, g_single, g_pass
    by_tier = {i["tier"]: i for i in out["instances"]}
    assert set(by_tier) == {"main", "single"} and len(out["instances"]) == 2     # <= 1 per source and tier
    m = by_tier["main"]
    assert m["group_id"] in ("g_main", "g_main2") and m["eligible_in_tier_source"] == ["g_main", "g_main2"]
    assert m["arm_c"] is True and by_tier["single"]["arm_c"] is False
    assert m["g_tier"] == "no-G" and m["excluded_size"] is False
    assert m["p_strength_n"] == 3                                                # the other three groups with a verdict
    assert by_tier["single"]["models"] == ["m1"]
    assert all(not i["primary_d3"] for i in out["instances"])
    # a reference failure in the isolated check excludes the task
    monkeypatch.setattr(bri, "run_jobs", lambda c, t, cd, jobs, ts, w: [dict(F) if p == "reference" else dict(P) for p, _ in jobs])
    assert bri.run_task("T", task, cfg, groups, split, Path("."), det, None, {}, True, 1)["excluded"].startswith("the reference")
    # a runner error (no outcome) stops the task loudly instead of excluding it
    monkeypatch.setattr(bri, "run_jobs", lambda c, t, cd, jobs, ts, w: [{"outcome": "missing", "passed": False,
                                                                       "error": "TypeError: boom"} for _ in jobs])
    with pytest.raises(RuntimeError, match="no outcome.*boom"):
        bri.run_task("T", task, cfg, groups, split, Path("."), det, None, {}, True, 1)
    det_c1 = {"programs": [{"kind": "reference", "id": "reference", "p_passed_all": False}]}
    assert "C1" in bri.run_task("T", task, cfg, groups, split, Path("."), det_c1, None, {}, True, 1)["excluded"]


def test_combine_checks_and_summary():
    valid, unit_of, skel_of = _units()
    inst = bri.build_instance(7, "T", "g1", {"source": "operator"}, valid, unit_of, skel_of,
                              {"test_a": "kill", "test_c": "kill", "test_b": "pass", "test_d": "pass"})
    inst.update(instance_id="T/g1", side="held_out", g_tier="no-G", arm_c=True, excluded_size=False, primary_d3=True,
                p_strength=0.5, p_informative={"flag": False}, prompt_tokens_est=900)
    tf = {"task": "T", "c1": True, "excluded": None, "reference_check": {"failing_tests": []}, "groups_with_verdict": 3,
          "g_hidden": None, "valid_tests": valid, "units": unit_of,
          "candidates": {"g1": {"classes": {"test_a": "kill", "test_c": "kill", "test_b": "pass", "test_d": "pass"},
                                "tier": "main", "source": "operator", "runs": {}}},
          "instances": [inst]}
    res = bri.combine([tf], {"tasks": [{"task": "T", "C1": True, "C4": True}, {"task": "U", "C1": True, "C4": True}]})
    s = res["summary"]
    assert s["main_tier_tasks"] == 1 and s["instances"]["main"] == 1 and s["vs_phase2"]["lost"] == ["U"]
    assert s["test_classes_in_candidates"] == {"kill": 2, "pass": 2}
    bad = {**inst, "p_tests": inst["p_tests"] + inst["v_tests"][:1]}
    with pytest.raises(SystemExit, match="CHECK FAILED"):
        bri.combine([{**tf, "instances": [bad]}])
    no_p_killer = {**inst, "p_killer_tests": []}
    with pytest.raises(SystemExit, match="killer in both"):
        bri.combine([{**tf, "instances": [no_p_killer]}])


def test_g_hidden_dedup_reference_check_and_tier(monkeypatch):
    import meta_real_eval.benchmarks.detection as det
    import meta_real_eval.benchmarks.strategies as strat

    def sc(sid, *srcs):
        return {"scenario_id": sid, "steps": [{"src": s} for s in srcs], "meta": None}

    gen = [{"scenario": sc("gen_0", "module_0.C(1)", "obj.f(1)"), "domain": "valid"},     # in the coupling pool
           {"scenario": sc("gen_1", "module_0.C(2)", "obj.f(2)"), "domain": "valid"},     # a stored witness
           {"scenario": sc("gen_2", "module_0.C(3)", "obj.f(3)"), "domain": "valid"},     # equals a P scenario
           {"scenario": sc("gen_3", "module_0.C(4)", "obj.f(4)"), "domain": "valid"},     # fresh
           {"scenario": sc("gen_4", "module_0.C(5)", "obj.f(5)"), "domain": "domain_uncertain"}]
    ctx = {"support": {"supported": True, "reasons": []}, "settings": {"pool_size": 120},
           "pools": {"p": {"alias": "m", "entries": [{"scenario": sc("p0", "m.C(3)", "obj.f(3)")}]},
                     "gen": {"header": "import mod as module_0\n", "alias": "module_0", "entries": gen}}}
    monkeypatch.setattr(det, "prepare_primary", lambda *a, **k: ctx)
    monkeypatch.setattr(strat, "generate_scenarios",
                        lambda c, n, s, mc: [sc("x", "module_0.C(1)", "obj.f(1)")] if n == 120 else [])
    seen_pools = []

    def fake_cells(gctx, code):
        seen_pools.append(sorted(gctx["tests"]))
        return {"detect": ["gen:gen_3"] if code == "bad" else [], "masked": [], "import_error": False}
    monkeypatch.setattr(det, "primary_cells", fake_cells)
    task = SimpleNamespace(reference_code="ref", meta={})
    wit = {"groups": [{"witness": {"steps": [{"src": "module_0.C(2)"}, {"src": "obj.f(2)"}]}}]}
    contract = {"class_name": "C"}
    out = bri.g_hidden("T", task, contract, False, 20261112, {"pool_size": 40, "max_calls": 6}, wit,
                       {"g_bad": "bad", "g_ok": "ok"})
    assert out["supported"] and out["valid"] == 4 and out["kept"] == 1 and out["removed_by_dedup"] == 3
    assert seen_pools[0] == ["gen:gen_3"]                                        # G = the fresh scenario only
    assert out["detection"]["g_bad"]["detect"] == 1 and out["detection"]["g_ok"]["detect"] == 0
    assert all("meta" not in e["scenario"] for e in out["pool"]["entries"])
    monkeypatch.setattr(det, "primary_cells", lambda gctx, code: {"detect": ["gen:gen_3"], "masked": [], "import_error": False})
    bad_ref = bri.g_hidden("T", task, contract, False, 20261112, {"pool_size": 40, "max_calls": 6}, wit, {"g": "x"})
    assert bad_ref["supported"] is False and "reference" in bad_ref["reasons"][0]


def test_isolated_runs_execute_for_real_with_the_exact_scoring(tmp_path, monkeypatch):
    """Real pytest runs (no fake runner) on the adapter tests' synthetic corpus: the reference passes every
    valid test alone; a wrong exception type is a kill although its outcome string is expected_exception."""
    import gzip
    import json
    from meta_real_eval.benchmarks.realclasseval import RealClassEvalBenchmark
    from tests.test_benchmarks.test_realclasseval_adapter import GATE_TESTS, _row
    corpus, manifest = tmp_path / "corpus.jsonl.gz", tmp_path / "manifest.json"
    with gzip.open(corpus, "wt", encoding="utf-8") as f:
        f.write(json.dumps(_row("csn", 1)) + "\n")
    manifest.write_text(json.dumps({"tasks": [{"task_id": "RealClassEval/csn/snippet_1", "split": "csn",
                                               "status": "accepted", "task_index": 0, "tests": GATE_TESTS,
                                               "scenarios": {"excluded": {}}}]}), encoding="utf-8")
    bench = RealClassEvalBenchmark(corpus_path=corpus, manifest_path=manifest)
    task = bench.load_tasks()[0]
    ref = task.reference_code
    codes = {"reference": ref,
             "value": ref.replace('raise ValueError("negative")', 'raise KeyError("negative")'),
             "type_only": ref.replace("        if n < 0:", '        if not isinstance(n, int):\n'
                                      '            raise KeyError("type")\n        if n < 0:')}
    monkeypatch.setattr(bri, "_init", lambda cfg, t, c, ts: bri._W.update(bench=bench, task=t, codes=c, timeout_s=ts))
    valid = sorted(n for n, v in GATE_TESTS.items() if v["validity"] in bri.SUCCESS)
    jobs = [(p, n) for p in codes for n in valid]
    by = dict(zip(jobs, bri.run_jobs(None, task, codes, jobs, 30.0, workers=1)))
    assert all(by[("reference", n)]["passed"] for n in valid)
    assert all(r["outcome"] != "missing" for r in by.values())
    assert not by[("value", "test_case_1")]["passed"] and by[("value", "test_case_0")]["passed"]
    tc2 = by[("type_only", "test_case_2")]
    assert tc2["outcome"] == "expected_exception" and not tc2["passed"]           # invisible in Phase 2
    assert bri.classify_runs([tc2] * 5) == "kill"


def test_merge_prefix_units_puts_a_test_and_its_extension_in_one_unit():
    code = '''import mod as module_0

def test_short():
    e = module_0.E()
    assert e.n == 0

def test_long():
    e = module_0.E()
    assert e.n == 0
    assert e.f() == 1

def test_other():
    e = module_0.E()
    assert e.f() == 2
'''
    names = ["test_short", "test_long", "test_other"]
    unit_of, skel_of, _ = bri.test_units(code, names)
    assert len(set(unit_of.values())) == 3
    new_of, skels = bri.merge_contained_units(code, unit_of, skel_of)
    assert new_of["test_short"] == new_of["test_long"] != new_of["test_other"]
    assert new_of["test_short"] == min(unit_of["test_short"], unit_of["test_long"])          # deterministic id
    assert sorted(skels[new_of["test_long"]]) == sorted({skel_of[unit_of["test_short"]], skel_of[unit_of["test_long"]]})
    # two killers that are a test and its extension are ONE killer unit: single tier, not main
    valid = {n: BEH for n in names}
    inst = bri.build_instance(7, "T", "g", {"source": "operator"}, valid, new_of, skels,
                              {"test_short": "kill", "test_long": "kill", "test_other": "pass"})
    assert inst["tier"] == "single" and set(inst["v_killer_tests"]) == {"test_short", "test_long"}


def test_merge_contained_units_mid_body_and_constants_inlined():
    """10.17 §19, on the Pynguin patterns found in the §18 rerun: a constructor test inside a longer test after
    literal assignments, or with a literal assignment in between, is one unit; a call on the object in between,
    a different literal, or a body of constants only is not."""
    code = '''import pytest
import mod as module_0

def test_ctor():
    s = 'a'
    e = module_0.E(s)
    assert e.n == 0

def test_mid():
    flag_0 = False
    str_9 = 'a'
    e = module_0.E(str_9)
    assert e.n == 0
    assert e.f(flag_0) is True

def test_literal_between():
    s = 'a'
    e = module_0.E(s)
    t = -1.5
    assert e.n == 0
    e.g(t)

def test_call_between():
    s = 'a'
    e = module_0.E(s)
    e.g(s)
    assert e.n == 0

def test_other_literal():
    s = 'b'
    e = module_0.E(s)
    assert e.n == 0
    e.h()

def test_constants_only():
    x = 1
'''
    tree = __import__("ast").parse(code)
    st = {n.name: bri.body_statements(n) for n in tree.body if hasattr(n, "name")}
    assert st["test_ctor"] == ["e = module_0.E('a')", "assert e.n == 0"]
    assert st["test_literal_between"] == ["e = module_0.E('a')", "assert e.n == 0", "e.g(-1.5)"]
    assert st["test_constants_only"] == []
    names = list(st)
    unit_of, skel_of, _ = bri.test_units(code, names)
    new_of, _ = bri.merge_contained_units(code, unit_of, skel_of)
    one = new_of["test_ctor"]
    assert new_of["test_mid"] == one and new_of["test_literal_between"] == one
    assert new_of["test_call_between"] != one and new_of["test_other_literal"] != one
    assert new_of["test_constants_only"] != one                        # an empty body joins nothing
    assert len({new_of[n] for n in ("test_call_between", "test_other_literal", "test_constants_only")}) == 3


def test_prior_reference_failures_exclude_a_task(tmp_path):
    """10.17 §19: a reference failure in any earlier Phase 3 run excludes the task, before anything is run."""
    import json
    for run, bad in (("v1", ["test_case_0"]), ("v2", [])):
        (tmp_path / run / "T").mkdir(parents=True)
        (tmp_path / run / "T" / "instances.json").write_text(
            json.dumps({"task": "T", "reference_check": {"failing_tests": bad}}), encoding="utf-8")
    prior = bri.prior_reference_failures([tmp_path / "v1", tmp_path / "v2", tmp_path / "missing"], "T")
    assert prior == {str(tmp_path / "v1"): ["test_case_0"]}
    assert bri.prior_reference_failures([tmp_path / "v2"], "T") == {}
    det = {"programs": [{"id": "reference", "p_passed_all": True}]}
    res = bri.run_task("T", None, None, {}, {}, None, det, None, None, True, 1, prior)   # task/cfg unused
    assert res["excluded"].startswith("the reference failed") and res["reference_check_prior"] == prior
    combined = bri.combine([{**res, "c1": True}])
    assert combined["summary"]["reference_failed_earlier_run"] == ["T"]
    assert combined["summary"]["main_tier_tasks"] == 0
