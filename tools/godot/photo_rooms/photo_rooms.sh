#!/usr/bin/env bash
# Takes again the pictures of a room seen from afar (RoomPhoto): after every change to its model,
# its looks or its light.
# Usage: bash tools/godot/photo_rooms/photo_rooms.sh casa_pescatori [paint side] [light side]
# The places the pictures are taken from are in src/levels/narrows_porto/ROOM_foto.tres.
set -euo pipefail
room="$1"
here="$(cd "$(dirname "$0")" && pwd)"
raw="$(mktemp -d)"
trap 'rm -rf "$raw"' EXIT
level="src/levels/narrows_porto"
SCREEN=320x180 bash "$here/../model_lab/godot_forward.sh" --path . \
  res://tools/godot/photo_rooms/photo_rooms.tscn -- \
  "res://$level/$room.tscn" "res://$level/${room}_foto.tres" "$raw"
far="$(sed -n 's/^far = //p' "$level/${room}_foto.tres")"
python3 "$here/pack_photos.py" "$raw" "assets/art/environments/narrows_porto/$room" "$far" \
  "${2:-512}" "${3:-128}"
