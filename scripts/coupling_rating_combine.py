"""Combine the AI raters' answers into labels by the fixed rule of protocol 9.5 (amendment 2026-12-13).

    python scripts/coupling_rating_combine.py --dir results_tier2_ext/coupling/full_v2/qualitative

Reads failing_tests.json (cases, groups, the rule result of coupling_operator_reach.py) and
ai_rating/proposals/*.json and ai_rating/challenges/*.json (see coupling_rating_sheet.py). Checks that every
case and group is answered once with allowed values, then labels each case.

Step 1 per case: a group `open` on a basis the reading does not accept counts as `specified`. The fault is
real if any group is specified; not real if every group is open; undecided otherwise (no specified group,
at least one `cannot_judge`). Then:

  1. not real -> reference-specific / not a real fault;
  2. undecided -> unclear;
  3. real -> the rule result if it is weak operator or missing operator; for a "manual" rule result, no
     applicable operator if the change is a `redesign`, else unclear; a pool problem -> unclear;
  4. no failing test -> unclear.

Two readings of "open" (pre-registered): main = all five bases; strict = only
reference_contradicts_docstring (the supervisor's reading of the 15 review cases). Labels are computed from
the proposer's answers and, where the challenger disagrees (`agree: false`), from the challenger's; a
challenger `flag` keeps the proposer's verdict and marks the case for the researcher.

Writes ai_rating/decisions.csv: one row per case with both raters' labels under both readings, the
disagreements, the reasons, and empty researcher columns (researcher_label for the main reading,
researcher_label_strict for the strict reading, researcher_note), which a rerun keeps. Also writes
ai_rating/review.md, the same rows for reading: both raters side by side per group, disagreements first.
The researcher decides every row; coupling_review_shares.py then reads `--labels ai_rating/decisions.csv
--column researcher_label` (and `--column researcher_label_strict`).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coupling_rating_sheet import group_tests  # noqa: E402

REF = "reference-specific / not a real fault"
BASES = ("none_negative_empty", "undocumented_input_kind", "undocumented_output_detail", "no_stated_result",
         "reference_contradicts_docstring")
READINGS = {"main": set(BASES), "strict": {"reference_contradicts_docstring"}}
VERDICTS = ("specified", "open", "cannot_judge")
CHANGES = ("redesign", "local", "cannot_tell")
CONFIDENCE = ("high", "medium", "low")
RESEARCHER = ("researcher_label", "researcher_label_strict", "researcher_note")
LABELS = ("label_proposer_main", "label_proposer_strict", "label_challenger_main", "label_challenger_strict")


def step1(groups: list[dict], reading: str = "main") -> str:
    """real / not real / undecided, from the group verdicts under a reading of "open"."""
    status = ["specified" if g["verdict"] == "open" and g["basis"] not in READINGS[reading] else g["verdict"]
              for g in groups]
    if "specified" in status:
        return "real"
    return "undecided" if "cannot_judge" in status else "not real"


def label(groups: list[dict], rule: str, change: str, reading: str = "main") -> str:
    """The case label from its group verdicts, the rule result and the change kind."""
    if not groups:
        return "unclear"
    s1 = step1(groups, reading)
    if s1 == "not real":
        return REF
    if s1 == "undecided":
        return "unclear"
    if rule in ("weak operator", "missing operator"):
        return rule
    if rule == "manual":
        return "no applicable operator" if change == "redesign" else "unclear"
    return "unclear"                       # the rule named a problem with this pool


def check_proposal(p: dict, groups: list[dict]) -> list[str]:
    errs = []
    want = [(g["group"], len(g["tests"])) for g in groups]
    got = [(g.get("group"), g.get("n_tests")) for g in p.get("groups", [])]
    if got != want:
        errs.append(f"groups {got} != {want}")
    for g in p.get("groups", []):
        if g.get("verdict") not in VERDICTS:
            errs.append(f"{g.get('group')}: verdict {g.get('verdict')!r}")
        elif (g["verdict"] == "open") != (g.get("basis") in BASES):
            errs.append(f"{g['group']}: basis {g.get('basis')!r} with verdict {g['verdict']}")
        if not str(g.get("reason", "")).strip():
            errs.append(f"{g.get('group')}: no reason")
    if p.get("change") not in CHANGES:
        errs.append(f"change {p.get('change')!r}")
    if p.get("confidence") not in CONFIDENCE:
        errs.append(f"confidence {p.get('confidence')!r}")
    return errs


def check_challenge(c: dict, groups: list[dict]) -> list[str]:
    errs = []
    if [g.get("group") for g in c.get("groups", [])] != [g["group"] for g in groups]:
        errs.append("groups differ from the sheet")
    for g in c.get("groups", []):
        if g.get("agree") is False:
            if g.get("verdict") not in VERDICTS or (g["verdict"] == "open") != (g.get("basis") in BASES):
                errs.append(f"{g.get('group')}: disagreement without a valid verdict and basis")
        elif g.get("agree") == "flag":
            if g.get("verdict") or g.get("basis"):
                errs.append(f"{g.get('group')}: a flag carries no verdict or basis")
        elif g.get("agree") is not True:
            errs.append(f"{g.get('group')}: agree must be true, false or \"flag\"")
        if g.get("agree") is not True and not str(g.get("reason", "")).strip():
            errs.append(f"{g.get('group')}: disagreement or flag without a reason")
    if c.get("change_agree") is False and c.get("change") not in CHANGES:
        errs.append(f"change {c.get('change')!r} with change_agree false")
    elif c.get("change_agree") not in (True, False):
        errs.append("change_agree must be true or false")
    return errs


def challenged(p: dict, c: dict | None) -> tuple[list[dict], str]:
    """The proposer's verdicts with the challenger's where it disagrees (a flag keeps the proposer's)."""
    if c is None:
        return p["groups"], p["change"]
    groups = [{"group": pg["group"], "verdict": d["verdict"], "basis": d["basis"]} if d["agree"] is False else pg
              for pg, d in zip(p["groups"], c["groups"])]
    return groups, (p["change"] if c["change_agree"] else c["change"])


def load(folder: Path) -> dict:
    out = {}
    for f in sorted(folder.glob("*.json")):
        entries = json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(entries, list) or not all(isinstance(e, dict) and "case" in e for e in entries):
            raise SystemExit(f"{f}: must be one JSON array of case objects")
        for entry in entries:
            if entry["case"] in out:
                raise SystemExit(f"case {entry['case']} answered twice ({f.name})")
            out[entry["case"]] = entry
    return out


def groups_text(groups: list[dict]) -> str:
    return "; ".join(f"{g['group']} {g['verdict']}" + (f"/{g['basis']}" if g.get("basis") else "") for g in groups)


def part(row: dict, p: dict | None) -> int:
    """0: a rater disagreement, low confidence, cannot_judge or no challenge; 1: the labels differ only
    between the two readings; 2: every label is the same."""
    if row["challenger_disagrees"] or row["confidence"] == "low" or \
            any(g["verdict"] == "cannot_judge" for g in (p or {}).get("groups", [])):
        return 0
    return 1 if row["look_first"] == "yes" else 2


PARTS = ("Part A: the challenger disagrees or flags, or the proposer was unsure",
         "Part B: both raters give the same verdicts; the label differs only between the two readings",
         "Part C: both raters and both readings give the same label")


def write_review(rating: Path, rows: list[dict], data: dict, props: dict, chals: dict) -> Path:
    """decisions.csv for reading: per case both raters' verdicts side by side, part A first."""
    sheet_of = {f.stem.split("_", 1)[1]: f.name for f in (rating / "sheets").glob("*.md")}
    cases = {c["case"]: c for c in data["cases"]}
    by_part = {i: [] for i in range(3)}
    for r in rows:
        by_part[part(r, props.get(r["case"]))].append(r)
    lines = ["# Researcher review of the AI labels (protocol 9.5)", "",
             "Written by `coupling_rating_combine.py` from the proposals and challenges; do not edit, it is "
             "rewritten on every run. Decide every case in `decisions.csv`: `researcher_label` (main reading), "
             "`researcher_label_strict` (strict reading) and, where you differ from the raters, "
             "`researcher_note`. Use exactly one of: " + ", ".join(f"`{c}`" for c in
             (REF, "no applicable operator", "missing operator", "weak operator", "unclear")) + ".", "",
             "Main reading: every basis of `open` counts as open. Strict reading: only "
             "`reference_contradicts_docstring` counts; any other `open` group counts as specified. "
             "\"With the challenger's corrections\" uses the challenger's verdict where it answered `false`. "
             "Line numbers (`G1-L3`) refer to the sheet named under each case; \"sheet lines 268-269\" in a "
             "challenger answer are line numbers of `challenger_bundles/<same name>.md`.", "",
             " · ".join(f"{PARTS[i].split(':')[0]}: {len(by_part[i])} cases" for i in range(3)), ""]
    for i in range(3):
        lines += [f"## {PARTS[i]}", ""]
        for r in sorted(by_part[i], key=lambda r: (r["task"], int(r["case"]))):
            k, case = int(r["case"]), cases[int(r["case"])]
            p, c = props.get(k), chals.get(k)
            lines += [f"### Case {k} · {r['task']} · sheet `sheets/{sheet_of.get(r['task'], '?')}`", "",
                      f"Operator check: {r['rule_label']} · failing tests: {r['n_failing']}"
                      + (f" · proposer confidence: {r['confidence']}" if r["confidence"] else ""), "",
                      "| | main reading | strict reading |", "|---|---|---|",
                      f"| proposer | {r['label_proposer_main']} | {r['label_proposer_strict']} |",
                      f"| with the challenger's corrections | {r['label_challenger_main'] or '-'} | "
                      f"{r['label_challenger_strict'] or '-'} |", ""]
            if p is None:
                lines += ["The fault fails no test on this pool, so there is nothing to rate.", ""]
                continue
            answers = {d["group"]: d for d in (c or {}).get("groups", [])}
            for g, pg in zip(group_tests(case["tests"]), p["groups"]):
                d = answers.get(g["group"])
                verdict = pg["verdict"] + (f" / {pg['basis']}" if pg.get("basis") else "")
                if d is None:
                    said = "no challenge yet"
                elif d["agree"] is True:
                    said = "agrees"
                elif d["agree"] == "flag":
                    said = f"**flag**: {d['reason']}"
                else:
                    said = (f"**disagrees: {d['verdict']}" + (f" / {d['basis']}" if d.get("basis") else "")
                            + f"**: {d['reason']}")
                lines += [f"- **{g['group']}** · `{g['call']}` · {g['kind']} · {len(g['tests'])} test(s)",
                          f"  - proposer: **{verdict}**: {pg['reason']}", f"  - challenger: {said}"]
            if c is None:
                csaid = "no challenge yet"
            elif c["change_agree"]:
                csaid = "agrees"
            else:
                csaid = f"**disagrees: {c['change']}**: {c.get('change_reason', '')}"
            lines += [f"- **Change**: proposer **{p['change']}**: {p.get('change_reason', '')}",
                      f"  - challenger: {csaid}"]
            if p.get("notes"):
                lines.append(f"- Proposer notes: {p['notes']}")
            if c is not None and c.get("notes"):
                lines.append(f"- Challenger notes: {c['notes']}")
            lines.append("")
    out = rating / "review.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", type=Path, required=True, help="<run>/qualitative with failing_tests.json, ai_rating/")
    args = ap.parse_args()
    data = json.loads((args.dir / "failing_tests.json").read_text(encoding="utf-8"))
    rating = args.dir / "ai_rating"
    props, chals = load(rating / "proposals"), load(rating / "challenges")
    errors, rows = [], []
    for case in data["cases"]:
        k, groups = case["case"], group_tests(case["tests"])
        row = {"case": k, "task": case["task"], "class_id": case["class_id"], "n_failing": len(case["tests"]),
               "rule_label": case["rule_label"]}
        if not groups:
            rows.append({**row, "groups_proposer": "", "change_proposer": "",
                         **{f"label_{w}_{r}": "unclear" for w in ("proposer", "challenger") for r in READINGS},
                         "challenger_disagrees": "", "confidence": "", "look_first": "no",
                         "proposer_reasons": "the fault fails no test on this pool", "challenger_reasons": "",
                         **dict.fromkeys(RESEARCHER, "")})
            continue
        p, c = props.get(k), chals.get(k)
        if p is None:
            errors.append(f"case {k}: no proposal")
            continue
        errors += [f"case {k} proposal: {e}" for e in check_proposal(p, groups)]
        if c is not None:
            errors += [f"case {k} challenge: {e}" for e in check_challenge(c, groups)]
        if errors:
            continue
        cg, cchange = challenged(p, c)
        disagree = [d["group"] + (" (flag)" if d["agree"] == "flag" else "")
                    for d in (c or {}).get("groups", []) if d["agree"] is not True] + \
                   (["change"] if c is not None and not c["change_agree"] else [])
        labels = {f"label_proposer_{r}": label(p["groups"], case["rule_label"], p["change"], r) for r in READINGS}
        labels |= {f"label_challenger_{r}": (label(cg, case["rule_label"], cchange, r) if c is not None else "")
                   for r in READINGS}
        look = (bool(disagree) or c is None or p["confidence"] == "low"
                or len({v for v in labels.values() if v}) > 1
                or any(g["verdict"] == "cannot_judge" for g in p["groups"]))
        rows.append({**row, "groups_proposer": groups_text(p["groups"]), "change_proposer": p["change"], **labels,
                     "challenger_disagrees": ", ".join(disagree) if c is not None else "no challenge yet",
                     "confidence": p["confidence"], "look_first": "yes" if look else "no",
                     "proposer_reasons": " | ".join(f"{g['group']}: {g['reason']}" for g in p["groups"])
                     + f" | change: {p.get('change_reason', '')}" + (f" | notes: {p['notes']}" if p.get("notes") else ""),
                     "challenger_reasons": " | ".join(f"{g['group']}: {g['reason']}" for g in c["groups"]
                                                      if g.get("reason")) if c is not None else "",
                     **dict.fromkeys(RESEARCHER, "")})
    unknown = (set(props) | set(chals)) - {c["case"] for c in data["cases"]}
    if unknown:
        errors.append(f"answers for cases not in failing_tests.json: {sorted(unknown)}")
    if errors:
        print("\n".join(errors))
        raise SystemExit(f"{len(errors)} problem(s); decisions.csv not written")
    out = rating / "decisions.csv"
    if out.exists():
        old = {int(r["case"]): r for r in csv.DictReader(open(out, encoding="utf-8-sig"))}
        for r in rows:                     # keep the researcher's decisions across reruns
            for col in RESEARCHER:
                r[col] = old.get(r["case"], {}).get(col, "")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for col in LABELS:
        print(col, dict(Counter(r[col] for r in rows)))
    print(f"wrote {out}: {len(rows)} cases, {sum(r['look_first'] == 'yes' for r in rows)} marked look_first")
    print(f"wrote {write_review(rating, rows, data, props, chals)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
