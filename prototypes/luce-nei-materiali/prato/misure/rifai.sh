#!/bin/sh
# PROTOTYPE - NOT FOR PRODUCTION
# Traces the truth again (about 6 minutes on 4 cores). Needs gcc and GODOT.
cd "$(dirname "$0")" || exit 1
"${GODOT:-godot}" --headless --path .. -s res://misure/export_meadow.gd || exit 1
gcc -O3 -march=native -o tracer tracer.c -lm || exit 1
./tracer meadow.bin 0 0.375 > meadow.txt &
./tracer tall.bin 0 0.53 > tall.txt &
./tracer barley.bin 0 0.83 > barley.txt &
./tracer tall.bin 0.2 0.53 > tall_bow.txt &
wait
