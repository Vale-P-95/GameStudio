#!/bin/bash
# Lancia una sonda: ./run.sh p3_raggi.gd -- mossa   (immagini in user://, cioe'
# ~/.local/share/godot/app_userdata/aria-probe). Senza disegno software: togliere VK_ICD_FILENAMES.
here="$(cd "$(dirname "$0")" && pwd)"
VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json timeout 100 xvfb-run -a -s "-screen 0 640x360x24" \
	"${GODOT:-/home/user/godot/Godot_v4.7.2-stable_linux.x86_64}" --rendering-method forward_plus \
	--resolution 640x360 --path "$here" -s "$@"
