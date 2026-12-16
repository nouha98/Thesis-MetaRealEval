"""scripts/coupling_failing_tests.py, coupling_rating_sheet.py, coupling_rating_combine.py (no execution of
faults): difference wording, grouping, blind sheets, the label rule and the checks of the raters' answers."""

import csv
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import coupling_failing_tests as ft  # noqa: E402
import coupling_rating_bundle as bundle  # noqa: E402
import coupling_operator_reach as reach  # noqa: E402
import coupling_rating_combine as comb  # noqa: E402
import coupling_rating_sheet as sheet  # noqa: E402

REF = '''class Box:
    """A box of items."""

    def __init__(self, cap: int):
        """Make a box holding at most cap items."""
        self.cap = cap
        self.items = []

    def put(self, x) -> bool:
        """Add x; return True if it fits."""
        if len(self.items) < self.cap:
            self.items.append(x)
            return True
        return False
'''
FAULT = REF.replace("len(self.items) < self.cap", "len(self.items) <= self.cap")


def t(tid, call, kind, step, steps, detail):
    return {"id": tid, "call": call, "kind": kind, "step": step, "steps": steps, "detail": detail}


TESTS = [
    t("gen:gen_1", "put", "value", 1, ["obj = module_0.Box(0)", "obj.put(1)", "obj.put(2)"],
      "s1: ['bool', False] != ['bool', True]"),
    t("gen:gen_2", "put", "value", 1, ["obj = module_0.Box(0)", "obj.put(1)"], "s1: ['bool', False] != ['bool', True]"),
    t("p:test_case_0", "Box", "exception", 0, ["module_0.Box(-1)"], "s0: raised builtins.ValueError"),
]


def test_plain_wording_keeps_reference_first_and_the_location():
    assert sheet.plain("s3: raised builtins.IndexError") == "fault raises IndexError"
    assert sheet.plain("s1: length 1 != 2") == "reference returns 1 items, fault 2"
    assert sheet.plain("s1: seq != map") == "reference returns a list, fault a dict"
    assert sheet.plain("s3[0]: str != map") == "in `[0]` of the result: reference returns a string, fault a dict"
    assert sheet.plain("s1.path: no exception, expected builtins.ValueError") == \
        "in `.path` of the result: reference raises ValueError, fault does not"
    assert sheet.plain("s5: raised builtins.TypeError not a builtins.ValueError") == \
        "reference raises ValueError, fault raises TypeError"
    assert sheet.plain("s1: ['str', 'a'] != ['str', 'b']") == "reference returns 'a', fault 'b'"
    assert "earlier call raised" in sheet.plain("s2: missing observation")


def test_groups_follow_the_reach_order_and_match_its_string():
    groups = sheet.group_tests(TESTS)
    assert [(g["group"], g["call"], len(g["tests"])) for g in groups] == [("G1", "put", 2), ("G2", "Box", 1)]
    assert ft.differing_calls(TESTS) == "put:value 2; Box:exception 1"
    reach_groups = reach.group_differences([(x["id"], x["call"], x["kind"], "") for x in TESTS])
    assert ft.differing_calls(TESTS) == "; ".join(f"{n}:{k} {c}" for n, k, c, _ in reach_groups)


def test_tests_are_cut_at_the_first_difference_and_identical_lines_merged():
    lines = [sheet.test_line(x) for x in sheet.group_tests(TESTS)[0]["tests"]]
    assert lines[0] == ("obj = module_0.Box(0) ; obj.put(1)", "reference returns False, fault True")
    assert sheet.merged(lines) == [(2, lines[0])]


def test_render_steps_names_a_target_only_when_it_is_used_later():
    steps = [{"src": "False", "target": "bool_0"}, {"src": "module_0.Box(bool_0)", "target": "obj"},
             {"src": "obj.put(1)", "target": "r1"}]
    assert ft.render_steps(steps) == ["bool_0 = False", "obj = module_0.Box(bool_0)", "obj.put(1)"]


def test_sheets_are_blind():
    case = {"case": 7, "n_tests": 10, "tests": TESTS}
    text = sheet.render_sheet("T", REF, [case], {7: ["-a", "+b"]}, 1, 1)
    assert "## Case 7" in text and "#### G1" in text and "A box of items." in text
    assert "- G1-L1 ×2: `obj = module_0.Box(0) ; obj.put(1)`" in text and "- G2-L1: `module_0.Box(-1)`" in text
    with pytest.raises(SystemExit):
        sheet.render_sheet("T", REF + "\n# weak operator\n", [case], {7: []}, 1, 1)


def test_label_rule_and_readings():
    o = lambda b: {"verdict": "open", "basis": b}                            # noqa: E731
    s = {"verdict": "specified", "basis": ""}
    assert comb.label([o("none_negative_empty")], "weak operator", "local") == comb.REF
    assert comb.label([o("none_negative_empty")], "weak operator", "local", "strict") == "weak operator"
    assert comb.label([o("reference_contradicts_docstring")], "manual", "local", "strict") == comb.REF
    assert comb.label([o("no_stated_result")], "manual", "local") == comb.REF
    assert comb.label([o("no_stated_result")], "manual", "local", "strict") == "unclear"
    assert comb.label([o("none_negative_empty"), s], "missing operator", "local") == "missing operator"
    assert comb.label([s], "manual", "redesign") == "no applicable operator"
    assert comb.label([s], "manual", "local") == "unclear"
    assert comb.label([s], "manual", "cannot_tell") == "unclear"
    cj = {"verdict": "cannot_judge", "basis": ""}
    assert comb.label([cj], "manual", "redesign") == "unclear"                    # step 1 undecided
    assert comb.label([o("none_negative_empty"), cj], "weak operator", "local") == "unclear"
    assert comb.label([o("none_negative_empty"), cj], "weak operator", "local", "strict") == "weak operator"
    assert comb.label([s, cj], "manual", "redesign") == "no applicable operator"  # one specified group: real
    assert comb.step1([o("reference_contradicts_docstring"), o("undocumented_output_detail")], "strict") == "real"
    assert comb.label([s], "fails every test on this pool", "redesign") == "unclear"
    assert comb.label([o("undocumented_input_kind")], "fails every test on this pool", "redesign") == comb.REF
    assert comb.label([], "not detected on this pool", "") == "unclear"


def test_answers_are_checked_and_the_challenger_overrides_only_where_it_disagrees():
    groups = sheet.group_tests(TESTS)
    good = {"case": 7, "groups": [{"group": "G1", "n_tests": 2, "verdict": "specified", "basis": "", "reason": "r"},
                                  {"group": "G2", "n_tests": 1, "verdict": "open", "basis": "none_negative_empty",
                                   "reason": "r"}],
            "change": "local", "confidence": "high"}
    assert comb.check_proposal(good, groups) == []
    bad = json.loads(json.dumps(good))
    bad["groups"][0]["basis"] = "none_negative_empty"                       # basis with `specified`
    bad["groups"][1]["reason"] = ""
    assert len(comb.check_proposal(bad, groups)) == 2
    ch = {"case": 7, "groups": [{"group": "G1", "agree": False, "verdict": "open", "basis": "undocumented_input_kind",
                                 "reason": "r"}, {"group": "G2", "agree": True}], "change_agree": True}
    assert comb.check_challenge(ch, groups) == []
    merged_groups, change = comb.challenged(good, ch)
    assert [g["verdict"] for g in merged_groups] == ["open", "open"] and change == "local"
    assert comb.label(merged_groups, "missing operator", change) == comb.REF
    flag = {"case": 7, "groups": [{"group": "G1", "agree": "flag", "verdict": "", "basis": "", "reason": "check"},
                                  {"group": "G2", "agree": True}], "change_agree": True}
    assert comb.check_challenge(flag, groups) == []
    assert [g["verdict"] for g in comb.challenged(good, flag)[0]] == ["specified", "open"]   # flag keeps the proposal
    flag["groups"][0]["reason"] = ""
    assert comb.check_challenge(flag, groups) == ["G1: disagreement or flag without a reason"]


def test_challenger_bundle_holds_everything_and_a_skeleton_the_combiner_accepts_once_filled():
    groups = sheet.group_tests(TESTS)
    proposal = [{"case": 7, "groups": [{"group": g["group"], "n_tests": len(g["tests"]), "verdict": "specified",
                                        "basis": "", "reason": "r"} for g in groups],
                 "change": "local", "change_reason": "", "confidence": "high", "notes": ""}]
    text = bundle.bundle("CHALLENGER", "RATER", "SHEET", proposal)
    assert text.index("CHALLENGER") < text.index("RATER") < text.index("SHEET") < text.index("# The proposal")
    skel = bundle.skeleton(proposal)
    for g in skel[0]["groups"]:
        g["agree"] = True
    skel[0]["change_agree"] = True
    assert comb.check_challenge(skel[0], groups) == []


def test_answers_must_be_one_json_array(tmp_path):
    (tmp_path / "a.json").write_text('{"case": 7, "groups": []}', encoding="utf-8")
    with pytest.raises(SystemExit, match="one JSON array"):
        comb.load(tmp_path)


def test_end_to_end_sheet_and_combine(tmp_path):
    data = {"tasks": {"T": {"reference": REF}},
            "cases": [{"case": 7, "task": "T", "class_id": "c7", "n_tests": 10, "rule_label": "manual",
                       "fault": FAULT, "tests": TESTS},
                      {"case": 1, "task": "T", "class_id": "c1", "n_tests": 10,
                       "rule_label": "not detected on this pool", "fault": FAULT, "tests": []}]}
    (tmp_path / "failing_tests.json").write_text(json.dumps(data), encoding="utf-8")
    sys.argv = ["x", "--dir", str(tmp_path)]
    assert sheet.main() == 0
    rating = tmp_path / "ai_rating"
    assert sorted(p.name for p in (rating / "sheets").iterdir()) == ["01_T.md"]
    manifest = json.loads((rating / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["cases_not_rated"] == [1] and "rater_instructions.md" in manifest["files"]
    tmpl = json.loads((rating / "templates" / "01_T.json").read_text(encoding="utf-8"))
    for g in tmpl[0]["groups"]:
        g.update(verdict="specified", reason="docstring of put: 'return True if it fits'")
    tmpl[0].update(change="local", change_reason="<= for <", confidence="high")
    (rating / "proposals" / "01_T.json").write_text(json.dumps(tmpl), encoding="utf-8")
    assert comb.main() == 0
    rows = {int(r["case"]): r for r in csv.DictReader(open(rating / "decisions.csv", encoding="utf-8"))}
    assert rows[7]["label_proposer_main"] == "unclear" and rows[7]["look_first"] == "yes"   # no challenge yet
    assert rows[1]["label_proposer_main"] == "unclear"
    review = (rating / "review.md").read_text(encoding="utf-8")
    assert "### Case 7 · T · sheet `sheets/01_T.md`" in review and "no challenge yet" in review
    assert review.index("## Part A") < review.index("### Case 7") < review.index("## Part B")
    assert review.index("## Part C") < review.index("### Case 1 ")    # no failing test: nothing to rate
    rows[7].update(researcher_label="unclear", researcher_label_strict="unclear", researcher_note="checked")
    with open(rating / "decisions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[7]))
        w.writeheader()
        w.writerows(rows.values())
    assert comb.main() == 0                                          # a rerun keeps the researcher's columns
    again = {int(r["case"]): r for r in csv.DictReader(open(rating / "decisions.csv", encoding="utf-8"))}
    assert [again[7][c] for c in comb.RESEARCHER] == ["unclear", "unclear", "checked"]
    assert again[1]["researcher_label_strict"] == ""
