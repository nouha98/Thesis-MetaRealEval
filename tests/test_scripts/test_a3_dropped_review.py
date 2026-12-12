"""Dropped-test sheet and rule S (scripts/a3_dropped_sheet.py, scripts/a3_spec_filter.py; decisions 10.15)."""

import csv
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import a3_differential_admission as da  # noqa: E402
import a3_dropped_sheet as ds  # noqa: E402
import a3_spec_filter as sf  # noqa: E402


def mem(model):
    return {"relation": "original", "model": model, "index": 0, "stored_p_pass": True}


PA2 = {("T", "g1"): {"members": [mem("a")]},
       ("T", "g2"): {"members": [mem("b"), mem("b"), mem("c")]},
       ("U", "g3"): {"members": [mem("c")]}}
FAILURES = {("T", "g1"): {"t1": "assertion_error"},
            ("T", "g2"): {"t1": "exception", "t2": "assertion_error"},
            ("U", "g3"): {}}
GRADING = {("T", "g1"): {"code": "class A: pass"}, ("T", "g2"): {"code": "class B: pass"}}


# --- part A: the sheet ----------------------------------------------------------------------------

def test_reviewed_tests_are_per_version():
    validity = [{"version": "v1", "target": "T/x", "test": "t1"}, {"version": "v2", "target": "T/x", "test": "t2"}]
    assert ds.reviewed_tests(validity, "v1") == {("T", "t1")}


def test_failing_programs_most_completions_first():
    assert ds.failing_programs(FAILURES, PA2, ("T", "t1")) == [("T", "g2"), ("T", "g1")]
    assert ds.failing_programs(FAILURES, PA2, ("U", "t1")) == []


def test_dropped_minus_reviewed():
    dropped = da.removed_by(FAILURES, set(PA2))
    assert dropped == {("T", "t1"), ("T", "t2")}
    assert sorted(dropped - ds.reviewed_tests([{"version": "v1", "target": "T/x", "test": "t2"}], "v1")) == [("T", "t1")]


def test_block_shows_programs_and_no_detection():
    info = {"model": "a", "code": "def test_a3():\n    assert True\n"}
    text = "\n".join(ds.test_block("D1-1", ("T", "t1"), info, "class T:\n    pass", FAILURES, PA2, GRADING, shown=1))
    assert "Fails on 2 of the 2 pool programs of this task (4 completions; models: a, b, c)" in text
    assert "assertion_error 1, exception 1" in text
    assert "pool program 1 of 2" in text and "pool program 2 of 2" not in text       # at most `shown` programs
    assert "class B: pass" in text and "held-out" not in text.lower()
    with pytest.raises(SystemExit):
        ds.test_block("D1-1", ("T", "t1"), info, "", FAILURES, PA2, {}, shown=1)     # code missing


# --- part B: rule S ---------------------------------------------------------------------------------

SKELETON = '''class Stats:
    def summary(self) -> dict:
        """Return a dict with the keys total_tokens and avg_tokens."""
'''


def test_rule_s_flags_undocumented_keys_and_attributes():
    code = ("def test_a3():\n    s = module_0.Stats()\n    r = s.summary()\n"
            "    assert r['total_tokens'] == 0\n    assert r['avg_turns'] == 0\n    assert r.get('avg_tokens') == 0\n"
            "    assert s.cache is None\n")
    assert sf.undocumented_names(code, SKELETON) == ["attr:cache", "key:avg_turns"]


def test_rule_s_ignores_fixed_names_local_classes_and_module_attributes():
    code = ("class Helper:\n    pass\n\n\ndef test_a3():\n    s = module_0.Stats()\n    h = Helper()\n"
            "    assert list(s.summary().keys()) and pytest.approx(1.0) == 1.0 and math.inf\n"
            "    assert module_0.Undocumented is not None\n    assert h.Helper is None\n")
    assert sf.undocumented_names(code, SKELETON) == []


def test_rule_s_matches_whole_words_only():
    assert sf.undocumented_names("def test_a3():\n    assert x['total'] == 1\n", SKELETON) == ["key:total"]


def test_part_a_must_be_complete(tmp_path):
    p = tmp_path / "items.csv"
    with pytest.raises(SystemExit):
        sf.read_dropped(p)                                   # not there yet
    rows = [{"id": f"D1-{i}", "version": "v1", "task": "T", "test": f"t{i}", "model": "a", "verdict": "valid"}
            for i in range(sf.EXPECTED_DROPPED_ITEMS)]
    rows[3]["verdict"] = ""
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with pytest.raises(SystemExit):
        sf.read_dropped(p)                                   # one verdict open
    rows[3]["verdict"] = "over-specified"
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    assert len(sf.read_dropped(p)) == sf.EXPECTED_DROPPED_ITEMS


def test_screen_guard():
    validity = [{"id": "T1-1", "version": "v1", "target": "T/x", "test": "t1"},
                {"id": "T1-2", "version": "v1", "target": "F/x", "test": "t2"}]
    skel = {"T": "class T: pass", "F": 'class F:\n    """```python\nx\n```"""'}
    assert sf.screen_guard(validity, {("v1", "T", "t1")}, skel, {"T1-1"}) == []
    assert sf.screen_guard(validity, {("v1", "T", "t1")}, skel, {"T1-1", "T1-2"}) == []    # code fence: may flag fewer
    assert sf.screen_guard(validity, set(), skel, {"T1-1"})                                 # fewer without a fence
    assert sf.screen_guard(validity, {("v1", "T", "t1"), ("v1", "F", "t2")}, skel, {"T1-1"})  # never more


def test_cross_tab():
    rows = [{"verdict": "valid", "k": 1}, {"verdict": "over-specified", "k": 2}, {"verdict": "valid", "k": 3}]
    assert sf.cross_tab(rows, {2, 3}, lambda r: r["k"]) == [
        {"verdict": "over-specified", "flagged": True, "tests": 1},
        {"verdict": "valid", "flagged": False, "tests": 1}, {"verdict": "valid", "flagged": True, "tests": 1}]


def test_outcomes_one_suite_for_every_model():
    a2_rows = {("T", "h1"): {"p_killed": False, "h_detected": False}}
    a3_rows = {("T", "h1"): {"h_outcomes": {"t2": "assertion_error"}}}
    out = sf.outcomes(PA2, FAILURES, a2_rows, a3_rows, {"T/h1"}, {("T", "t2")}, ["a", "b", "c"])
    # t2 dropped: g2 still fails t1, so nothing changes for b and c; the gain on h1 is lost
    assert out["per_model"]["b"] == {"completions_p_a2": 2, "rejected_completions_original": 2,
                                     "rejected_completions_filtered": 2}
    assert (out["documented_original"], out["documented_filtered"]) == (1, 0)
    out = sf.outcomes(PA2, FAILURES, a2_rows, a3_rows, {"T/h1"}, {("T", "t1"), ("T", "t2")}, ["a", "b", "c"])
    assert out["rejected_completions_original"] == 4 and out["rejected_completions_filtered"] == 0
    assert out["per_task"]["T"]["tests_removed"] == 2


SHEET = REPO / "a3_review" / "validity" / "sheet.md"
STATIC = REPO / "a3_review" / "checks" / "validity_static_out.txt"


@pytest.mark.skipif(not (SHEET.is_file() and STATIC.is_file()), reason="review files not present")
def test_rule_s_reproduces_the_static_screen_on_the_reviewed_tests():
    """On the 143 reviewed tests, with the full skeleton, rule S flags what validity_static.py flagged, except
    where the old sheet parsing cut a skeleton at a code fence inside its docstring (10.15)."""
    txt = SHEET.read_text(encoding="utf-8")
    parts = re.split(r"^## (T\d-\d+): (\S+) \(([^)]+)\)\n", txt, flags=re.M)
    flagged, fenced = set(), set()
    for i in range(1, len(parts), 4):
        iid, _, _, body = parts[i:i + 4]
        skel = re.search(r"<summary>skeleton</summary>\n\n```python\n(.*?)\n```\n\n</details>", body, flags=re.S).group(1)
        code = re.search(r"</details>\s*\n```python\n(.*?)```", body, flags=re.S).group(1)
        if sf.undocumented_names(code, skel):
            flagged.add(iid)
        if "```" in skel:
            fenced.add(iid)
    before = sf.static_screen_ids(STATIC)
    assert flagged <= before
    assert before - flagged <= fenced
