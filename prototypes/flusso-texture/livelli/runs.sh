#!/usr/bin/env bash
# PROTOTYPE - NOT FOR PRODUCTION
# All the walks of the table in README.md, one after the other (about 30 minutes on 4 busy cores).
# With names as arguments only those are run. Then: python3 table.py
set -euo pipefail
cd "$(dirname "$0")"
while read -r name arguments; do
	if [[ $# -gt 0 && " $* " != *" $name "* ]]; then continue; fi
	# shellcheck disable=SC2086
	bash run.sh "$name" $arguments < /dev/null
done <<'RUNS'
full5 --mode=full --speed=5 --route=5
stream5 --speed=5
stream9 --speed=9
single9 --speed=9 --together=0
lean5 --speed=5 --drop=1
lean9 --speed=9 --drop=1 --lead=0.6
tight5 --speed=5 --budget=128
slow9 --speed=9 --disk=100
fast9 --speed=9 --disk=2000 --upload=32
compare5 --mode=compare --speed=5
compare9 --mode=compare --speed=9
comparetight5 --mode=compare --speed=5 --budget=128
RUNS
