#!/usr/bin/env bash
# Photographs the materials of the 3D library in a small project of its own (no need to import
# the whole game). Usage: tools/godot/material_lab/lab.sh <out_dir> [names ...]   (GODOT=<binary>)
# LIBRARY=<folder> photographs the textures of another folder, such as a trial build.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../../.." && pwd)"
out="$(mkdir -p "$1" && cd "$1" && pwd)"
shift
lab="${LAB:-/tmp/material_lab}"
godot="${GODOT:-godot}"
mkdir -p "$lab/assets/art/shaders" "$lab/assets/art/environments" "$lab/tools/godot"
printf 'config_version=5\n\n[application]\n\nconfig/name="material_lab"\n\n[rendering]\n\nanti_aliasing/quality/msaa_3d=1\n' > "$lab/project.godot"
cp "$repo"/assets/art/shaders/{library3d.gdshader,storybook_ramp.gdshaderinc} "$lab/assets/art/shaders/"
rm -rf "$lab/assets/art/environments/library3d" "$lab/tools/godot/material_lab"
mkdir -p "$lab/assets/art/environments/library3d"
cp "$repo/assets/art/environments/library3d/library3d.gd" "${LIBRARY:-$repo/assets/art/environments/library3d}"/*.{json,webp,import} "$lab/assets/art/environments/library3d/"
cp -r "$repo/tools/godot/material_lab" "$lab/tools/godot/"
if [[ -z "${VK_ICD_FILENAMES:-}" && -f /opt/lavapipe/lvp_icd.json ]]; then export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json; fi
"$godot" --headless --path "$lab" --import > "$lab/import.log" 2>&1
SCREEN="${SCREEN:-1280x720}" GODOT="$godot" bash "$repo/tools/godot/model_lab/godot_forward.sh" \
	--path "$lab" res://tools/godot/material_lab/showroom.tscn -- "$out" "$@" 2>&1 | grep --line-buffered -E "ERROR|shot" || true
