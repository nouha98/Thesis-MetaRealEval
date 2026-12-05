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


def test_carry_joins_on_the_class_and_keeps_rule_1(tmp_path):
    (tmp_path / "sample.json").write_text(json.dumps([{"case": 1, "task": "T", "class_id": "a"},
                                                      {"case": 2, "task": "T", "class_id": "b"}]))
    with open(tmp_path / "classification_final.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerows([["case", "final"], [1, "weak operator"], [2, r.REF_SPECIFIC]])
    rows = [{"case": 7, "task": "T", "class_id": "b", "rule_label": "weak operator"},
            {"case": 8, "task": "T", "class_id": "a", "rule_label": "manual"},
            {"case": 9, "task": "U", "class_id": "c", "rule_label": "missing operator"}]
    out = {x["case"]: x for x in r.carry(tmp_path, rows)}
    assert out[7]["original_label"] == r.REF_SPECIFIC and out[7]["final"] == r.REF_SPECIFIC
    assert out[8]["original_label"] == "weak operator" and out[8]["final"] == ""
    assert out[9]["original_label"] == "" and out[9]["final"] == "missing operator"
