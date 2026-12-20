#!/usr/bin/env bash
# Costruisce la scena di prova di Stillmere e rende le tre varianti di stile.
# Uso: BLENDER_EXE=... bash build_all.sh <cartella_lavoro> [larghezza]
# Skill usate: blender-environment-kits (terrain.py, scatter.py), blender-weather-fx (scene_mood.py),
# blender-hardsurface-modeling (pila bevel + weighted normal sul rudere, in 01), blender-stylized-npr (02).
set -e
REPO="$(cd "$(dirname "$0")/../../../../.." && pwd)"
S="$(cd "$(dirname "$0")" && pwd)"
W="${1:?cartella di lavoro}"; WIDTH="${2:-1920}"
R="uv run -q python $REPO/.claude/skills/blender-core/scripts/run_in_blender.py"
K="$REPO/.claude/skills"
mkdir -p "$W"
$R --empty "$K/blender-environment-kits/scripts/terrain.py" -- --size 70 --res 129 --height 1.4 --type hills \
   --scale 22 --seed 4 --name Terreno --save "$W/s0_terreno.blend"
"$BLENDER_EXE" -b "$W/s0_terreno.blend" --python-exit-code 1 --python "$S/01_build_scene.py" -- "$REPO" "$W/s1_scena.blend" | grep RESULT
# canne lungo la riva (fascia di quota bassa), rocce e ciuffi d'erba sul prato
$R --blend "$W/s1_scena.blend" "$K/blender-environment-kits/scripts/scatter.py" -- --target Terreno --collection Canne_src \
   --density 0.9 --min-distance 0.55 --max-slope 30 --height-min -0.3 --height-max 0.32 --scale 0.8 1.3 --seed 2 --name ENV_Canne --save "$W/s2.blend"
$R --blend "$W/s2.blend" "$K/blender-environment-kits/scripts/scatter.py" -- --target Terreno --collection Rocce_src \
   --density 0.05 --min-distance 2.5 --max-slope 35 --height-min 0.15 --scale 0.5 1.4 --align 0.4 --seed 5 --name ENV_Rocce --save "$W/s3.blend"
$R --blend "$W/s3.blend" "$K/blender-environment-kits/scripts/scatter.py" -- --target Terreno --collection Erba_src \
   --density 2.2 --min-distance 0.3 --max-slope 30 --height-min 0.2 --scale 0.7 1.5 --align 0.5 --seed 9 --name ENV_Erba --save "$W/s4.blend"
# cielo coperto con sole basso nella nebbia (la nebbia volumetrica della skill viene poi tolta: in Godot si fa col valore)
$R --blend "$W/s4.blend" "$K/blender-weather-fx/scripts/scene_mood.py" -- --time morning --elevation 9 --heading 200 \
   --overcast 0.75 --fog-visibility 400 --keep-view --save "$W/stillmere_base.blend"
for v in a b c; do
  "$BLENDER_EXE" -b "$W/stillmere_base.blend" --python-exit-code 1 --python "$S/02_style_variant.py" -- "$v" "$W" "$WIDTH" | grep RESULT
done
"$BLENDER_EXE" -b "$W/stillmere_base.blend" --python-exit-code 1 --python "$S/02_style_variant.py" -- c "$W" "$WIDTH" cut | grep RESULT
