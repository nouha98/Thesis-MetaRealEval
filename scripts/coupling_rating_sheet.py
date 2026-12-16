"""Blind rating sheets for the AI-assisted labelling of the 50 uncoupled fault classes (protocol 9.5,
amendment 2026-12-13; post hoc). Runs locally on the output of coupling_failing_tests.py:

    python scripts/coupling_rating_sheet.py --dir results_tier2_ext/coupling/full_v2/qualitative

One sheet per task (cases of a task share the reference): the reference with its docstrings (the
specification), and per case the diff of the fault without docstrings and EVERY failing test, grouped by the
call where the fault first differs (G1, G2, ... in the order of the reach script). Each test is shown cut at
that call; identical cut tests are merged with a count. The sheets show no label, no rule result and no
operator check, so the rater's step-1 verdicts cannot lean on them; step 2's operator part comes from the
rule (coupling_rating_combine.py).

Writes <dir>/ai_rating/: sheets/NN_<task>.md, templates/NN_<task>.json (one entry per case and group, to be
filled by the proposing rater), the two instruction files copied from doc/extensions/coupling_ai_rating/,
README.md and manifest.json (sha256 of everything a rater sees). Cases whose fault fails no test on this pool
are not on a sheet (the combiner labels them unclear).
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "scripts"), str(REPO / "src")]
INSTRUCTIONS = REPO / "doc/extensions/coupling_ai_rating"
DIFF_LINES = 400
LABEL_WORDS = ("weak operator", "missing operator", "no applicable operator", "reference-specific", "rule_label")


def _tok(s: str) -> str:
    """A compared token in readable form: ['str', 'x'] -> 'x' (quoted), ['int', 3] -> 3."""
    s = s.strip()
    m = re.fullmatch(r"\['str', (.*)\]", s, re.S)
    if m:
        return m.group(1)
    m = re.fullmatch(r"\['(?:int|float|bool)', (.*)\]", s, re.S)
    return m.group(1) if m else s


def plain(detail: str) -> str:
    """The pipeline's difference message in words: the reference's side first, then the fault's. A location
    inside the result (s3[0], s1.path) is kept."""
    m = re.match(r"^s\d+((?:\.\w+|\[.*?\])*):\s*", detail)
    where = f"in `{m.group(1)}` of the result: " if m and m.group(1) else ""
    d = detail[m.end():] if m else detail
    if "missing observation" in d:
        return ("an earlier call raised in the fault (its result, an object, is not compared), "
                "so the test stops here")
    if m2 := re.fullmatch(r"raised (\S+) not a (\S+)", d):
        return where + f"reference raises {m2.group(2).replace('builtins.', '')}, " \
                       f"fault raises {m2.group(1).replace('builtins.', '')}"
    if m2 := re.fullmatch(r"raised (\S+)", d):
        return where + f"fault raises {m2.group(1).replace('builtins.', '')}"
    if m2 := re.fullmatch(r"no exception, expected (\S+)", d):
        return where + f"reference raises {m2.group(1).replace('builtins.', '')}, fault does not"
    if m2 := re.fullmatch(r"length (\d+) != (\d+)", d):
        return where + f"reference returns {m2.group(1)} items, fault {m2.group(2)}"
    kinds = {"seq": "a list", "map": "a dict", "str": "a string", "none": "None", "set": "a set", "int": "an int",
             "bool": "a bool", "float": "a float"}
    if (m2 := re.fullmatch(r"(\w+) != (\w+)", d)) and m2.group(1) in kinds and m2.group(2) in kinds:
        return where + f"reference returns {kinds[m2.group(1)]}, fault {kinds[m2.group(2)]}"
    if " != " in d:
        a, b = d.split(" != ", 1)
        return where + f"reference returns {_tok(a)}, fault {_tok(b)}"
    return where + d


def what_differs(t: dict) -> str:
    if t["step"] is None:
        return t["kind"]                     # nontermination, no difference on this rerun, runner error
    return plain(t["detail"])


def group_tests(tests: list[dict]) -> list[dict]:
    """Groups by (call, kind), largest first (the reach script's order), named G1, G2, ..."""
    by: dict = {}
    for t in tests:
        by.setdefault((t["call"], t["kind"]), []).append(t)
    order = sorted(by.items(), key=lambda g: (-len(g[1]), g[0][0], g[0][1]))
    return [{"group": f"G{i}", "call": call, "kind": kind, "tests": sorted(ts, key=lambda t: t["id"])}
            for i, ((call, kind), ts) in enumerate(order, 1)]


def cut(t: dict) -> list[str]:
    return t["steps"][: t["step"] + 1] if t["step"] is not None else t["steps"]


def test_line(t: dict) -> tuple[str, str]:
    """(the calls up to the first difference on one line, what differs there)."""
    return " ; ".join(cut(t)), what_differs(t)


def merged(lines: list) -> list[tuple[int, object]]:
    """(count, line) with identical lines merged, in first-seen order."""
    counts: dict = {}
    for ln in lines:
        counts[ln] = counts.get(ln, 0) + 1
    return [(n, ln) for ln, n in counts.items()]


def kind_words(kind: str) -> str:
    return {"value": "different result", "exception": "the fault raises an exception"}.get(kind, kind)


def diff_lines(reference: str, fault: str) -> list[str]:
    import coupling_operator_reach as reach        # heavy imports, only needed here
    d = list(difflib.unified_diff(reach.bare(reference).splitlines(), reach.bare(fault).splitlines(),
                                  "reference", "fault", n=2, lineterm=""))
    return d[:DIFF_LINES] + ([f"... ({len(d) - DIFF_LINES} more lines)"] if len(d) > DIFF_LINES else [])


def render_case(c: dict, diff: list[str]) -> str:
    groups = group_tests(c["tests"])
    md = [f"## Case {c['case']}", "",
          f"The fault fails {len(c['tests'])} of {c['n_tests']} tests, in {len(groups)} group(s).", "",
          "### Diff of the fault against the reference (docstrings removed; reference −, fault +)", "",
          "```diff", *diff, "```", "",
          "### Failing tests, grouped by the call where the fault first differs", ""]
    for g in groups:
        ex = g["tests"][0]
        md += [f"#### {g['group']} · `{g['call']}` · {kind_words(g['kind'])} · {len(g['tests'])} test(s)", "",
               f"Example (`{ex['id']}`), cut at the first difference:", "", "```python", *cut(ex),
               f"# first difference: {what_differs(ex)}", "```", "",
               f"All {len(g['tests'])} test(s) of {g['group']} (calls up to the first difference; tests "
               "identical up to there share a line):", ""]
        md += [f"- {g['group']}-L{j}{'' if n == 1 else f' ×{n}'}: `{code}`  →  {what}"
               for j, (n, (code, what)) in enumerate(merged([test_line(t) for t in g["tests"]]), 1)]
        md += [""]
    return "\n".join(md)


def render_sheet(task: str, reference: str, cases: list[dict], diffs: dict, index: int, total: int) -> str:
    md = [f"# Sheet {index} of {total}: task {task}", "",
          f"Cases on this sheet: {', '.join(str(c['case']) for c in cases)}.", "",
          "## Reference (the specification is its docstrings and type annotations)", "",
          "```python", reference.rstrip(), "```", ""]
    md += [render_case(c, diffs[c["case"]]) for c in cases]
    text = "\n".join(md)
    bad = [w for w in LABEL_WORDS if w in text.lower()]
    if bad:
        raise SystemExit(f"sheet for {task} contains label words {bad}; the sheets must be blind")
    return text


def template(cases: list[dict]) -> list[dict]:
    return [{"case": c["case"],
             "groups": [{"group": g["group"], "n_tests": len(g["tests"]), "verdict": "", "basis": "", "reason": ""}
                        for g in group_tests(c["tests"])],
             "change": "", "change_reason": "", "confidence": "", "notes": ""} for c in cases]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", type=Path, required=True, help="<run>/qualitative with failing_tests.json")
    args = ap.parse_args()
    src = args.dir / "failing_tests.json"
    data = json.loads(src.read_text(encoding="utf-8"))
    out = args.dir / "ai_rating"
    for sub in ("sheets", "templates"):
        if (out / sub).exists():
            shutil.rmtree(out / sub)
        (out / sub).mkdir(parents=True)
    rated = [c for c in data["cases"] if c["tests"]]
    skipped = [c["case"] for c in data["cases"] if not c["tests"]]
    tasks = sorted({c["task"] for c in rated})
    files = []
    for i, task in enumerate(tasks, 1):
        mine = sorted((c for c in rated if c["task"] == task), key=lambda c: c["case"])
        ref = data["tasks"][task]["reference"]
        diffs = {c["case"]: diff_lines(ref, c["fault"]) for c in mine}
        stem = f"{i:02d}_{task}"
        (out / "sheets" / f"{stem}.md").write_text(render_sheet(task, ref, mine, diffs, i, len(tasks)),
                                                   encoding="utf-8")
        (out / "templates" / f"{stem}.json").write_text(json.dumps(template(mine), ensure_ascii=False, indent=1),
                                                        encoding="utf-8")
        files += [f"sheets/{stem}.md", f"templates/{stem}.json"]
    for name in ("rater_instructions.md", "challenger_instructions.md"):
        shutil.copyfile(INSTRUCTIONS / name, out / name)
        files.append(name)
    for sub in ("proposals", "challenges"):
        (out / sub).mkdir(exist_ok=True)
    readme = [
        "# AI-assisted labelling of the 50 uncoupled fault classes (protocol 9.5, amendment 2026-12-13)", "",
        f"{len(rated)} cases on {len(tasks)} sheets, {sum(len(c['tests']) for c in rated)} failing tests. "
        f"Not on a sheet (the fault fails no test on this pool, so the case is unclear): {skipped or 'none'}.", "",
        "1. Proposer: a fresh session gets `rater_instructions.md`, one sheet and its template, and returns the",
        "   filled template; save it as `proposals/<same name>.json`.",
        "2. Challenger: `python scripts/coupling_rating_bundle.py --dir <qualitative dir>` packs the challenger",
        "   instructions, the rater instructions, the sheet and the proposal into `challenger_bundles/<name>.md`;",
        "   a different model gets that one file and returns its answers; save them unchanged as",
        "   `challenges/<same name>.json`.",
        "3. `python scripts/coupling_rating_combine.py --dir <qualitative dir>` checks both and writes",
        "   `decisions.csv`; the researcher decides every case there.", "",
        "Pilot first: sheets 01 and 02, then all sheets with the final instructions (01 and 02 again).",
        "Never edit a rater's output. A superseded output (the pilot, a rerun) moves to",
        "`proposals/archive/` or `challenges/archive/`, which the combiner does not read.", "",
        "Raters see only the files listed in manifest.json. Earlier labels, the rule result and the",
        "supervisor's answers are not in this folder and must not be given to a rater.", ""]
    (out / "README.md").write_text("\n".join(readme), encoding="utf-8")
    manifest = {"source": {"failing_tests.json": sha(src)},
                "files": {f: sha(out / f) for f in files},
                "cases_rated": [c["case"] for c in rated], "cases_not_rated": skipped}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"wrote {len(tasks)} sheets for {len(rated)} cases into {out}; not rated: {skipped}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
