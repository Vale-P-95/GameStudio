#!/usr/bin/env bash
# PROTOTYPE - NOT FOR PRODUCTION
# Checks the loader on really imported PNG files: copies this folder into a throwaway project, imports, runs.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d /tmp/flusso-livelli-import.XXXX)"
trap 'rm -rf "$work"' EXIT
cp "$here"/../../*.gd "$here"/*.gd "$work"
# The two pieces are also tried together.
cp "$here"/../../../bisogno/{needed_level,mesh_clusters,view_pose,scene_need}.gd "$work"
godot="${GODOT:-/home/user/godot/Godot_v4.7.2-stable_linux.x86_64}"
cat > "$work/project.godot" <<'P'
config_version=5
[application]
config/name="flusso-livelli-import"
run/main_scene="res://check.tscn"
[autoload]
Boot="*res://boot.gd"
[rendering]
textures/vram_compression/import_s3tc_bptc=true
P
"$godot" --headless --path "$work" -s check.gd -- --make > /dev/null 2>&1 || true
"$godot" --headless --path "$work" --import > "$work/import.txt" 2>&1 || { cat "$work/import.txt"; exit 1; }
code=0
timeout 55 "$godot" --headless --path "$work" -s headless_check.gd > "$work/headless.txt" 2>&1 || code=$?
grep -E "^ok|FAIL|ERROR|failed checks|leaked|crash|   at" "$work/headless.txt" || true
if grep -qE "SCRIPT ERROR|locked|Failed loading|crash" "$work/headless.txt"; then code=1; fi
if [[ "${1:-}" == "--headless-only" ]]; then exit "$code"; fi
SCREEN=320x180 timeout 55 bash "$here/../../../../../tools/godot/model_lab/godot_forward.sh" --path "$work" > "$work/run.txt" 2>&1 || code=1
grep -vE "status < 0|ALSA|audio|^$|at: init" "$work/run.txt"
if grep -q "SCRIPT ERROR" "$work/run.txt"; then code=1; fi
exit "$code"
