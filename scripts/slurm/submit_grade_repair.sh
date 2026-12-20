#!/bin/bash
# CPU array job: RQ5 hidden grading (protocol_freeze_decisions.md 10.17 §6). No model is called.
# Run only after `grade_repair.py freeze`; each array task grades tasks[i::N] and skips tasks already graded.
#
#   sbatch --array=0-0  scripts/slurm/submit_grade_repair.sh --manifest <draft.json> --instances-dir <dir> --out <out> --double
#   sbatch --array=0-24 scripts/slurm/submit_grade_repair.sh --manifest <manifest.json> --instances-dir <dir> --out <out>
#
#SBATCH --job-name=rq5_grade
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --output=logs/slurm_%A_%a.out
#SBATCH --error=logs/slurm_%A_%a.err

set -euo pipefail

CONFIG="config/tier2_extensions.yaml"
EXTRA=()
while [[ $# -gt 0 ]]; do
    case "$1" in
        --config) CONFIG="${2:?}"; shift 2 ;;
        --manifest|--instances-dir|--out) EXTRA+=("$1" "${2:?}"); shift 2 ;;
        --double) EXTRA+=("--double"); shift ;;
        *) echo "unknown argument $1" >&2; exit 2 ;;
    esac
done

export MRE_RUNNER_MODULE="meta_real_eval.stage0.runner"
export MRE_CONFIG="${CONFIG}"
source "${SLURM_SUBMIT_DIR:-$(dirname "$0")/../..}/scripts/slurm/_common.sh"

SHARD="${SLURM_ARRAY_TASK_ID:-0}"
SHARDS="${SLURM_ARRAY_TASK_COUNT:-1}"
echo "Job ${SLURM_JOB_ID:-local} shard ${SHARD}/${SHARDS}: RQ5 grading ${EXTRA[*]}"
"${PY}" -c "import hypothesis; assert hypothesis.__version__ == '6.170.15', hypothesis.__version__"

srun ${SRUN_ARGS[@]+"${SRUN_ARGS[@]}"} "${PY}" scripts/grade_repair.py grade --config "${CONFIG}" "${EXTRA[@]}" \
    --shard "${SHARD}" --shards "${SHARDS}"
