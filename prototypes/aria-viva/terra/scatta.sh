#!/bin/bash
# Same view of the real game before and after the living air, also without a GPU.
# Usage: GAME=/path/of/the/game ./scatta.sh [vista=... ora=... modo=oggi,aria misura=960x540 attesa=40]
# Nothing is copied into the game: Godot runs its project and takes our script by its full path.
here="$(cd "$(dirname "$0")" && pwd)"
game="${GAME:-/home/user/banco}"
size=960x540
for one in "$@"; do [[ "$one" == misura=* ]] && size="${one#misura=}"; done
godot="${GODOT:-/home/user/godot/Godot_v4.7.2-stable_linux.x86_64}"
run=("$godot" --rendering-method forward_plus --audio-driver Dummy --fixed-fps 30 --resolution "$size"
	--path "$game" -s "$here/scatti.gd" -- "$@")
if [[ -n "$DISPLAY$WAYLAND_DISPLAY" && -z "$SOFTWARE" ]]; then
	exec "${run[@]}"
fi
export VK_ICD_FILENAMES="${VK_ICD_FILENAMES-/opt/lavapipe/lvp_icd.json}"
exec timeout "${LIMIT:-3000}" xvfb-run -a -s "-screen 0 ${size}x24" "${run[@]}"
