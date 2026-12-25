#!/usr/bin/env bash
# PROTOTYPE - NOT FOR PRODUCTION
# Runs the bench on the software renderer. Usage: prova.sh mode=clusters out=/tmp/x from=9 to=2 frames=8 ...
HERE="$(cd "$(dirname "$0")" && pwd)"
export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json LP_NUM_THREADS="${LP_NUM_THREADS:-2}"
exec xvfb-run -a -s "-screen 0 1280x720x24" "${GODOT:-/home/user/tools/godot}" --rendering-method forward_plus --audio-driver Dummy --path "$HERE" -- "$@"
