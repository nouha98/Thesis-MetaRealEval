"""Post-hoc robustness checks R1, R2 and R5 of decisions 10.12 (read-only; primary outputs are never touched).

R1  generator-bug sensitivity (9.9): Stage 5 (H v1, H v1.1), RQ4c primary and A3, on the 55-task cohort and on the
    cohort without the affected tasks (post_227, post_295), with the unchanged analysis functions.
R2  A3 population composition: N_v programs and completions per task (the review samples are drawn from it).
R5  denominators: programs passing P and A2; per reviewed test (validity sample) whether it detects a held-out
    primary group, a documented gain group, and how many P and A2 passing programs it rejects (the 2x2).

    python scripts/robustness_checks.py --config config/tier2_extensions.yaml
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_a3 as aa  # noqa: E402
import analyze_stage5 as s5m  # noqa: E402
import eval_heldout as eh  # noqa: E402
import ext_common as ec  # noqa: E402

EXCLUDE = {"RCE_post_snippet_227", "RCE_post_snippet_295"}       # 9.9 tasks inside the cohort (10.12 R1)
PASS = ("ordinary_pass", "timeout")                              # a timeout is never a detection


def stage5(path: Path, cohorts: dict) -> dict:
    if not path.is_file():
        return {"missing": str(path)}
    g = aa.read(path)
    out = {}
    for name, c in cohorts.items():
        r = s5m.analyse(g, c)
        out[name] = {"tasks": r["graded_tasks"], **{k: r["all"][k] for k in ("completions", "p_pass", "p_and_h", "p_pass_h_fail")},
                     "tasks_with_p_pass_h_fail": r["tasks_with_p_pass_h_fail"],
                     "pass_at_1_original": {m: {k: v.get(k) for k in ("p", "p_and_h", "diff", "diff_ci95")}
                                            for m, v in r["pass_at_1_original"].items()},
                     "rank_p": r["leaderboard_original"]["rank_p"],
                     "rank_p_and_h": r["leaderboard_original"]["rank_p_and_h"]}
    return out


def rq4c(path: Path, cohorts: dict) -> dict:
    if not path.is_file():
        return {"missing": str(path)}
    rows = aa.read(path)["rows"]
    out = {}
    for name, c in cohorts.items():
        p = eh.aggregate([r for r in rows if r["task"] in c])["primary"]
        h_only = Counter(r["task"] for r in rows if r["task"] in c and r["h_detected"] and r["p_killed"] is False
                         and any(x == "primary" or x.startswith("primary/") for x in r["populations"]))
        out[name] = {k: p[k] for k in ("tasks", "groups", "p_detected", "h_detected", "h_only", "mean_task_rate_h_only")}
        out[name]["h_only_ci95"] = p["ci95"]["h_only"]
        out[name]["h_only_by_task"] = dict(h_only.most_common())
    return out


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--a3", type=Path, default=Path("results_tier2_ext/a3"))
    ap.add_argument("--stage5-v1", type=Path, default=Path("results_tier2_ext/stage5/grading.json"))
    ap.add_argument("--stage5-v1-1", type=Path, default=Path("results_tier2_ext/stage5_v1_1/grading.json"))
    ap.add_argument("--heldout-v1", type=Path, default=Path("results_tier2_ext/rq4c/heldout_v1.json"))
    ap.add_argument("--heldout-v1-1", type=Path, default=Path("results_tier2_ext/rq4c/heldout_v1_1.json"))
    ap.add_argument("--review", type=Path, default=Path("a3_review"), help="adopted verdicts (validity, detection)")
    ap.add_argument("--targets", type=Path, default=ec.PROTOCOL_DIR / "a3_targets_v1.json")
    ap.add_argument("--out", type=Path, default=Path("results_tier2_ext/robustness"))
    args = ap.parse_args(argv)
    ec.load_ext_config(args.config)
    cohort = set(aa.read(args.targets)["cohort"])
    if not EXCLUDE <= cohort:
        raise SystemExit(f"ERROR: {sorted(EXCLUDE - cohort)} not in the cohort")
    cohorts = {"cohort_55": cohort, "without_9_9_tasks": cohort - EXCLUDE}

    res = {"excluded": sorted(EXCLUDE),
           "stage5": {"h_v1": stage5(args.stage5_v1, cohorts), "h_v1_1": stage5(args.stage5_v1_1, cohorts)},
           "rq4c": {"h_v1": rq4c(args.heldout_v1, cohorts), "h_v1_1": rq4c(args.heldout_v1_1, cohorts)},
           "a3": {}}

    validity = list(csv.DictReader((args.review / "validity" / "items.csv").open(encoding="utf-8")))
    documented = {r["group"] for r in csv.DictReader((args.review / "detection" / "items.csv").open(encoding="utf-8"))
                  if r["verdict"] == "documented"}
    s5_full = aa.by_group(aa.read(args.stage5_v1), cohort)
    for v in aa.VERSIONS:
        vdir = args.a3 / f"eval_{v}"
        grading = aa.read(vdir / "grading_a3.json")
        r1 = {}
        for name, c in cohorts.items():
            s5 = {k: b for k, b in s5_full.items() if k[0] in c}
            pop = aa.primary_population(s5, aa.by_group(grading, c))
            det = aa.detection(aa.heldout_rows(args.heldout_v1, c), aa.heldout_rows(vdir / "heldout_a3.json", c))
            r1[name] = {"N_programs": len(pop), "N_completions": sum(p["completions"] for p in pop),
                        **{arm: det[arm]["groups"] for arm in ("p", "p_a2", "p_a2_a3")},
                        "of": det["p"]["of"], "beyond_p_a2": det["beyond_p_a2"]["groups"],
                        "beyond_tasks": det["beyond_p_a2"]["tasks"],
                        "beyond_documented": sum(g in documented for g in det["beyond_p_a2"]["list"])}
        # R2 + R5 on the full cohort
        pop = aa.primary_population(s5_full, aa.by_group(grading, cohort))
        pa2 = [b for b in s5_full.values() if b.get("p_pass") and b["h_pass"]]
        by_task = Counter()
        for p in pop:
            by_task[p["task"]] += 1
        heldout = aa.heldout_rows(vdir / "heldout_a3.json", cohort)
        tests = []
        for it in (r for r in validity if r["version"] == v):
            lab, name = it["target"].split("/")[0], it["test"]
            hits = [f"{t}/{g}" for (t, g), r in heldout.items()
                    if t == lab and (r["h_outcomes"] or {}).get(name, "ordinary_pass") not in PASS]
            rej = [p for p in pop if p["task"] == lab and name in p["failing"]]
            tests.append({"id": it["id"], "task": lab, "test": name, "verdict": it["verdict"],
                          "detects_heldout": len(hits), "detects_documented_gain": sum(h in documented for h in hits),
                          "rejects_p_a2_programs": len(rej), "rejects_p_a2_completions": sum(p["completions"] for p in rej)})
        two = Counter((t["verdict"], t["detects_heldout"] > 0, t["rejects_p_a2_programs"] > 0) for t in tests)
        res["a3"][v] = {"r1": r1,
                        "programs_passing_p_a2": len(pa2), "completions_passing_p_a2": sum(len(b["members"]) for b in pa2),
                        "population_by_task": dict(by_task.most_common()),
                        "two_by_two": [{"verdict": k[0], "detects_heldout": k[1], "rejects_p_a2": k[2], "tests": n}
                                       for k, n in sorted(two.items())],
                        "tests": tests}
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "robustness.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    brief = {"stage5": res["stage5"], "rq4c": {h: {c: {k: x[k] for k in x if k != "h_only_by_task"} if "missing" not in x
                                                    else x for c, x in d.items()} if "missing" not in d else d
                                               for h, d in res["rq4c"].items()},
             "a3": {v: {k: x[k] for k in x if k != "tests"} for v, x in res["a3"].items()}}
    print(json.dumps(brief, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
