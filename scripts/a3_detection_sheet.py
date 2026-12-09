"""Post-hoc check of A3 secondary measure (a) (decisions 10.11; NOT pre-registered): for every held-out
primary group that A3 vN detects and P + A2 do not, show the skeleton, the fault's diff against the
reference and the A3 tests that detect it, so each group can be judged:

  documented    at least one detecting A3 test fails because the fault breaks a docstring-stated property
  undocumented  every detecting test fails only on a detail the docstring leaves open (name, shape, order, ...)
  unclear       the docstring is genuinely open on the point

Read-only (no code is executed). Inputs as in `analyze_a3.py report`; writes <a3>/detection_review/{sheet.md, items.csv}.

    python scripts/a3_detection_sheet.py --config config/tier2_extensions.yaml
"""

from __future__ import annotations

import argparse
import csv
import difflib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_a3 as aa  # noqa: E402
import ext_common as ec  # noqa: E402

from meta_real_eval.benchmarks import get_benchmark  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--a3", type=Path, default=Path("results_tier2_ext/a3"))
    ap.add_argument("--heldout-a2", type=Path, default=Path("results_tier2_ext/rq4c/heldout_v1.json"))
    ap.add_argument("--targets", type=Path, default=ec.PROTOCOL_DIR / "a3_targets_v1.json")
    ap.add_argument("--ungated", action="store_true")
    args = ap.parse_args(argv)
    cfg = ec.load_ext_config(args.config)
    tasks, _ = ec.load_tasks(cfg, args.ungated)
    bench = get_benchmark(cfg)
    baseline = Path(cfg.extensions.baseline_scores)
    tgt = aa.read(args.targets)
    cohort = set(tgt["cohort"])
    witness = Path(tgt["witness"])
    a2_det = aa.heldout_rows(args.heldout_a2, cohort)

    groups: dict[tuple, dict] = {}
    for v in aa.VERSIONS:
        vdir = args.a3 / f"eval_{v}"
        tests = aa.a3_tests(vdir)
        rows = aa.heldout_rows(vdir / "heldout_a3.json", cohort)
        for key in aa.detection(a2_det, rows)["beyond_p_a2"]["list"]:
            lab, gid = key.split("/")
            r = rows[(lab, gid)]
            hit = sorted(n for n, o in (r["h_outcomes"] or {}).items()
                         if o not in ("ordinary_pass", "timeout") and n in tests.get(lab, {}))
            g = groups.setdefault((lab, gid), {"versions": {}})
            g["versions"][v] = [{"name": n, "outcome": r["h_outcomes"][n], **tests[lab][n]} for n in hit]

    records = {}
    out = args.a3 / "detection_review"
    out.mkdir(parents=True, exist_ok=True)
    L = ["# A3 detection beyond P + A2: does the detected fault break the docstring? (post hoc, decisions 10.11)", "",
         "Per group: *documented* / *undocumented* / *unclear* (see the script docstring). Judge against the "
         "skeleton only. Write the verdicts in `items.csv`.", ""]
    items = []
    for i, ((lab, gid), g) in enumerate(sorted(groups.items()), 1):
        task = tasks[lab]
        if lab not in records:
            records[lab] = {r["record_id"]: r for r in ec.collect_fault_records(bench, task, baseline)}
        wit = aa.read(witness / lab / "witness.json")
        rep = next(x["representative"] for x in wit["groups"] if x["group_id"] == gid)
        code = records[lab][rep]["code"]
        diff = "".join(difflib.unified_diff(task.reference_code.splitlines(True), code.splitlines(True),
                                            "reference", "fault", n=2))
        iid = f"D-{i}"
        items.append({"id": iid, "group": f"{lab}/{gid}", "versions": "+".join(sorted(g["versions"])), "verdict": "",
                      "note": ""})
        L += [f"## {iid}: {lab}/{gid} (detected by {', '.join(sorted(g['versions']))})", "",
              "<details><summary>skeleton</summary>", "", "```python", task.prompt.strip(), "```", "", "</details>", "",
              "Fault (diff against the reference):", "", "```diff", diff.strip(), "```", ""]
        for v, ts in sorted(g["versions"].items()):
            for t in ts:
                L += [f"Detecting A3 {v} test `{t['name']}` ({t['model']}, outcome {t['outcome']}):", "",
                      "```python", t["code"].strip(), "```", ""]
        L += ["Verdict (documented / undocumented / unclear): ______", ""]
    (out / "sheet.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    if (out / "items.csv").is_file() and any(r.get("verdict") for r in aa.read_items(out / "items.csv")):
        raise SystemExit(f"ERROR: {out / 'items.csv'} already holds verdicts; it is never overwritten")
    with (out / "items.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "group", "versions", "verdict", "note"])
        w.writeheader()
        w.writerows(items)
    print(json.dumps({"groups": len(items), "by_versions": {k: sum(i["versions"] == k for i in items)
                                                             for k in ("v1", "v2", "v1+v2")},
                      "out": str(out)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
