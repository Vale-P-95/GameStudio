#!/usr/bin/env bash
# Gira i quattro video della marea in grigio. Uso: gira.sh GODOT CARTELLA
# In CARTELLA restano anche gli .avi grezzi, da buttare a mano.
set -euo pipefail
godot="$1"
mkdir -p "$2"
fuori="$(cd "$2" && pwd)"
cd "$(dirname "$0")"
gira() {
	xvfb-run -a "$godot" --path . --resolution 1280x720 --fixed-fps 24 \
		--write-movie "$fuori/$1.avi" -- --shot="$1" >"$fuori/$1.log" 2>&1
	ffmpeg -v error -y -i "$fuori/$1.avi" -an -c:v libx264 -crf 23 -pix_fmt yuv420p \
		-movflags +faststart "$fuori/marea-$1.mp4"
}
for ripresa in porto gru nave guado; do
	gira "$ripresa" &
done
wait
