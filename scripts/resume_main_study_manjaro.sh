#!/usr/bin/env bash
# Run the external continuation controller with the original study environment.
set -euo pipefail

if [[ $# -ne 5 || $2 != --source || $4 != --output ]]; then
  printf 'Aufruf: bash %s run|verify|status --source LAUF_002 --output FORTSETZUNG\n' "$0" >&2
  exit 2
fi
action=$1
case "$action" in
  run|verify|status) ;;
  *) printf 'Unbekannte Aktion: %s\n' "$action" >&2; exit 2 ;;
esac

source_run=$3
destination=$5
[[ $source_run == /* ]] || source_run="$PWD/$source_run"
[[ $destination == /* ]] || destination="$PWD/$destination"

science_commit=b13a8eef308959bffcca4cf4ffa5cc11feebf781
controller=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
science=$(git -C "$source_run" rev-parse --show-toplevel)
if [[ $(git -C "$science" rev-parse HEAD) != "$science_commit" ]]; then
  printf 'Der Quelllauf benötigt den ursprünglichen wissenschaftlichen Checkout %s.\n' "$science_commit" >&2
  exit 1
fi
for checkout in "$controller" "$science"; do
  changes=$(git -C "$checkout" status --porcelain)
  if [[ -n $changes ]]; then
    printf 'Der Checkout enthält lokale Änderungen: %s\n' "$checkout" >&2
    exit 1
  fi
done
python="$science/.venv/bin/python"
if [[ ! -x $python ]]; then
  printf 'Die ursprüngliche Python-Umgebung fehlt: %s\n' "$python" >&2
  exit 1
fi

cd -- "$science"
unset VIRTUAL_ENV PYTHONHOME
export UV_PROJECT_ENVIRONMENT="$science/.venv"
export PYTHONPATH="$science/src" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export OPENBLAS_CORETYPE=Haswell MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

command=(uv run --locked --no-sync "$python" -B "$controller/scripts/run_main_study_resume.py"
         "$action" --source "$source_run" --output "$destination")
if [[ $action == status ]]; then
  exec "${command[@]}"
fi
cpu=$("$python" -Bc 'import os; print(min(os.sched_getaffinity(0)))')
if [[ $action == run ]]; then
  exec systemd-inhibit --what=sleep:idle:handle-lid-switch --mode=block \
    --who=ringdown-sr --why='Fortsetzung der Hauptserie ohne Suspend' \
    --no-ask-password taskset -c "$cpu" "${command[@]}"
fi
exec taskset -c "$cpu" "${command[@]}"
