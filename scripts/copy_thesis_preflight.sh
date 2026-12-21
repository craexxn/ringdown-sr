#!/usr/bin/env bash
set -euo pipefail
origin=${1:-"$HOME/Projects/ringdown-main-study-run-002/results/main-study-manjaro-002"}
destination=${2:-"$HOME/Ringdown/Belege"}
member=technical/completion/assessment_report.json
expected=78151ca29a0a3392bcbd1f1709304550aea65bbdebe01c2b559489f0e63fb050
mkdir -p -- "$destination"
target="$destination/assessment_report.json"
tmp=$(mktemp "$destination/.vorlauf-002-XXXXXXXX")
trap 'rm -f -- "$tmp"' EXIT

if [[ -f "$origin/$member" ]]; then
    cat -- "$origin/$member" > "$tmp"
elif [[ -f "$origin" && "$origin" == *.json ]]; then
    cat -- "$origin" > "$tmp"
else
    archive="$origin"
    if [[ -d "$origin" ]]; then
        archive="$origin/archives/main-study-manjaro-002-shared.tar.gz"
    fi
    tar --extract --gzip --to-stdout --occurrence=1 --file="$archive" \
        "main-study-manjaro-002/$member" > "$tmp"
fi
actual=$(sha256sum < "$tmp")
if [[ ${actual%% *} != "$expected" ]]; then
    echo "Abbruch wegen abweichender SHA-256 des Vorlaufberichts." >&2
    exit 1
fi
if [[ -e "$target" || -L "$target" ]]; then
    cmp -- "$tmp" "$target"
else
    ln -T -- "$tmp" "$target"
fi
sha256sum -- "$target"
wc -c -- "$target"
