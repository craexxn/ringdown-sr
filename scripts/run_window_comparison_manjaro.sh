#!/usr/bin/env bash
# One frozen checkout for the preflight, paired searches and read-only replay.
set -euo pipefail
if (( $# < 2 || $# > 3 )) || [[ ! $1 =~ ^(run|verify)$ || ! $2 =~ ^[0-9a-f]{40}$ || ! ${3:-001} =~ ^[0-9]{3}$ ]]; then
  printf 'Aufruf: bash %s run|verify COMMIT [TECHNIKNUMMER]\n' "$0" >&2
  exit 2
fi

cd -- "$(dirname -- "$0")/.."
checkout=$(pwd -P)
expected=$2
projects=${RINGDOWN_PROJECTS:-"$HOME/Projects"}
source_root="$projects/ringdown-main-study-run-002"
pr110="$projects/ringdown-main-study-fortsetzung"
pr111="$projects/ringdown-main-study-matrix"
output="$checkout/results/window-manjaro-001"
technical="$checkout/results/window-technical-manjaro-${3:-001}"

check_checkout() {
  local head changes
  head=$(git -C "$1" rev-parse HEAD)
  changes=$(git -C "$1" status --porcelain --untracked-files=normal)
  if [[ $head != "$2" || -n $changes ]]; then
    printf 'Erwartet wird ein sauberer Checkout auf %s in %s\n' "$2" "$1" >&2
    exit 1
  fi
}
check_checkout "$checkout" "$expected"
check_checkout "$source_root" b13a8eef308959bffcca4cf4ffa5cc11feebf781
check_checkout "$pr110" a1c67fc2806e2401aabf0b9a39a5eeb2a120bc0a
check_checkout "$pr111" 1ef9622f0ba245ec1618233785b2c0d3929365ea
for tree in "$checkout" "$source_root"; do
  if [[ ! -x "$tree/.venv/bin/python" ]]; then
    printf 'Vorbereitete Umgebung fehlt in %s\n' "$tree" >&2
    exit 1
  fi
done
for dir in "$checkout/results" "$output" "$technical"; do
  if [[ -L $dir || ( -e $dir && ! -d $dir ) ]]; then
    printf 'Unerwartetes Ziel: %s\n' "$dir" >&2
    exit 1
  fi
done
if [[ -d $technical && ! -d $technical/final ]]; then
  printf 'Unvollständige Technik. Belege erhalten und die Ursache prüfen: %s\n' "$technical" >&2
  exit 1
fi
if [[ ( -d $output || $1 == verify ) && ! -d $technical ]]; then
  printf 'Die ursprüngliche Technik fehlt in %s\n' "$technical" >&2
  exit 1
fi

unset PYTHONHOME PYTHONSAFEPATH VIRTUAL_ENV UV_PROJECT NPY_DISABLE_CPU_FEATURES NPY_ENABLE_CPU_FEATURES
export UV_PROJECT_ENVIRONMENT="$checkout/.venv"
export PYTHONPATH="$checkout/src" PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export OPENBLAS_CORETYPE=Haswell MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JULIA_NUM_THREADS=1,0 PYTHON_JULIACALL_THREADS=1,0 JULIA_NUM_GC_THREADS=1
cpu=$(uv run --locked --no-sync --python 3.12.14 python -c 'import os; print(min(os.sched_getaffinity(0)))')
mkdir -p -- "$checkout/results"
log=$(mktemp "$output-$1-$(date -u +%Y%m%d-%H%M%SZ)-XXXXXX.log")
printf 'Protokoll %s\n' "$log"

systemd-inhibit --what=sleep:idle:handle-lid-switch --mode=block --no-ask-password \
  --who=ringdown-sr --why='Fenstervergleich ohne Suspend' taskset -c "$cpu" \
  bash -s -- "$1" "$expected" "$output" "$technical" "$source_root/results" "$pr110" "$pr111" \
  <<'RUN' 2>&1 | tee -- "$log"
set -Eeuo pipefail
action=$1 expected=$2 output=$3 technical=$4
paths=(--source "$5/main-study-manjaro-002" --continuation "$5/main-study-manjaro-002-fortsetzung"
       --original-controller "$6" --matrix-controller "$7" --matrix "$5/main-study-matrix-manjaro-001"
       --technical-output "$technical" --output "$output")
python=(uv run --locked --no-sync --python 3.12.14 python)
check_stage() {
  local head changes
  head=$(git rev-parse HEAD)
  changes=$(git status --porcelain --untracked-files=normal)
  [[ $head == "$expected" && -z $changes ]] || { echo 'Ausführungsstand verändert.' >&2; exit 1; }
  printf '\n[%s] %s  %s\n' "$(date -u +%FT%TZ)" "$1" "$head"
  "${python[@]}" -c 'import os, time
cpu = os.sched_getaffinity(0)
if len(cpu) != 1:
    raise SystemExit("Expected one CPU")
print("CPU", min(cpu), "realtime", time.time(), "monotonic", time.monotonic(),
      "boottime", time.clock_gettime(time.CLOCK_BOOTTIME))'
}
invoke() {
  check_stage "$1"
  "${python[@]}" scripts/run_python.py scripts/run_window_comparison.py "$@" </dev/null
}
phase=Vorbereitung
trap 'rc=$?; echo "Abbruch bei $phase (Code $rc). Belege erhalten." >&2; exit "$rc"' ERR
if [[ $action == run ]]; then
  # A published preflight can finish an interrupted export without another fit.
  if [[ ! -d $technical || ! -f $technical.zip || ! -f $technical.zip.sha256 ||
        ! -f $technical-auswertung.tar.gz || ! -f $technical-auswertung.tar.gz.sha256 ]]; then
    phase=Technik
    invoke technical --output "$technical"
  fi
  phase=Fenstervergleich
  invoke run "${paths[@]}"
fi
phase=Abschlussprüfung
invoke verify "${paths[@]}"
check_stage 'Lesende Abschlussprüfung beendet'
RUN
