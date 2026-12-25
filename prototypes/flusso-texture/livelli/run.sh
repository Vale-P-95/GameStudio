#!/usr/bin/env bash
# PROTOTYPE - NOT FOR PRODUCTION
# run.sh <name> <demo arguments...>: one measured walk; photos and result.json go to /tmp/flusso-livelli/<name>
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
name="$1"; shift
mkdir -p "/tmp/flusso-livelli/$name"
SCREEN=960x540 timeout "${LIMIT:-600}" bash "$here/../../../tools/godot/model_lab/godot_forward.sh" --path "$here" demo.tscn -- \
	--out="/tmp/flusso-livelli/$name" "$@" 2>&1 | tee "/tmp/flusso-livelli/$name/log.txt" | grep -E "RESULT|ERROR|WARN" || true
