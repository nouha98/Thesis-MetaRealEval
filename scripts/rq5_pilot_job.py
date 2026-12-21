"""One job per model for the RQ5 pilot (decisions 10.17 §11, §21): the G5c probe and the pilot units, then the
impossible-variant probe (arm A, R = 1), against the same server, so a vLLM model is loaded once.

    scripts/slurm/launch_vllm_generate.sh ... --max-model-len 98304 \
        --run "scripts/rq5_pilot_job.py --llm-config <cfg> --model <id> [--v-workers 4] [--skip-pilot]"

The impossible-variant manifest must be rendered (rq5_impossible.py render) before the job starts.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_repair  # noqa: E402

DEV = "results_tier2_ext/rq5/instances_dev/repair_instances_v1.draft.json"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--llm-config", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--v-workers", default="4")
    ap.add_argument("--pilot-manifest", default=DEV)
    ap.add_argument("--pilot-out", default="results_tier2_ext/rq5/pilot")
    ap.add_argument("--impossible-out", default="results_tier2_ext/rq5/impossible")
    ap.add_argument("--skip-pilot", action="store_true", help="only the impossible-variant probe (e.g. gemma)")
    args = ap.parse_args(argv)
    imp = Path(args.impossible_out)
    if not (imp / "manifest.json").is_file():
        raise SystemExit(f"ERROR: {imp / 'manifest.json'} missing; run rq5_impossible.py render first")
    common = ["--llm-config", args.llm_config, "--model", args.model, "--v-workers", args.v_workers]
    rc = 0
    if not args.skip_pilot:
        rc = run_repair.main(["run", "--probe", "--manifest", args.pilot_manifest, "--out", args.pilot_out,
                              "--runs", "3", *common])
    return max(rc, run_repair.main(["run", "--arms", "A", "--runs", "1", "--manifest", str(imp / "manifest.json"),
                                    "--out", str(imp), *common]))


if __name__ == "__main__":
    sys.exit(main())
