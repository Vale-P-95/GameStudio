#!/bin/sh
# Films Wren doing every move on the comparison bench (see wren_bench.md).
# Usage: tools/godot/wren_bench.sh <name> [--moves=walk,run] [--outfit=cold]
# Writes <name>.mp4 (real speed), <name>_slow.mp4 (half speed) and <name>.log
# in $WREN_BENCH_OUT (default /tmp/wren_bench). GODOT picks the editor binary.
set -e
name=$1
shift
cd "$(dirname "$0")/../.."
out=${WREN_BENCH_OUT:-/tmp/wren_bench}
mkdir -p "$out"
[ -e override.cfg ] && { echo "override.cfg exists: move it away first"; exit 1; }
trap 'rm -f override.cfg' EXIT
printf '[display]\nwindow/size/viewport_width=1440\nwindow/size/viewport_height=540\nwindow/size/mode=0\nwindow/stretch/mode="disabled"\n' > override.cfg
wrap=""
[ -z "$DISPLAY" ] && command -v xvfb-run >/dev/null && wrap="xvfb-run -a -s '-screen 0 1920x1080x24'"
eval $wrap '"${GODOT:-godot}"' --path . ${WREN_BENCH_DRIVER:-} --fixed-fps 30 \
	--write-movie "$out/$name.avi" res://tools/godot/wren_bench.tscn -- "$@" > "$out/$name.log" 2>&1
ffmpeg -v error -y -i "$out/$name.avi" -c:v libx264 -crf 20 -pix_fmt yuv420p "$out/$name.mp4"
ffmpeg -v error -y -i "$out/$name.avi" -vf setpts=2*PTS -c:v libx264 -crf 20 -pix_fmt yuv420p "$out/${name}_slow.mp4"
rm "$out/$name.avi"
grep BENCH "$out/$name.log"
echo "$out/$name.mp4"
