# Helpers for running vLLM through the project's Apptainer image.
#
# Sourced (not executed) by submit_vllm_pilot.sh. These functions only BUILD
# argument arrays and count GPUs; none of them starts a container, so they can be
# unit-tested (tests/test_scripts/test_pilot_tooling.py).
#
# Pattern taken from the working run_qwen36.slurm: `apptainer exec --nv`, the
# model directory bound read-only, `vllm serve <path inside container>`. What that
# script proves is limited to "this one model served once"; it is NOT evidence
# that any given model, parser or flag is supported, so nothing here defaults a
# reasoning parser, tool-call flag, max-model-len or batching flag from it.
#
# Inside the container the model is always /model, and the project's scripts are
# at /opt/mre_scripts (read-only), so the container-side preflight can run there.

MRE_CONTAINER_MODEL_PATH="/model"
MRE_CONTAINER_SCRIPTS_PATH="/opt/mre_scripts"

# mre_apptainer_args IMAGE MODEL_DIR REPO_DIR [RW_DIR]
# Fills APPTAINER_ARGS (everything after `apptainer`, up to and including IMAGE).
#
# Binds: the model dir (ro), the scripts dir (ro), and <repo>/.cache (rw) at the
# SAME path (plus RW_DIR, if given, for container-side reports), because TRITON_CACHE_DIR / XDG_CACHE_HOME / HF_HOME exported by
# _common.sh point into it and must resolve identically inside the container.
# /home is not mounted on the compute nodes, so the container gets its own home
# under <repo>/.cache instead of Apptainer's default $HOME bind.
# Extra flags can be supplied without editing this file via MRE_APPTAINER_EXTRA
# (word-split on purpose, e.g. "--cleanenv"); they are recorded in RUN_INFO.
mre_apptainer_args() {
    local image="$1" model_dir="$2" repo_dir="$3" rw_dir="${4:-}"
    local cache_dir="${repo_dir}/.cache"
    # node-local home with MRE_NODE_LOCAL_COMPILE_CACHE=1 (_common.sh sets MRE_LOCAL_CACHE_DIR); else shared
    local ct_home="${cache_dir}/container_home"
    [[ -n "${MRE_LOCAL_CACHE_DIR:-}" ]] && ct_home="${MRE_LOCAL_CACHE_DIR}/home"
    APPTAINER_ARGS=(
        exec --nv
        --home "${ct_home}:${ct_home}"
        --bind "${model_dir}:${MRE_CONTAINER_MODEL_PATH}:ro"
        --bind "${repo_dir}/scripts:${MRE_CONTAINER_SCRIPTS_PATH}:ro"
        --bind "${cache_dir}:${cache_dir}"
        --env "TRITON_CACHE_DIR=${TRITON_CACHE_DIR:-${cache_dir}/triton}"
        --env "XDG_CACHE_HOME=${XDG_CACHE_HOME:-${cache_dir}/xdg}"
        --env "HF_HOME=${HF_HOME:-${cache_dir}/huggingface}"
        --env "HF_HUB_OFFLINE=1"
        # vLLM gives up on the engine after 600 s by default; cold weight loads of
        # the 27B model from the shared filesystem exceed that, and 1800 s too
        # (qwen38 jobs 5193078/5193080, 5194830, 2026-11-01). Callers keep this
        # equal to their READY_TIMEOUT, so neither clock fires first by accident.
        --env "VLLM_ENGINE_READY_TIMEOUT_S=${VLLM_ENGINE_READY_TIMEOUT_S:-1800}"
    )
    [[ -n "${rw_dir}" ]] && APPTAINER_ARGS+=(--bind "${rw_dir}:${rw_dir}")
    # shellcheck disable=SC2206
    [[ -n "${MRE_APPTAINER_EXTRA:-}" ]] && APPTAINER_ARGS+=(${MRE_APPTAINER_EXTRA})
    APPTAINER_ARGS+=("${image}")
}

# mre_server_args SERVED_NAME PORT TP MAX_LEN PARSER EXTRA
# Fills SERVER_ARGS: the command run INSIDE the container. PARSER and EXTRA may be
# empty; EXTRA is word-split (e.g. "--dtype auto --enable-chunked-prefill").
mre_server_args() {
    local name="$1" port="$2" tp="$3" max_len="$4" parser="${5:-}" extra="${6:-}"
    SERVER_ARGS=(
        vllm serve "${MRE_CONTAINER_MODEL_PATH}"
        --host 127.0.0.1 --port "${port}"
        --served-model-name "${name}"
        --tensor-parallel-size "${tp}"
        --max-model-len "${max_len}"
    )
    [[ -n "${parser}" ]] && SERVER_ARGS+=(--reasoning-parser "${parser}")
    # shellcheck disable=SC2206
    [[ -n "${extra}" ]] && SERVER_ARGS+=(${extra})
    return 0
}

# mre_pick_gpus EXCLUDE_CSV N
#   (stdin: "<index>, <uuid>" per line, as `nvidia-smi --query-gpu=index,uuid --format=csv,noheader`)
# Prints "<indices>|<uuids>" for the first N GPUs whose UUID is not in EXCLUDE_CSV; returns 1 if fewer than N
# are left. The indices are the CUDA_VISIBLE_DEVICES value and the UUIDs are for the record: vLLM reads that
# variable as device numbers (int()), so a UUID in it kills the server during startup (job 5423317).
# Used with MRE_EXCLUDE_GPU_UUIDS: one H200 on kuat2 hung every qwen36 start in CUDA graph capture
# (GPU-c83cbb3f..., jobs 5415677, 5416194, 5420626; eager mode on it ~10x slow, 5416538) while the same job ran on
# the node's other GPUs (5414591).
mre_pick_gpus() {
    local exclude=",${1// /}," need="$2" i u
    local picked=() uuids=()
    while IFS=, read -r i u; do
        i="${i// /}" u="${u// /}"
        [[ -z "${u}" || "${exclude}" == *",${u},"* ]] && continue
        picked+=("${i}") uuids+=("${u}")
        (( ${#picked[@]} == need )) && break
    done
    (( ${#picked[@]} == need )) || return 1
    local IFS=,
    echo "${picked[*]}|${uuids[*]}"
}

# mre_count_gpus [nvidia-smi-command...]  -> number of GPUs it lists.
# Used both on the host and (with `apptainer exec --nv IMAGE nvidia-smi`) inside
# the container, so a binding problem shows up as a count mismatch.
mre_count_gpus() {
    "${@:-nvidia-smi}" -L 2>/dev/null | grep -c '^GPU' || true
}

# mre_count_gpus_except EXCLUDE_CSV [nvidia-smi-command...]  -> number of listed GPUs whose UUID is not excluded.
# Since 2026-12 kuat2 lists its known-bad H200 (GPU-c83cbb3f...) in every job, allocated or not (jobs 5659678,
# 5659679), so with MRE_EXCLUDE_GPU_UUIDS the GPU gate counts only the other GPUs.
mre_count_gpus_except() {
    local exclude=",${1// /}," n=0 u
    shift
    while read -r u; do
        u="${u// /}"
        [[ -n "${u}" && "${exclude}" != *",${u},"* ]] && n=$((n + 1))
    done < <("${@:-nvidia-smi}" --query-gpu=uuid --format=csv,noheader 2>/dev/null)
    echo "${n}"
}

# mre_prefetch_weights MODEL_DIR LOG [BUDGET_S] [PARALLEL]
# Reads every weight file once so vLLM finds them in the page cache, on a clock of
# its own: qwen38 was ready in minutes while another job on the node was reading
# the same files (5193079) and not within 30 min cold (5194830). Seconds and MiB/s
# per file go to LOG. Never fails the job: whatever it misses, the server reads.
mre_prefetch_weights() {
    local model_dir="$1" log="$2" budget="${3:-3600}" parallel="${4:-4}" t0=${SECONDS} rc
    echo "prefetch: $(find -L "${model_dir}" -maxdepth 1 -type f -name '*.safetensors' | wc -l) weight file(s), budget ${budget}s" | tee -a "${log}"
    find -L "${model_dir}" -maxdepth 1 -type f -name '*.safetensors' -print0 \
        | timeout "${budget}" xargs -0 -r -n 1 -P "${parallel}" bash -c '
            s=$(date +%s.%N); cat "$1" > /dev/null; e=$(date +%s.%N)
            awk -v f="${1##*/}" -v b="$(stat -L -c %s "$1")" -v s="$s" -v e="$e" "BEGIN {
                d = e - s; m = b / 1048576
                printf \"%s %.0f MiB %.0f s %.0f MiB/s\n\", f, m, d, m / (d > 0 ? d : 1) }"' _ >> "${log}"
    rc=${PIPESTATUS[1]}
    echo "prefetch: done in $((SECONDS - t0))s rc=${rc}" | tee -a "${log}"
    return 0
}

# mre_startup_sampler LOG [INTERVAL_S]  (run in the background, killed by the job)
# One line per interval, so a server that never comes up leaves evidence: GPU memory
# before the server starts shows leftovers, a rising figure shows weights arriving,
# flat memory with processes in D state shows a blocked read.
mre_startup_sampler() {
    local log="$1" every="${2:-30}"
    while :; do
        printf '%s gpu_mib=%s d_state=%s cached_gib=%s\n' "$(date +%H:%M:%S)" \
            "$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | paste -sd,)" \
            "$(ps -eo stat= | grep -c '^D')" \
            "$(awk '/^Cached:/ { printf "%.0f", $2 / 1048576 }' /proc/meminfo)" >> "${log}"
        sleep "${every}"
    done
}

# mre_seconds_left TIMELEFT -> seconds, from squeue's %L format
# ([D-]HH:MM:SS | MM:SS | SS); -1 for UNLIMITED / NOT_SET / empty.
# Used to stop a generation run cleanly before the job's time limit: the
# runners resume from the response cache and the done markers.
mre_seconds_left() {
    local s="${1:-}" d=0 h=0 m=0 sec=0
    case "${s}" in ""|UNLIMITED|NOT_SET|INVALID) echo -1; return 0 ;; esac
    if [[ "${s}" == *-* ]]; then d="${s%%-*}"; s="${s#*-}"; fi
    local IFS=:
    # shellcheck disable=SC2206
    local parts=(${s})
    case ${#parts[@]} in
        3) h=${parts[0]}; m=${parts[1]}; sec=${parts[2]} ;;
        2) m=${parts[0]}; sec=${parts[1]} ;;
        1) sec=${parts[0]} ;;
    esac
    echo $(( 10#${d} * 86400 + 10#${h} * 3600 + 10#${m} * 60 + 10#${sec} ))
}
