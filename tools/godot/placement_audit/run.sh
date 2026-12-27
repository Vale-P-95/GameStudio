#!/usr/bin/env bash
# Scansione di uno o più livelli: dump in Godot, poi analisi. Il progetto deve essere importato.
#   tools/godot/placement_audit/run.sh <cartella_uscita> [livello...]
# Serve un renderer (xvfb va bene): in headless le MultiMesh non conservano le posizioni.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
project=$(cd "$here/../../.." && pwd)
out=$1
shift
mkdir -p "$out"
lands=("$@")
[ ${#lands[@]} -gt 0 ] || lands=(stillmere hollow_plains cedar_deep narrows eight_vales scrivenhold floe sentina)
for land in "${lands[@]}"; do
	dir="$out/${land/:/_}"
	timeout 900 xvfb-run -a godot --path "$project" --rendering-driver opengl3 --audio-driver Dummy \
		res://tools/godot/placement_audit/dump.tscn -- "$land" "$dir" >"$out/godot.log" 2>&1 ||
		{ tail -20 "$out/godot.log"; continue; }
	python3 "$here/analyze.py" "$dir" >"$dir.txt"
	head -1 "$dir.txt"
done
