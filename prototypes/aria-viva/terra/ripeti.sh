#!/bin/bash
# Recorded frames of a land drawn again with the air of a folder: see ripeti.gd.
here="$(cd "$(dirname "$0")" && pwd)"
godot="${GODOT:-/home/user/godot/Godot_v4.7.2-stable_linux.x86_64}"
export VK_ICD_FILENAMES="${VK_ICD_FILENAMES-/opt/lavapipe/lvp_icd.json}"
exec timeout "${LIMIT:-1500}" xvfb-run -a -s "-screen 0 64x64x24" "$godot" --rendering-method forward_plus \
	--audio-driver Dummy --resolution 64x64 --path "$here/.." -s "$here/ripeti.gd" -- "$@"
