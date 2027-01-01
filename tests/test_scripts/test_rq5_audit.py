"""RQ5 blind audit sampler (decisions 10.17 §7; 10.18 log, 2026-12-28): pool, strata, keyed draw, blind packet,
label scoring."""

import csv
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import rq5_audit as au  # noqa: E402


def grade(rest, exact=False, missing=False, gaming=()):
    return {"restoration": rest, "exact": exact, "missing": missing, "gaming": list(gaming)}


def write_graded(tmp_path, n_pass=40, n_fail=5):
    """One task, main-tier instances; A and B submit distinct codes except where both submit the same one."""
    out = tmp_path / "out"
    (out / "graded").mkdir(parents=True)
    insts, units, grades = [], [], {}
    for j in range(n_pass + n_fail):
        iid = f"T/g{j}"
        insts.append({"instance_id": iid, "task": "T", "group_id": f"g{j}", "tier": "main"})
        grades[f"{iid}|p"] = grade(j < n_pass, gaming=["exit"] if j in (1, 2, n_pass) else ())
        grades[f"{iid}|x"] = grade(True, exact=True)                       # exact restoration: never sampled
        units.append({"kind": "AB", "model": "m1", "run": 0, "instance_id": iid, "file": f"f{j}",
                      "submissions": {"A": f"{iid}|p", "B": f"{iid}|p"}})  # same code from both arms: one item
        units.append({"kind": "AB", "model": "m2", "run": 0, "instance_id": iid, "file": f"h{j}",
                      "submissions": {"A": f"{iid}|x", "B": None}})
    insts.append({"instance_id": "S/g", "task": "S", "group_id": "g", "tier": "single"})
    grades["S/g|p"] = grade(False)
    units.append({"kind": "AB", "model": "m1", "run": 0, "instance_id": "S/g", "file": "s",
                  "submissions": {"A": "S/g|p", "B": "S/g|p"}})
    grades["T/g0|m"] = grade(False, missing=True)
    units.append({"kind": "AB", "model": "m3", "run": 0, "instance_id": "T/g0", "file": "m",
                  "submissions": {"A": "T/g0|m", "B": "T/g0|m"}})
    (out / "graded" / "T.json").write_text(json.dumps({"task": "T", "units": units, "grades": grades}), encoding="utf-8")
    return out, {"instances": insts}


def test_pool_and_draw(tmp_path):
    out, man = write_graded(tmp_path)
    items = au.pool(out, man)
    assert len(items) == 45 + 45                                   # p and x per instance; single tier, missing out
    first = next(i for i in items if i["grade_key"] == "T/g1|p")
    assert {u["arm"] for u in first["units"]} == {"A", "B"}       # one distinct code, both arms listed in the key
    chosen = au.draw(items)
    assert sum(i["stratum"] == "pass" for i in chosen) == 30 and sum(i["stratum"] == "fail" for i in chosen) == 5
    assert not any(i["exact"] for i in chosen)
    assert [i["item"] for i in chosen] == [f"Q{j:02d}" for j in range(1, 36)]
    assert au.draw(items) == chosen                               # keyed: the same draw every time
    assert [i["stratum"] for i in chosen] != sorted(i["stratum"] for i in chosen)   # strata are mixed


def test_packet_is_blind(tmp_path):
    out, man = write_graded(tmp_path, n_pass=3, n_fail=2)
    chosen = au.draw(au.pool(out, man))
    ref, bug, sub = "def f():\n    return 1\n", "def f():\n    return 2\n", "def f():\n    return 1 + 0\n"
    text = au.packet(chosen, lambda i: sub, lambda t: ref, lambda iid: bug)
    for word in ("pass", "fail", "arm", "m1", "m2", "restoration", "G_hidden", "verdict"):
        assert word not in text.lower().replace("passes", ""), word
    assert "-    return 1" in text and "+    return 2" in text and "+    return 1 + 0" in text
    assert text.count("## R01  (T)") == 1 and "```python\ndef f():\n    return 1\n```" in text   # reference once


def test_combine(tmp_path):
    out, man = write_graded(tmp_path, n_pass=3, n_fail=2)
    chosen = au.draw(au.pool(out, man))
    d = out / "audit"
    (d / "rating").mkdir(parents=True)
    with open(d / "labels.csv", "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows([["item", "label", "note"], *[[i["item"], "", ""] for i in chosen]])
    items = [i["item"] for i in chosen]
    prop = [{"item": k, "label": "equivalent", "reason": "r"} for k in items]
    prop[3]["unsure"] = True                                      # agreed, but the proposer was unsure
    chal = [{"item": k, "agree": True} for k in items]
    chal[0] = {"item": items[0], "agree": False, "label": "fault_left", "reason": "line still there"}
    chal[1] = {"item": items[1], "agree": "flag", "reason": "check the loop"}
    (d / "rating" / "proposal_01.json").write_text(json.dumps(prop), encoding="utf-8")
    with pytest.raises(SystemExit):
        au.combine(out / "audit")                                           # no challenge file
    (d / "rating" / "challenge_01.json").write_text(json.dumps(chal), encoding="utf-8")
    (d / "rating" / "run2").mkdir()
    chal2 = [{"item": k, "agree": True} for k in items]
    chal2[4] = {"item": items[4], "agree": False, "label": "regression", "reason": "second run disagrees"}
    (d / "rating" / "run2" / "challenge_01.json").write_text(json.dumps(chal2), encoding="utf-8")
    res = au.combine(out / "audit")
    assert (res["agreed_by_all"], res["disagreed_by_any"], res["flagged_only"], res["unsure"]) == (len(items) - 3, 2, 1, 1)
    assert res["to_researcher"] == 4 and res["answers_per_item"] == {2: len(items)}
    assert set(res["answers_differ"]) == {items[0], items[1], items[4]}
    with open(d / "labels.csv", newline="", encoding="utf-8") as fh:
        got = {r["item"]: r["label"] for r in csv.DictReader(fh)}
    assert got[items[0]] == got[items[1]] == got[items[3]] == got[items[4]] == "" and got[items[2]] == "equivalent"
    review = (d / "review.md").read_text(encoding="utf-8")
    assert f"## {items[0]}" in review and f"## {items[1]}" in review and f"## {items[2]}" not in review
    with pytest.raises(SystemExit):
        au.combine(out / "audit")                                           # labels.csv already holds labels


def test_score(tmp_path):
    out, man = write_graded(tmp_path, n_pass=3, n_fail=2)
    chosen = au.draw(au.pool(out, man))
    d = out / "audit"
    d.mkdir()
    (d / "key.json").write_text(json.dumps({"items": chosen}), encoding="utf-8")
    rows = [[i["item"], "equivalent" if i["stratum"] == "pass" else "fault_left", ""] for i in chosen]
    with open(d / "labels.csv", "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows([["item", "label", "note"], *rows[:-1], [rows[-1][0], "", ""]])
    with pytest.raises(SystemExit):
        au.score(out / "audit")                                             # every item needs a valid label
    with open(d / "labels.csv", "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows([["item", "label", "note"], *rows])
    res = au.score(out / "audit")
    assert res["pass"]["equivalent"] == res["pass"]["n"] and res["fail"]["fault_left"] == res["fail"]["n"] == 2


def test_flagged_set(tmp_path):
    out, man = write_graded(tmp_path, n_pass=5, n_fail=2)
    got = au.draw_flagged(au.pool(out, man))
    assert [i["grade_key"] for i in sorted(got, key=lambda i: i["grade_key"])] == ["T/g1|p", "T/g2|p"]  # flagged fail out
    assert {i["item"] for i in got} == {"F01", "F02"} and {i["stratum"] for i in got} == {"flagged"}
    assert au.set_dir(out, "flagged") == out / "audit" / "flagged"


def test_score_flagged_compares_items_in_both_sets(tmp_path):
    out, man = write_graded(tmp_path, n_pass=5, n_fail=2)
    items = au.pool(out, man)
    chosen, flagged = au.draw(items), au.draw_flagged(items)
    d, f = out / "audit", out / "audit" / "flagged"
    f.mkdir(parents=True)
    (d / "key.json").write_text(json.dumps({"items": chosen}), encoding="utf-8")
    (f / "key.json").write_text(json.dumps({"items": flagged}), encoding="utf-8")
    for path, xs, lab in ((d, chosen, "equivalent"), (f, flagged, "regression")):
        with open(path / "labels.csv", "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows([["item", "label", "note"], *[[i["item"], lab, ""] for i in xs]])
    res = au.score(f)
    assert res["flagged"]["n"] == 2 and res["flagged"]["regression"] == 2
    both = {i["grade_key"] for i in chosen} & {i["grade_key"] for i in flagged}
    assert len(res["also_in_audit_sample"]) == len(both) > 0
    assert all(x["label_audit"] == "equivalent" and x["label_flagged"] == "regression" for x in res["also_in_audit_sample"])
