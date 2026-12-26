"""Feature 1 (protocol 10.19 §10, G3b): the seeded sample of ok site mutants that the author checks by hand.

    python scripts/f1_hand_check.py --draft results_tier2_ext/sites/draft_dev_r2.json \
        --out results_tier2_ext/sites/pilot --sheet results_tier2_ext/sites/pilot/hand_check.md

The sample is fixed by the seed and the unit files alone: 30 ok options (one per unit at most), spread
evenly over the (model, arm) strata, filled from the other strata if one is short. The sheet shows the
site, the original fragment, the replacement and the lines around it. It shows no test outcome (the unit
files hold none). The question per mutant: is it a single edit at the site, as intended?
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_common as sc  # noqa: E402

N, SEED = 30, 20261224
CONTEXT = 2


def ok_options(out: Path) -> list[dict]:
    """One entry per unit with an ok option: its first ok option (the one that ended the unit's attempts)."""
    rows = []
    for f in sorted((out / "units").glob("*/*/*.json")):
        u = json.loads(f.read_text(encoding="utf-8"))
        for a in u.get("attempts", []):
            ok = [(j, r) for j, r in enumerate(a["results"]) if r["status"] == "ok"]
            if ok:
                j, r = ok[0]
                rows.append({"id": sc.record_id(u["arm"], u["model"], u["site_id"], a["attempt"], j), "task": u["task"],
                             "model": u["model"], "arm": u["arm"], "site_id": u["site_id"], "replacement": r["replacement"],
                             "code": r["code"]})
                break
    return sorted(rows, key=lambda r: r["id"])


def sample(rows: list[dict], n: int = N, seed: int = SEED) -> list[dict]:
    """n rows, spread evenly over (model, arm), seeded; a short stratum is filled from the rest."""
    rng = random.Random(seed)
    strata = defaultdict(list)
    for r in rows:
        strata[(r["model"], r["arm"])].append(r)
    keys = sorted(strata)
    for k in keys:
        rng.shuffle(strata[k])
    per = n // len(keys) if keys else 0
    chosen = [r for k in keys for r in strata[k][:per]]
    rest = [r for k in keys for r in strata[k][per:]]
    rng.shuffle(rest)
    chosen += rest[:max(0, n - len(chosen))]
    return sorted(chosen, key=lambda r: r["id"])


def sheet(chosen: list[dict], draft: dict) -> str:
    L = ["# G3b hand check of site mutants (10.19 §10)", "",
         "For each mutant: is it a single edit at the site, as intended? Answer yes / no, with a comment if no.", ""]
    for i, r in enumerate(chosen, 1):
        site = sc.sites_by_id(draft["tasks"][r["task"]])[r["site_id"]]
        lines = r["code"].split("\n")
        lo, hi = max(0, site.line - 1 - CONTEXT), min(len(lines), site.line + CONTEXT)
        ctx = "\n".join(f"{n + 1:4d}{'>' if n + 1 == site.line else ' '} {lines[n]}" for n in range(lo, hi))
        L += [f"## {i}. {r['id']}", f"- task `{r['task']}`, method `{site.method}`, site `{site.subkind}` "
              f"(kind {site.kind}), line {site.line}, model {r['model']}, arm {r['arm']}",
              f"- original: `{site.original}`", f"- replacement: `{r['replacement']}`", "", "```python", ctx, "```",
              "", "- single edit at the site, as intended (yes / no):", "- comment:", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--draft", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True, help="the pilot directory with units/")
    ap.add_argument("--sheet", type=Path, required=True)
    ap.add_argument("--n", type=int, default=N)
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args(argv)
    draft = json.loads(args.draft.read_text(encoding="utf-8"))
    rows = ok_options(args.out)
    chosen = sample(rows, args.n, args.seed)
    args.sheet.parent.mkdir(parents=True, exist_ok=True)
    args.sheet.write_text(sheet(chosen, draft), encoding="utf-8")
    sc.write_json_atomic(args.sheet.with_suffix(".json"), {"seed": args.seed, "n": args.n, "units_with_ok": len(rows),
                                                          "ids": [r["id"] for r in chosen]})
    print(f"{len(chosen)} of {len(rows)} units with an ok option -> {args.sheet}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
