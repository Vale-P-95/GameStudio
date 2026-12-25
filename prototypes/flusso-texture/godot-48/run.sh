#!/usr/bin/env bash
# PROTOTYPE - NOT FOR PRODUCTION
# run.sh <name> <demo arguments...>: one measured walk; result.json, log and photos go to /tmp/flusso-48/<name>.
# SLOW = how many times slower than real time the engine clock runs, DISK = simulated disk in MB/s.
# Below about 30 the texture thread waits for lavapipe (it shares a lock with the draw) and looks three times slower.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
name="$1"; shift
mkdir -p "/tmp/flusso-48/$name"
export GODOT="${GODOT:-/home/user/godot48/Godot_v4.8-stable_linux.x86_64}"
[[ /tmp/slow_world.so -nt "$here/slow_world.c" ]] || gcc -O2 -shared -fPIC -o /tmp/slow_world.so "$here/slow_world.c" -ldl
export SLOW_WORLD="${SLOW:-40}" SLOW_WORLD_DISK="${DISK:-500}"
SCREEN=960x540 LD_PRELOAD=/tmp/slow_world.so timeout "${LIMIT:-600}" \
	bash "$here/../../../tools/godot/model_lab/godot_forward.sh" --path "$here" "${SCENE:-demo.tscn}" -- \
	--out="/tmp/flusso-48/$name" "$@" 2>&1 | tee "/tmp/flusso-48/$name/log.txt" | grep -E "RESULT|ERROR|WARN" || true
