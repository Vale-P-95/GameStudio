#!/bin/bash
# Runs a list of races, one at a time: giro.sh "metodo=celle vista=casa" "..."
cd "$(dirname "$0")/../.." || exit 1
for one in "$@"; do
	echo "== $one"
	# shellcheck disable=SC2086
	LIMIT="${LIMIT:-290}" ./scatto.sh controlli/confronto/gara.gd -- $one 2>&1 |
		grep -vE '^$|WARNING|_free_rids|finalize|^Godot|^Vulkan' | head -20
done
echo FINE
