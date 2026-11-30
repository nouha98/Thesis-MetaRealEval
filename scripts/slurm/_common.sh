# Shared setup for all SLURM submission scripts.
#
# Sourced (not executed) from submit_*.sh after the #SBATCH header block.
# Responsibilities:
#   * move to the submit directory
#   * make $HOME-dependent tooling work on nodes where /home is not mounted
#   * locate the venv interpreter
#   * run a preflight check so failures show up as a readable message in the
#     .err file instead of a bare "ExitCode 1"
#
# Everything below writes only inside the project directory on /shared.

# --- 1. Working directory -------------------------------------------------
REPO_DIR="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
cd "${REPO_DIR}"

mkdir -p logs results cache

# Which config (and therefore which benchmark -- Tier 1 or Tier 2) this job
# runs against. Submit scripts set this before sourcing this file; it is NOT
# read from a flag here, because by the time this is sourced the caller has
# already parsed its own --config and must pass the result in, same as
# MRE_RUNNER_MODULE below.
export MRE_CONFIG="${MRE_CONFIG:-config/default.yaml}"
CONFIG="${MRE_CONFIG}"

echo "=== preflight ==========================================="
echo "host:        $(hostname)"
echo "job:         ${SLURM_JOB_ID:-<none>} array-task ${SLURM_ARRAY_TASK_ID:-<none>}"
echo "repo:        ${REPO_DIR}"
echo "config:      ${CONFIG}"

# --- 2. HOME / cache redirection -----------------------------------------
# /home is not mounted on the compute nodes of this cluster, so anything that
# writes under $HOME (pip, matplotlib, huggingface, XDG dirs) fails. Point all
# of it at the project directory on /shared.
if [[ -z "${HOME:-}" || ! -d "${HOME}" || ! -w "${HOME}" ]]; then
    export HOME="${REPO_DIR}/.slurm_home"
    mkdir -p "${HOME}"
    echo "HOME:        ${HOME} (redirected — original HOME not usable here)"
else
    echo "HOME:        ${HOME}"
fi

# Belt-and-suspenders against a stale/incorrectly-resolved editable install:
# the venv's editable-install pointer for meta_real_eval can end up recording
# an absolute path under /home (e.g. if the repo is reached via a /home <->
# /shared symlink on the login node when `pip install -e .` is run). /home is
# not mounted on compute nodes, so that pointer 404s there even though the
# venv itself resolves fine. Force the correct src dir onto sys.path so import
# resolution doesn't depend on what got baked into site-packages.
export PYTHONPATH="${REPO_DIR}/src${PYTHONPATH:+:${PYTHONPATH}}"

export HF_HOME="${REPO_DIR}/.cache/huggingface"
export XDG_CACHE_HOME="${REPO_DIR}/.cache/xdg"
export MPLCONFIGDIR="${REPO_DIR}/.cache/matplotlib"
mkdir -p "${HF_HOME}" "${XDG_CACHE_HOME}" "${MPLCONFIGDIR}"

# Triton's default cache root is ~/.triton/cache, resolved to /home/<user>,
# which is not usable on the GPU nodes (PermissionError on '/home/karouin';
# Slurm job 4482778). Pointing it into the project directory on /shared was
# verified writable on starforge (job 4482810). Needed by any job that starts
# vLLM; harmless for CPU-only jobs.
export TRITON_CACHE_DIR="${REPO_DIR}/.cache/triton"
# Opt-in: compile caches (Triton; vLLM's under XDG_CACHE_HOME/vllm) on the node's own /tmp, fresh per job.
# The A3 evaluation jobs 5409143-5409146 (kuat2, 2026-11-28) hung in vLLM's warm-up while reading the compiled
# graphs from /shared, with processes blocked on I/O; the cache is disposable, so a node-local one costs only
# a recompile. HF_HOME stays on /shared.
if [[ "${MRE_NODE_LOCAL_COMPILE_CACHE:-0}" == "1" ]]; then
    _mre_local="/tmp/mre_cache_${USER:-user}_${SLURM_JOB_ID:-local}"
    # MRE_LOCAL_CACHE_DIR also moves the vLLM container's home off /shared (_vllm_container.sh): JIT caches
    # that ignore XDG_CACHE_HOME write under $HOME (qwen36 still hung in CUDA graph capture with only the two
    # variables above moved: jobs 5415677, 5416194).
    export TRITON_CACHE_DIR="${_mre_local}/triton" XDG_CACHE_HOME="${_mre_local}/xdg" MRE_LOCAL_CACHE_DIR="${_mre_local}"
    mkdir -p "${XDG_CACHE_HOME}"
    echo "compile caches: ${_mre_local} (node-local, MRE_NODE_LOCAL_COMPILE_CACHE=1)"
fi
mkdir -p "${TRITON_CACHE_DIR}"

# The HumanEval corpus is pre-staged by scripts/fetch_data.py, so no Hub access
# is needed. Force offline mode so a missing route to huggingface.co fails fast
# and loud rather than hanging until the walltime limit.
export HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-1}"
export HF_DATASETS_OFFLINE="${HF_DATASETS_OFFLINE:-1}"

# --- 3. Interpreter -------------------------------------------------------
PY="${REPO_DIR}/.venv/bin/python"
if [[ ! -x "${PY}" ]]; then
    echo "ERROR: no interpreter at ${PY}" >&2
    echo "       Create the environment on the login node with:" >&2
    echo "         python3 -m venv .venv && .venv/bin/pip install -e ." >&2
    exit 1
fi
echo "python:      ${PY} ($("${PY}" --version 2>&1))"

# --- 4. Import + dataset preflight ---------------------------------------
# Both of these are the failure modes that previously produced a silent
# ExitCode 1 within a second of the job starting.
if ! "${PY}" - <<'PYCHECK'
import importlib
import os
import sys

hint = "       Reinstall on the login node with: .venv/bin/pip install -e ."

try:
    import meta_real_eval  # noqa: F401
except Exception as e:
    sys.exit(f"ERROR: cannot import meta_real_eval ({type(e).__name__}: {e}).\n{hint}")

# Importing the runner pulls in every third-party dependency the job needs
# (pydantic, yaml, dotenv, openai, ...). A missing one shows up here with a
# name instead of as a bare ExitCode 1 seconds into the job.
module = os.environ.get("MRE_RUNNER_MODULE")
if module:
    try:
        importlib.import_module(module)
    except Exception as e:
        sys.exit(f"ERROR: cannot import {module} ({type(e).__name__}: {e}).\n{hint}")
    print(f"runner:      {module} imports cleanly")

if os.environ.get("MRE_SKIP_DATASET_CHECK"):
    # The M0 gate job is what CREATES the RealClassEval manifest this check
    # would otherwise require -- requiring it here would deadlock the one
    # job whose purpose is to produce it.
    print("dataset:     skipped (this job builds/validates the manifest itself)")
else:
    try:
        from meta_real_eval.core.config import Config
        from meta_real_eval.benchmarks import get_benchmark
        cfg = Config.from_yaml(os.environ["MRE_CONFIG"])
        bench = get_benchmark(cfg)
        tasks = bench.load_tasks(cfg.benchmark.tasks)
    except Exception as e:
        sys.exit(f"ERROR: cannot load benchmark tasks via {os.environ['MRE_CONFIG']} "
                 f"({type(e).__name__}: {e}).\n"
                 "       For RealClassEval this usually means the M0 gate hasn't "
                 "been run yet (scripts/slurm/submit_m0_gate.sh).")

    print(f"dataset:     {len(tasks)} {cfg.benchmark.name} tasks available offline")
PYCHECK
then
    echo "ERROR: preflight failed — aborting before submitting work." >&2
    exit 1
fi
echo "========================================================="

# --- 5. srun flags --------------------------------------------------------
# Slurm >= 22.05 no longer propagates --cpus-per-task from sbatch to srun.
SRUN_ARGS=()
if [[ -n "${SLURM_CPUS_PER_TASK:-}" ]]; then
    SRUN_ARGS+=("--cpus-per-task=${SLURM_CPUS_PER_TASK}")
fi
