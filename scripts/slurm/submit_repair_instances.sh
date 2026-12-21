#!/bin/bash
# CPU array job: RQ5 Phase 3 instance build (protocol_freeze_decisions.md 10.17 §15). No model is called.
# Each array task processes labels[i::N] and skips tasks already done.
#
# Usage (login node, repo root):
#   development tasks first (one job; also the technical check):
#     sbatch --array=0-0 scripts/slurm/submit_repair_instances.sh --tasks dev --out results_tier2_ext/rq5/instances_dev
#   evaluation tasks (e.g. 25 shards):
#     sbatch --array=0-24 scripts/slurm/submit_repair_instances.sh --tasks eval --out results_tier2_ext/rq5/instances
#   earlier runs whose reference failures exclude a task (10.17 §19): add --prior-runs DIR [DIR ...]
#   then, on the login node (read-only, seconds):
#     .venv/bin/python scripts/build_repair_instances.py --combine --out <out> [--phase2 <criteria_matrix.json>]
#
#SBATCH --job-name=rq5_inst
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=08:00:00
#SBATCH --output=logs/slurm_%A_%a.out
#SBATCH --error=logs/slurm_%A_%a.err

set -euo pipefail

CONFIG="config/tier2_extensions.yaml"
OUT="results_tier2_ext/rq5/instances"
TASKS="eval"
PRIOR=()
while [[ $# -gt 0 ]]; do
    case "$1" in
        --config) CONFIG="${2:?}"; shift 2 ;;
        --out) OUT="${2:?}"; shift 2 ;;
        --tasks) TASKS="${2:?}"; shift 2 ;;
        --prior-runs) shift; while [[ $# -gt 0 && "$1" != --* ]]; do PRIOR+=("$1"); shift; done ;;
        *) echo "unknown argument $1" >&2; exit 2 ;;
    esac
done

export MRE_RUNNER_MODULE="meta_real_eval.stage0.runner"
export MRE_CONFIG="${CONFIG}"
source "${SLURM_SUBMIT_DIR:-$(dirname "$0")/../..}/scripts/slurm/_common.sh"

SHARD="${SLURM_ARRAY_TASK_ID:-0}"
SHARDS="${SLURM_ARRAY_TASK_COUNT:-1}"
echo "Job ${SLURM_JOB_ID:-local} shard ${SHARD}/${SHARDS}: repair instances ${TASKS} -> ${OUT}"
"${PY}" -c "import hypothesis; assert hypothesis.__version__ == '6.170.15', hypothesis.__version__"

srun ${SRUN_ARGS[@]+"${SRUN_ARGS[@]}"} "${PY}" scripts/build_repair_instances.py --config "${CONFIG}" --tasks "${TASKS}" \
    --out "${OUT}" --workers "${SLURM_CPUS_PER_TASK:-8}" --shard "${SHARD}" --shards "${SHARDS}" \
    ${PRIOR[@]+--prior-runs "${PRIOR[@]}"}
