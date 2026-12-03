#!/usr/bin/env bash
# Launch the supplement from its own checkout with the original scientific interpreter.
set -euo pipefail

usage() {
  printf 'Aufruf: bash %s plan|preflight|run|verify|status --source LAUF_002 [--continuation FORTSETZUNG --original-controller PR110] --output ERGAENZUNG\n' "$0" >&2
  exit 2
}

(( $# > 0 )) || usage
action=$1
shift
case "$action" in
  plan|preflight|run|verify|status) ;;
  *) usage ;;
esac
args=()
source_run=''
while (( $# )); do
  (( $# >= 2 )) || usage
  case "$1" in
    --source|--continuation|--original-controller|--output)
      path=$2
      [[ -n $path ]] || usage
      [[ $path == /* ]] || path="$PWD/$path"
      args+=("$1" "$path")
      if [[ $1 == --source ]]; then source_run=$path; fi
      shift 2 ;;
    *) usage ;;
  esac
done
[[ -n $source_run ]] || usage

supplement=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
science=$(git -C "$source_run" rev-parse --show-toplevel)
if [[ $(git -C "$science" rev-parse HEAD) != b13a8eef308959bffcca4cf4ffa5cc11feebf781 || $supplement == "$science" ]]; then
  printf 'Der Quelllauf benötigt den separaten wissenschaftlichen Checkout von Lauf 002.\n' >&2
  exit 1
fi

cd -- "$science"
unset PYTHONHOME VIRTUAL_ENV
export UV_PROJECT_ENVIRONMENT="$science/.venv"
export PYTHONPATH="$science/src" PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export OPENBLAS_CORETYPE=Haswell MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python="$science/.venv/bin/python"
command=(uv run --locked --no-sync "$python" -B "$supplement/scripts/run_matrix_supplement.py" "$action" "${args[@]}")
if [[ $action == status ]]; then
  exec "${command[@]}"
fi
cpu=$("$python" -Bc 'import os; print(min(os.sched_getaffinity(0)))')
if [[ $action == run || $action == preflight ]]; then
  exec systemd-inhibit --what=sleep:idle:handle-lid-switch --mode=block --no-ask-password \
    --who=ringdown-sr --why='Ergänzungsserie ohne Suspend' taskset -c "$cpu" "${command[@]}"
fi
exec taskset -c "$cpu" "${command[@]}"
