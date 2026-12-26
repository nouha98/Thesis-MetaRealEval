#!/bin/bash
# Feature 1 (protocol 10.19 §4): one generation run of location-based mutants against the gateway (gemma),
# as a CPU job. No generated code is executed. The vLLM models do not use this script: they run through
# launch_vllm_generate.sh --run "scripts/run_site_mutation.py run ...".
#
# Submit from the Feature 1 checkout (/shared/karouin/Thesis-MetaRealEval-f1), never from the RQ5 checkout,
# and only while no RQ5 gemma job runs:
#
#   sbatch --job-name=f1-gemma-pilot --nice=100 scripts/slurm/f1_site_generate.sh \
#       --draft results_tier2_ext/sites/draft_dev_r2.json --out results_tier2_ext/sites/pilot \
#       --llm-config config/tier2_runs/full_innkube.yaml --model gemma4-31b-it --max-concurrent 4 --token-budget 3500000
#
# Exit codes of run_site_mutation.py: 3 = token budget reached (report and ask the author before any rerun);
# 4 = some units got no answer and were not written (rerun the same command to redo them);
# 5 = a request was refused (e.g. credentials, HTTP 400/401/404): the run stopped, fix the cause before any rerun;
# 1 with "INNKUBE_API_KEY ... not set": no .env in this checkout; no call was made.
# The gateway credentials come from .env at the checkout root (link the main checkout's .env into this one).
#
#SBATCH --job-name=f1-site-generate
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=24:00:00
#SBATCH --output=logs/slurm_%j.out
#SBATCH --error=logs/slurm_%j.err

set -euo pipefail

export MRE_CONFIG="config/tier2_extensions.yaml"
source "${SLURM_SUBMIT_DIR:-$(dirname "$0")/../..}/scripts/slurm/_common.sh"

case "${REPO_DIR}" in
    *-f1) ;;
    *) echo "ERROR: submit from the Feature 1 checkout (a folder ending in -f1), not ${REPO_DIR}" >&2; exit 2 ;;
esac

echo "Job ${SLURM_JOB_ID:-local}: run_site_mutation.py run $*"
srun ${SRUN_ARGS[@]+"${SRUN_ARGS[@]}"} "${PY}" scripts/run_site_mutation.py run --config "${MRE_CONFIG}" "$@"
