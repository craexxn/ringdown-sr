#!/usr/bin/env bash
# Keep the development-only check separate from the explicit science command.
set -euo pipefail

fail() { printf '%s\n' "$*" >&2; exit 1; }
if (( $# < 3 || $# > 4 )) || [[ ! $1 =~ ^(technical|verify-technical|run|verify)$ ||
      ! $2 =~ ^[0-9a-f]{40}$ || -z $3 || ! ${4-001} =~ ^[0-9]{3}$ ]]; then
  printf 'Aufruf  bash %s technical|verify-technical|run|verify COMMIT ARCHIVORDNER [TECHNIKNUMMER]\n' "$0" >&2
  exit 2
fi
action=$1 expected=$2
archives=$(cd -P -- "$3" && pwd -P) || fail "Archivordner fehlt in $3"
measurements="$archives/hanford-messdaten-20261212-075225Z.zip"
development="$archives/hanford-e64-001.zip"
for input in "$measurements" "$development"; do
  [[ -f $input && ! -L $input && -r $input ]] || fail "Originalarchiv fehlt oder ist umgeleitet  $input"
done
cd -P -- "$(dirname -- "$0")/.."
checkout=$(pwd -P)
output="$checkout/results/hanford-case-manjaro-001"
technical="$checkout/results/hanford-case-technical-manjaro-${4-001}"
head=$(git rev-parse HEAD)
changes=$(git status --porcelain --untracked-files=normal)
[[ $head == "$expected" && -z $changes ]] || fail "Sauberer Checkout auf $expected erforderlich."
[[ -x $checkout/.venv/bin/python ]] || fail "Vorbereitete Python-Umgebung fehlt in $checkout/.venv"
for dir in "$checkout/results" "$output" "$technical"; do
  if [[ -L $dir || ( -e $dir && ! -d $dir ) ]]; then
    fail "Unerwartetes Ziel  $dir"
  fi
done

target=$technical
case "$action" in
  technical)
    if [[ -d $technical && ! -d $technical/final ]]; then
      fail "Unvollständige Technik. Belege erhalten und Ursache prüfen in $technical"
    fi
    if [[ -d $output && ! -d $technical/final ]]; then
      fail "Die ursprüngliche Technik fehlt in $technical"
    fi ;;
  verify-technical)
    [[ -d $technical/final ]] || fail "Technikabschluss fehlt in $technical" ;;
  run|verify)
    target=$output
    [[ -d $technical/final ]] || fail "Zuerst die Technik separat abschließen in $technical"
    for suffix in .zip .zip.sha256 -auswertung.tar.gz -auswertung.tar.gz.sha256; do
      [[ -f $technical$suffix && ! -L $technical$suffix ]] ||
        fail "Technikexport prüfen und mit technical vervollständigen  $technical$suffix"
    done
    if [[ $action == verify && ! -d $output/final ]]; then
      fail "Abschluss der Fallstudie fehlt in $output"
    fi ;;
esac

unset PYTHONHOME PYTHONSAFEPATH VIRTUAL_ENV UV_PROJECT NPY_DISABLE_CPU_FEATURES NPY_ENABLE_CPU_FEATURES
export UV_PROJECT_ENVIRONMENT="$checkout/.venv"
export PYTHONPATH="$checkout/src" PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export OPENBLAS_CORETYPE=Haswell MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JULIA_NUM_THREADS=1,0 PYTHON_JULIACALL_THREADS=1,0 JULIA_NUM_GC_THREADS=1
cpu=$(uv run --locked --no-sync --python 3.12.14 python -c 'import os; print(min(os.sched_getaffinity(0)))')
mkdir -p -- "$checkout/results"
log=$(mktemp "$target-$action-$(date -u +%Y%m%d-%H%M%SZ)-XXXXXX.log")
printf 'Protokoll %s\n' "$log"

systemd-inhibit --what=sleep:idle:handle-lid-switch --mode=block --no-ask-password \
  --who=ringdown-sr --why='Hanford-Fallstudie ohne Suspend' taskset -c "$cpu" \
  bash -s -- "$action" "$expected" "$target" "$technical" "$measurements" "$development" \
  <<'RUN' 2>&1 | tee -- "$log"
set -Eeuo pipefail
action=$1 expected=$2
paths=(--output "$3" --measurements "$5" --development "$6")
if [[ $action == run || $action == verify ]]; then
  paths+=(--technical-output "$4" --execution-commit "$expected")
fi
phase=Vorbereitung
trap 'rc=$?; echo "Abbruch bei $phase (Code $rc). Belege erhalten." >&2; exit "$rc"' ERR
python=(uv run --locked --no-sync --python 3.12.14 python)
# Match the E64 replay on the selected CPU. Unsupported switches cause NumPy warnings.
disabled=$("${python[@]}" -c 'import numpy as np
found = np.show_config(mode="dicts")["SIMD Extensions"]["found"]
print(",".join(f for f in ("AVX512_SPR", "AVX512_ICL", "X86_V4") if f in found))')
if [[ -n $disabled ]]; then
  export NPY_DISABLE_CPU_FEATURES="$disabled"
fi
printf 'NPY_DISABLE_CPU_FEATURES=%s\n' "$disabled"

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
  phase=$1
  check_stage "$phase"
  "${python[@]}" scripts/run_python.py scripts/run_hanford_case.py "$phase" "${paths[@]}" </dev/null
}
invoke "$action"
case "$action" in
  technical) invoke verify-technical ;;
  run) invoke verify ;;
esac
check_stage 'Lesende Abschlussprüfung beendet'
RUN
