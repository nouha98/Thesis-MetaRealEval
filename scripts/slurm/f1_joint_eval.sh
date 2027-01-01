#!/bin/bash
# Feature 1 (protocol 10.19 §6, §10 G3b): one run of the joint evaluation (evaluate_fault_populations.py run)
# as a CPU job on a compute node. It executes model-written code (the extension execution policy and the canary
# are required), so it never runs on the login node.
#
# Submit from the Feature 1 checkout (/shared/karouin/Thesis-MetaRealEval-f1), never from the RQ5 checkout.
# G3b dry run on the development tasks: two runs into two folders, then
#   .venv/bin/python scripts/evaluate_fault_populations.py compare <out_a> <out_b>
#
#   sbatch --job-name=f1-eval-dev-a --nice=100 scripts/slurm/f1_joint_eval.sh \
#       --draft results_tier2_ext/sites/draft_dev_r2.json --site-records results_tier2_ext/sites/pilot/site_records.jsonl \
#       --g2 results_tier2_ext/witness/dev_pilot_reviewed/G2.json --out results_tier2_ext/sites/eval_dev_a --workers 8
#
# Exit code 1: at least one task wrote error.txt instead of evaluation.json (see <out>/<task>/error.txt).
#
#SBATCH --job-name=f1-joint-eval
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --output=logs/slurm_%j.out
#SBATCH --error=logs/slurm_%j.err

set -euo pipefail

export MRE_CONFIG="config/tier2_extensions.yaml"
source "${SLURM_SUBMIT_DIR:-$(dirname "$0")/../..}/scripts/slurm/_common.sh"

case "${REPO_DIR}" in
    *-f1) ;;
    *) echo "ERROR: submit from the Feature 1 checkout (a folder ending in -f1), not ${REPO_DIR}" >&2; exit 2 ;;
esac

echo "Job ${SLURM_JOB_ID:-local}: evaluate_fault_populations.py run $*"
srun ${SRUN_ARGS[@]+"${SRUN_ARGS[@]}"} "${PY}" scripts/evaluate_fault_populations.py run --config "${MRE_CONFIG}" "$@"
