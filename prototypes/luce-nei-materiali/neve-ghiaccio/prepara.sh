#!/bin/sh
# PROTOTYPE - NOT FOR PRODUCTION
# Copies the few game files the demo needs into tmp_assets/ (git-ignored).
# Usage: ./prepara.sh [root of a game checkout with its LFS files]
set -e
here=$(cd "$(dirname "$0")" && pwd)
game=${1:-$here/../../..}
out=$here/tmp_assets
mkdir -p "$out"
env=$game/assets/art/3d/environments/floe
for piece in floe_ice_arch floe_ice_crystals_a floe_serac_a floe_snow_rock_a floe_icicle_ledge; do
	cp "$env/$piece/$piece.glb" "$out/"
done
python3 - "$game" "$out" <<'PY'
import sys
from PIL import Image
game, out = sys.argv[1:]
floe = game + "/assets/art/environments/materials/floe/floe_"
ground = game + "/assets/art/environments/terrain/terrain_snow_"
kit = game + "/assets/art/3d/environments/hollow_plains/hp_village_kit/hp_village_kit_albedo.png"
for name, path in {
    "ice_albedo": floe + "ice_albedo.webp", "ice_normal": floe + "ice_normal.webp",
    "rock_albedo": floe + "rock_albedo.webp", "rock_normal": floe + "rock_normal.webp",
    "snow_albedo": ground + "albedo.png", "snow_normal": ground + "normal.png",
    "kit_albedo": kit}.items():
    im = Image.open(path).convert("RGB")
    im.thumbnail((2048, 2048), Image.LANCZOS)
    im.save("%s/%s.webp" % (out, name), quality=92)
PY
