#!/bin/sh
# Renders the comparison to a video with software Vulkan (no GPU needed).
# Usage: demo/render.sh <godot> <creature> <out.mp4> [mode]
set -e
here=$(cd "$(dirname "$0")/.." && pwd)
frames=$(mktemp -d)
[ -f /usr/share/vulkan/icd.d/lvp_icd.json ] && export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json
xvfb-run -a -s "-screen 0 1280x720x24" "$1" --path "$here" --audio-driver Dummy --fixed-fps 60 --resolution 1280x720 -- \
	--creature="$2" --shots="$frames" --mode="${4:-all}"
# Real time first, then turn, stop and blows again at half speed (60 frames made per second).
ffmpeg -y -loglevel error -framerate 60 -i "$frames/f%04d.jpg" -filter_complex \
	"[0:v]split[a][b];[a]fps=30[real];[b]trim=start_frame=170:end_frame=468,setpts=2*(PTS-STARTPTS),fps=30[slow];[real][slow]concat=n=2" \
	-c:v libx264 -pix_fmt yuv420p -crf 20 "$3"
rm -rf "$frames"
