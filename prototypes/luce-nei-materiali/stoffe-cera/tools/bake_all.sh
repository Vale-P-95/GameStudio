#!/bin/sh
# PROTOTYPE - NOT FOR PRODUCTION
# Copies the models of the game needed by round two in tmp_assets/ (not in git) and bakes them:
#   tools/bake_all.sh <repository of the game with the LFS files>
cd "$(dirname "$0")/.." || exit 1
from="$1/assets/art/3d/environments"
to=tmp_assets/env
for job in "lantern eight_vales/mountain_lantern_pole/mountain_lantern_pole" "candle hollow_plains/interiors/props/candle_15" \
	"tent floe/floe_small_tent/floe_small_tent" "canopy hollow_plains/cloth_tent/cloth_tent" \
	"sail hollow_plains/field_wind_wagon/field_wind_wagon_part_sail" "banner eight_vales/mountain_banners/mountain_banners"; do
	set -- $job
	mkdir -p "$to/$(dirname "$2")"
	cp "$from/$2.glb" "$to/$2.glb"
	python3 -I tools/bake_sheets.py "$1" "$to/$2.glb" "$to/$2_sheet.glb"
done
mkdir -p "$to/hollow_plains/hp_house_kit" "$to/hollow_plains/hp_village_kit" "$to/grain"
cp "$from"/hollow_plains/hp_house_kit/*.png "$to/hollow_plains/hp_house_kit/"
cp "$from"/hollow_plains/hp_village_kit/*.png "$to/hollow_plains/hp_village_kit/"
cp "$from"/hollow_plains/hp_house_kit/hp_grain_*.png "$1"/assets/art/environments/materials/gorge/bark_grain_detail_* \
	"$1"/assets/art/environments/materials/gorge/reed_detail_* "$1"/assets/art/environments/materials/machines/surface_canvas_patched_* "$to/grain/"
rm -f "$to"/grain/*.import
