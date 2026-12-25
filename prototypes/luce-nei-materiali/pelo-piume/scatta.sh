#!/bin/sh
# PROTOTYPE - NOT FOR PRODUCTION
# ./scatta.sh model=basajaun zoom=near lights=back,side looks=today,coat
cd "$(dirname "$0")" || exit 1
VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 400 xvfb-run -a -s "-screen 0 960x540x24" \
	"${GODOT:-/tmp/gd/Godot_v4.7.2-stable_linux.x86_64}" --path . --rendering-method forward_plus \
	--resolution "${SIZE:-960x540}" res://demo.tscn -- "$@"
