#!/usr/bin/env bash
# Imports the project and leaves the pictures of the models compressed in video memory (BC7).
# Run it after every update, from the root of the project. GODOT=<binary> to choose the engine.
set -euo pipefail
godot="${GODOT:-godot}"
"$godot" --path . --import
"$godot" --headless --path . -s res://tools/godot/memory_lens/pack_textures.gd -- --write
"$godot" --path . --import
