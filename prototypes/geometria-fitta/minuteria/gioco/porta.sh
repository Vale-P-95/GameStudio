#!/usr/bin/env bash
# Copies Minuteria and its bridge into a copy of the game, as res://minuteria/. Usage: porta.sh <game>
# Then: godot --path <game> --import, and hook=res://minuteria/gioco/minuteria_piane.gd for shot.gd.
set -euo pipefail
from="$(cd "$(dirname "$0")/.." && pwd)"
to="$1/minuteria"
mkdir -p "$to"
for part in calcolo forme gioco; do
	mkdir -p "$to/$part"
	find "$from/$part" -maxdepth 1 -type f \( -name '*.gd' -o -name '*.tscn' -o -name '*.gdshader' -o -name '*.gdshaderinc' -o -name '*.glsl' -o -name '*.glslinc' \) -exec cp -p {} "$to/$part/" \;
done
rm -f "$to"/calcolo/terreno_minuteria.gd "$to"/calcolo/profondita.g*
# Godot does not see that an included .glslinc changed: throw away what it compiled, or old rules run.
rm -f "$1"/.godot/imported/{chiudi,deposito,ombra_contatto,riquadri,semina,vicino,letti_piane,mappe,mip,semina_piane}.glsl-*
