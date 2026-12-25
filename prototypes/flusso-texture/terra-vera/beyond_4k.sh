#!/usr/bin/env bash
# PROTOTYPE - NOT FOR PRODUCTION
# Puts the 8K rock of beyond_4k.gd in place of the 2K one, inside .godot/imported only.
# beyond_4k.sh make | on | off      (make: about 7 minutes in the cloud)
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$here/../../.." && pwd)"
work=/tmp/beyond4k; mkdir -p "$work/in" "$work/out" "$work/project"
rock="$root/assets/art/3d/environments/cedar_deep/forest_rock_atlas/forest_rock"
for part in albedo normal; do
  live="$root/$(sed -n 's/^path.bptc="res:\/\/\(.*\)"/\1/p' "${rock}_$part.png.import")"
  case "$1" in
    make) cp "${rock}_$part.png" "$work/in/rock_$part.png" ;;
    on) [[ -f "$work/in/rock_$part.ctex" ]] || cp "$live" "$work/in/rock_$part.ctex"
      python3 -I - "$work/in/rock_$part.ctex" "$work/out/rock_$part.fine" "$live" <<'PY'
import struct, sys
today, fine = open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read()
wide, high, levels = *struct.unpack("<2H", today[40:44]), struct.unpack("<I", today[44:48])[0] + 1
assert levels > 1, "import the rock with mipmaps first"
assert len(fine) == wide * high * 16 + wide * high * 4, "the two finer levels do not fit"
head = bytearray(today[:52])  # layout of the engine: see livelli/ctex_chain.gd
struct.pack_into("<2I", head, 8, wide * 4, high * 4)
struct.pack_into("<2HI", head, 40, wide * 4, high * 4, levels + 1)
open(sys.argv[3], "wb").write(bytes(head) + fine + today[52:])
print(sys.argv[3], wide * 4, levels + 2, "levels")
PY
      ;;
    off) cp "$work/in/rock_$part.ctex" "$live" ;;
  esac
done
if [[ "$1" == make ]]; then
  python3 -I -B "$here/../oltre-4k/prep_sources.py" "$root"
  cp -r "$here/../oltre-4k/." "$work/project/"
  cp "$here/beyond_4k.gd" "$work/project/"
  run="$root/tools/godot/model_lab/godot_forward.sh"
  bash "$run" --path "$work/project" --headless --import
  bash "$run" --path "$work/project" -s res://beyond_4k.gd -- "$work/in" "$work/out"
fi
