#!/usr/bin/env bash
# Runs a prototype scene with the renderer of the game, also in a container without a GPU.
# Usage: ./esegui.sh res://<folder>/<scene>.tscn -- <arguments>   (SCREEN=1280x720)
here="$(cd "$(dirname "$0")" && pwd)"
exec bash "$here/../../tools/godot/model_lab/godot_forward.sh" --path "$here" "$@"
