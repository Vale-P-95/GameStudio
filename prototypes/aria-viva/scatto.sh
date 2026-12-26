#!/bin/bash
# Runs one script or scene of this prototype, also without a GPU (software drawing).
# Usage: ./scatto.sh <script.gd | res://scene.tscn> [-- arguments]   (SIZE=640x360, LIMIT=seconds)
here="$(cd "$(dirname "$0")" && pwd)"
size="${SIZE:-640x360}"
first=("$1")
[[ "$1" == *.gd ]] && first=(-s "$1")
shift
export VK_ICD_FILENAMES="${VK_ICD_FILENAMES-/opt/lavapipe/lvp_icd.json}"
exec timeout "${LIMIT:-300}" xvfb-run -a -s "-screen 0 ${size}x24" \
	"${GODOT:-/home/user/godot/Godot_v4.7.2-stable_linux.x86_64}" --rendering-method forward_plus \
	--audio-driver Dummy --resolution "$size" --path "$here" "${first[@]}" "$@"
