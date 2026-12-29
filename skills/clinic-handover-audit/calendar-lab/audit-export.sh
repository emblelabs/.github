#!/bin/bash
# Combine saved calendar exports with the matching fictional calls and tasks.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
kit=${1:-..}
exports=${2:-.}
work=$(mktemp -d /tmp/calendar-audit.XXXXXXXX)
for case_name in baseline checked; do
    source_dir="$kit/examples"
    if [[ "$case_name" == checked ]]; then source_dir="$kit/examples/checked"; fi
    mkdir "$work/$case_name"
    cp "$source_dir"/{tasks,calls}.csv "$work/$case_name/"
    cmp "$exports/$case_name/calendar.csv" "$source_dir/calendar.csv"
    cp "$exports/$case_name/calendar.csv" "$work/$case_name/"
    echo "$case_name"
    python3 -B "$kit/scripts/audit.py" "$work/$case_name" > "$work/$case_name/flags.csv"
    cat "$work/$case_name/flags.csv"
done
cmp "$kit/examples/expected.csv" "$work/baseline/flags.csv"
printf 'call,record,check\n' | cmp - "$work/checked/flags.csv"
echo "Matched both expected outputs. Inspect $work"
