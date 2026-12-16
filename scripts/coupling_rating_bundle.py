"""One upload file per sheet for the challenging rater (protocol 9.5, amendment 2026-12-13; post hoc).

    python scripts/coupling_rating_bundle.py --dir results_tier2_ext/coupling/full_v2/qualitative [--sheets 01 02]

For every sheet that has a proposal (ai_rating/proposals/NN_<task>.json), writes
ai_rating/challenger_bundles/NN_<task>.md: the challenger instructions, the rater instructions (attached, as
the challenger instructions say), the sheet, the proposal, and an answer skeleton with one entry per case and
group. The researcher gives this one file to the challenger model and saves its JSON answer, unchanged, as
ai_rating/challenges/NN_<task>.json. Also writes challenger_bundles/manifest.json (sha256 of each bundle and of
the proposal it contains).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


def skeleton(proposal: list[dict]) -> list[dict]:
    return [{"case": p["case"],
             "groups": [{"group": g["group"], "agree": "", "verdict": "", "basis": "", "reason": ""}
                        for g in p["groups"]],
             "change_agree": "", "change": "", "change_reason": "", "notes": ""} for p in proposal]


def bundle(challenger: str, rater: str, sheet: str, proposal: list[dict]) -> str:
    return "\n".join([
        challenger.rstrip(), "", "---", "",
        "# Attached: the rater instructions (they also apply to you)", "", rater.rstrip(), "", "---", "",
        sheet.rstrip(), "", "---", "",
        "# The proposal to check", "", "```json", json.dumps(proposal, ensure_ascii=False, indent=1), "```", "",
        "---", "",
        "# Your answer", "",
        "Fill this skeleton (`agree` is true, false or \"flag\"; `change_agree` is true or false) and return only "
        "the JSON array, with nothing before or after it.", "",
        "```json", json.dumps(skeleton(proposal), ensure_ascii=False, indent=1), "```", ""])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", type=Path, required=True, help="<run>/qualitative with ai_rating/")
    ap.add_argument("--sheets", nargs="*", help="sheet numbers (01 02 ...); default: every sheet with a proposal")
    args = ap.parse_args()
    rating = args.dir / "ai_rating"
    out = rating / "challenger_bundles"
    out.mkdir(exist_ok=True)
    challenger = (rating / "challenger_instructions.md").read_text(encoding="utf-8")
    rater = (rating / "rater_instructions.md").read_text(encoding="utf-8")
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    for prop in sorted((rating / "proposals").glob("*.json")):
        if args.sheets and prop.stem[:2] not in args.sheets:
            continue
        sheet = (rating / "sheets" / f"{prop.stem}.md").read_text(encoding="utf-8")
        proposal = json.loads(prop.read_text(encoding="utf-8"))
        path = out / f"{prop.stem}.md"
        path.write_text(bundle(challenger, rater, sheet, proposal), encoding="utf-8")
        manifest[path.name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                               "proposal_sha256": hashlib.sha256(prop.read_bytes()).hexdigest()}
        print(f"wrote {path}")
    manifest_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
