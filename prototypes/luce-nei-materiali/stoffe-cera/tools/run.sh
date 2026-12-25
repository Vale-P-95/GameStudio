#!/bin/sh
# PROTOTYPE - NOT FOR PRODUCTION
# Renders the shots with software Vulkan: tools/run.sh <output folder> [01,02] [prima|dopo]
# SCENE=demo2 for round two
cd "$(dirname "$0")/.." || exit 1
VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout "${LIMIT:-900}" xvfb-run -a -s "-screen 0 960x540x24" \
	"${GODOT:-/tmp/gd/Godot_v4.7.2-stable_linux.x86_64}" --path . --audio-driver Dummy --rendering-method forward_plus \
	--resolution 960x540 "res://${SCENE:-demo}.tscn" -- "$@"
