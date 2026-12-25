#!/usr/bin/env bash
# Imports the project and leaves the pictures of the models compressed in video memory (BC7).
# Run it after every update, from the root of the project. GODOT=<binary> to choose the engine.
# The first time takes hours. Wren and the weapons go first: they weigh the most.
set -euo pipefail
godot="${GODOT:-godot}"
pack=res://tools/godot/memory_lens/pack_textures.gd
echo "[1/3] Lettura dei file nuovi"
"$godot" --headless --path . --import
echo "[2/3] Wren e le armi"
"$godot" --headless --path . -s "$pack" -- --write characters/wren weapons/hero
"$godot" --headless --path . --import
echo "[3/3] Tutto il resto"
"$godot" --headless --path . -s "$pack" -- --write
"$godot" --headless --path . --import
