#!/bin/sh
# PROTOTYPE - NOT FOR PRODUCTION
# Renders shots with the software Vulkan driver. Usage: ./shoot.sh <folder> <shot>...
cd "$(dirname "$0")" || exit 1
mkdir -p "$1"
VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 550 xvfb-run -a -s "-screen 0 1920x1080x24" \
	"${GODOT:-godot}" --path . --rendering-method forward_plus --resolution "${SIZE:-960x540}" \
	res://demo.tscn -- "$@"
