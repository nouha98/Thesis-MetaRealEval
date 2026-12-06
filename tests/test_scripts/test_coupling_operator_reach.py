"""scripts/coupling_operator_reach.py: the single-edit families, pc and the classification rule (no execution)."""

import ast
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "test_witness"))

import coupling_operator_reach as r  # noqa: E402
from fixtures import REFERENCE  # noqa: E402


def test_edit_families_cover_the_operators_their_major_versions_and_other_standard_kinds():
    progs = r.edits(REFERENCE, "Counter")
    codes = [c for _, _, c in progs]
    assert len(codes) == len(set(codes)) and ast.unparse(ast.parse(REFERENCE)) not in codes
    assert {f for f, _, _ in progs} == set(r.FAMILIES)
    for code in codes:
        ast.parse(code)
        assert '"""A counter.' in code or "'A counter." in code or "A counter." in code   # docstrings untouched
    descs = {d for _, d, _ in progs}
    assert any(d.startswith("ROR") and "-> True" in d for d in descs)            # stronger ROR
    assert any(d.startswith("SDL line") and "Raise" in d for d in descs)          # nested statement deleted
    assert any(d.startswith("return") for d in descs) and any(d.startswith("number") for d in descs)
    nested = next(c for _, d, c in progs if d.startswith("SDL line") and "Raise" in d)
    assert "raise ValueError" not in nested and "pass" in nested                 # a block's only statement -> pass


def test_an_edit_is_attributed_to_the_first_family_that_produces_it():
    ref = "class K:\n    def f(self, a):\n        x = a + 1\n        return x\n"
    progs = r.edits(ref, "K")
    sdl = [(f, d) for f, d, c in progs if "x =" not in c and "return x" in c]
    assert sdl == [("operators", "SDL f: top-level statement 0")]     # not repeated under `stronger`


def test_pc_and_rule():
    assert r.pc({"a", "b"}, [], ["a", "b", "c"], {"a", "b", "c"}) == 1.0
    assert r.pc({"a", "b"}, ["b"], ["a", "b", "c"], {"a"}) == 1.0               # masked cells dropped
    assert r.pc({"a", "d"}, [], ["a", "b", "c"], {"a"}) == 1.0                  # outside the analysis tests
    assert r.pc(set(), [], ["a"], {"a"}) is None
    best = {f: {"pc": 0.5} for f in r.FAMILIES}
    assert r.rule_label(best) == "manual"
    assert r.rule_label({**best, "other": {"pc": 1.0}}) == "missing operator"
    assert r.rule_label({**best, "stronger": {"pc": 1.0}, "other": {"pc": 1.0}}) == "weak operator"


def test_chance_is_the_stratified_probability_that_a_random_kill_set_lies_inside_d():
    tests = {"p:a": "p", "p:b": "p", "gen:1": "gen", "gen:2": "gen", "gen:3": "gen", "gen:4": "gen"}
    d = ["p:a", "gen:1", "gen:2"]
    assert r.chance({"p:a"}, [], tests, d) == 1 / 2                    # 1 of 2 p tests is in D
    assert r.chance({"gen:1", "gen:2"}, [], tests, d) == 1 / 6          # C(2,2) / C(4,2)
    assert r.chance({"p:b", "gen:1"}, [], tests, d) == 0.5 * 0.5       # product over strata
    assert r.chance({"p:a", "p:b"}, [], tests, d) == 0                 # more kills in a stratum than D has
    assert r.chance(set(), [], tests, d) == 0
    assert r.chance({"p:a"}, ["p:b"], tests, d) == 1.0                 # masked tests leave the population


def test_the_analysis_set_and_d_come_from_this_pools_own_cells():
    pool = {"p:a": "p", "gen:1": "gen", "gen:2": "gen", "gen:3": "gen"}
    ref = (["gen:3"], [], None)                                   # unstable on the reference
    fault = (["gen:1", "gen:3"], ["gen:2"], None)                 # gen:2 masked for this program
    tests = r.analysis_tests(pool, ref, [fault])
    assert tests == {"p:a": "p", "gen:1": "gen"}
    d = set(fault[0]) & set(tests)
    progs = [("operators", "e1", ""), ("other", "e2", ""), ("stronger", "e3", "")]
    cells = [(["p:a"], [], None), (["gen:1"], [], None), (None, None, "boom")]
    best = r.reach(tests, d, progs, cells)
    assert best["other"] == {"pc": 1.0, "n_coupled": 1, "expected_chance": 1.0, "n_kill": 1, "edit": "e2"}
    assert best["operators"]["pc"] == 0.0 and best["stronger"]["pc"] is None
    assert r.rule_label(best) == "missing operator"


def test_carry_joins_on_the_class_and_carries_no_earlier_label_into_final(tmp_path):
    (tmp_path / "sample.json").write_text(json.dumps([{"case": 1, "task": "T", "class_id": "a"},
                                                      {"case": 2, "task": "T", "class_id": "b"}]))
    with open(tmp_path / "classification_final.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerows([["case", "final"], [1, "weak operator"], [2, "reference-specific / not a real fault"]])
    rows = [{"case": 7, "task": "T", "class_id": "b", "rule_label": "weak operator"},
            {"case": 8, "task": "T", "class_id": "a", "rule_label": "manual"},
            {"case": 9, "task": "U", "class_id": "c", "rule_label": "missing operator"}]
    out = {x["case"]: x for x in r.carry(tmp_path, rows)}
    assert out[7]["original_label"] == "reference-specific / not a real fault" and out[7]["final"] == "weak operator"
    assert out[8]["original_label"] == "weak operator" and out[8]["final"] == ""
    assert out[9]["original_label"] == "" and out[9]["final"] == "missing operator"


def test_evidence_diff_drops_docstrings_only():
    src = "class K:\n    '''doc.'''\n    def f(self):\n        '''d.'''\n        return 1\n"
    assert "doc" not in r.bare(src) and "return 1" in r.bare(src)
    block = "\n".join(r.evidence_block(3, "manual", 1, 5, [("gen:1", ["f()"], "s0: 1 != 2")], src,
                                        src.replace("return 1", "return 2")))
    assert "+        return 2" in block and "s0: 1 != 2" in block and "Case 3" in block


def test_the_rule_is_not_applied_when_this_pool_disagrees_with_the_run():
    tests = {"p:a": "p", "gen:1": "gen", "gen:2": "gen"}
    assert r.pool_status("boom", {"p:a"}, tests, None) == "runner error on the fault"
    assert r.pool_status(None, set(), tests, None) == "not detected on this pool"
    assert r.pool_status(None, set(tests), tests, 0.5) == "fails every test on this pool"
    assert r.pool_status(None, {"p:a"}, tests, 1.0) == "a generated operator mutant is coupled on this pool"
    assert r.pool_status(None, {"p:a"}, tests, 0.5) is None and r.pool_status(None, {"p:a"}, tests, None) is None


def test_differences_are_grouped_by_call_and_kind_largest_first():
    diffs = [("gen:1", "add", "value", "obj.add(2) -> s1: 3 != 4"), ("gen:2", "add", "value", "x"),
             ("p:a", "add", "exception", "y"), ("gen:3", "add", "value", "")]
    groups = r.group_differences(diffs)
    assert groups[0][:3] == ("add", "value", 3) and len(groups[0][3]) == 2 and groups[1][:3] == ("add", "exception", 1)


def test_frozen_constants_make_the_pool_independent_of_newly_loaded_local_files(tmp_path, monkeypatch):
    import importlib
    from hypothesis.internal.conjecture import providers
    from meta_real_eval.benchmarks import contracts as C
    from meta_real_eval.benchmarks.strategies import generate_scenarios
    from fixtures import DEPENDENCY_SCAN, make_task
    monkeypatch.setattr(providers, "_get_local_constants", providers._get_local_constants)   # restored afterwards
    contract = C.draft_contract(make_task(), DEPENDENCY_SCAN)
    try:
        r.freeze_hypothesis_constants()
        before = [s["steps"] for s in generate_scenarios(contract, 40, 7, 4)]
        # in-range code constants (ints 101..400, short safe strings): without the freeze, loading this file
        # changes 5 of these 40 scenarios (checked 2026-12-06)
        (tmp_path / "pool_noise_mod.py").write_text(
            "A = [" + ", ".join(str(101 + i) for i in range(300)) + "]\n"
            "B = [" + ", ".join(repr(f"w{i}q") for i in range(200)) + "]\n")
        monkeypatch.syspath_prepend(str(tmp_path))
        importlib.import_module("pool_noise_mod")
        assert [s["steps"] for s in generate_scenarios(contract, 40, 7, 4)] == before
    finally:
        providers.CONSTANTS_CACHE.cache.clear()


def test_second_rater_sheet_is_cut_from_the_review_evidence(tmp_path):
    import coupling_review_shares as sh
    (tmp_path / "review_evidence.md").write_text(
        "# Review evidence\n\nguide\n\n## T1\n\nref1\n\n### Case 1\n\nA\n\n### Case 2\n\nB\n\n## T2\n\nref2\n\n### Case 3\n\nC\n",
        encoding="utf-8")
    cases = [{"case": k} for k in (1, 2, 3)]
    picked = sh.second_sheet(tmp_path, cases, 3)
    text = (tmp_path / "second_rater.md").read_text(encoding="utf-8")
    assert picked == [1, 2, 3] and "guide" in text and "ref1" in text and "ref2" in text and "### Case 3" in text
    sh.second_sheet(tmp_path, cases, 1)
    one = (tmp_path / "second_rater.md").read_text(encoding="utf-8")
    assert one.count("### Case") == 1
