"""Feature 1 isolation check (plan rev. 3, rule 2): no change to a file RQ5 loads.

    python scripts/f1_isolation_check.py [--base main] [--allow config/tier2_extensions.yaml ...]

Lists every path that differs from ``--base`` (committed on the current branch, staged,
unstaged, or untracked) and fails if one of them is in RQ5's import closure. Run it before each
Feature 1 commit and before pulling the Feature 1 branch anywhere RQ5 runs. ``--allow`` names
paths that are known to differ for another reason (for example the parked pin-change files,
which must still stay out of every Feature 1 commit).
"""

from __future__ import annotations

import argparse
import subprocess
import sys

CLOSURE = (
    "scripts/run_repair.py", "scripts/grade_repair.py", "scripts/analyze_rq5.py", "scripts/rq5_impossible.py",
    "scripts/rq5_pilot_job.py", "scripts/ext_common.py",
    "src/meta_real_eval/repair/",
    "src/meta_real_eval/benchmarks/realclasseval_repair.py", "src/meta_real_eval/benchmarks/realclasseval.py",
    "src/meta_real_eval/benchmarks/detection.py", "src/meta_real_eval/benchmarks/witness.py",
    "src/meta_real_eval/benchmarks/contracts.py", "src/meta_real_eval/benchmarks/strategies.py",
    "src/meta_real_eval/benchmarks/scenarios.py", "src/meta_real_eval/benchmarks/forkserver.py",
    "src/meta_real_eval/benchmarks/observe.py", "src/meta_real_eval/benchmarks/outcomes.py",
    "src/meta_real_eval/benchmarks/__init__.py",
    "src/meta_real_eval/oracles/fault_groups.py", "src/meta_real_eval/oracles/coupling.py",
    "src/meta_real_eval/core/sandbox.py", "src/meta_real_eval/core/llm_client.py", "src/meta_real_eval/core/cache.py",
    "src/meta_real_eval/core/config.py", "src/meta_real_eval/core/provenance.py", "src/meta_real_eval/core/canary.py",
    "src/meta_real_eval/core/exec_policy.py",
    "src/meta_real_eval/analysis/statistics.py", "src/meta_real_eval/rq2/generator.py",
    "scripts/slurm/submit_vllm_generate.sh", "scripts/slurm/launch_vllm_generate.sh", "scripts/slurm/_vllm_container.sh",
    "scripts/slurm/launch_vllm_pilot.sh", "scripts/slurm/submit_vllm_pilot.sh", "scripts/slurm/submit_grade_repair.sh",
    "config/tier2_extensions.yaml",
    "config/extensions_protocol/repair_instances_v1.json", "config/extensions_protocol/fault_split_v1.json",
)


def git_lines(*cmd: str) -> list[str]:
    out = subprocess.run(["git", *cmd], capture_output=True, text=True, check=True).stdout
    return [ln for ln in out.splitlines() if ln.strip()]


def changed_paths(base: str) -> set[str]:
    paths = set(git_lines("diff", "--name-only", f"{base}...HEAD"))
    paths |= set(git_lines("diff", "--name-only", "HEAD"))
    paths |= {ln[3:].strip().strip('"') for ln in git_lines("status", "--porcelain", "--untracked-files=all")}
    return paths


def in_closure(path: str) -> bool:
    return any(path == c or (c.endswith("/") and path.startswith(c)) for c in CLOSURE)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--base", default="main")
    ap.add_argument("--allow", nargs="*", default=[])
    args = ap.parse_args(argv)
    hits = sorted(p for p in changed_paths(args.base) if in_closure(p))
    allowed = [p for p in hits if p in args.allow]
    bad = [p for p in hits if p not in args.allow]
    for p in allowed:
        print(f"allowed (keep it out of Feature 1 commits): {p}")
    for p in bad:
        print(f"RQ5 FILE CHANGED: {p}")
    print("isolation check: " + ("FAILED" if bad else "ok"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
