#!/usr/bin/env bash
# Imports the project and leaves the pictures of the models compressed in video memory (BC7).
# Run it after every update, from the root of the project. GODOT=<binary> to choose the engine.
set -euo pipefail
godot="${GODOT:-godot}"
echo "[1/3] Lettura dei file nuovi"
"$godot" --headless --path . --import
echo "[2/3] Scelta delle immagini da comprimere"
"$godot" --headless --path . -s res://tools/godot/memory_lens/pack_textures.gd -- --write
echo "[3/3] Compressione: la prima volta puo' durare piu' di un'ora"
"$godot" --headless --path . --import
