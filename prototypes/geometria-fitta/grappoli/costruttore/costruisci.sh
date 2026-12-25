#!/usr/bin/env bash
# PROTOTYPE - NOT FOR PRODUCTION
# Rebuilds the test asset and its packed clusters. Usage: costruisci.sh [data folder] [voxel metres]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
MESHOPT="${MESHOPT:-/home/user/tools/meshoptimizer}"
DATA="${1:-/home/user/tools/data/grappoli}"
VOXEL="${2:-0.0069}"
mkdir -p "$DATA/bin"
g++ -O3 -std=c++17 -Wall "$HERE/genera_arco.cpp" -o "$DATA/bin/genera_arco" -lpthread
g++ -O3 -DNDEBUG -std=c++17 -Wall -I"$MESHOPT/src" -I"$MESHOPT/demo" "$HERE/costruisci.cpp" "$MESHOPT"/src/*.cpp -o "$DATA/bin/costruisci" -lpthread
"$DATA/bin/genera_arco" "$DATA/arco.src" "$VOXEL" 3
"$DATA/bin/costruisci" build "$DATA/arco.src" "$DATA/arco.grap"
"$DATA/bin/costruisci" check "$DATA/arco.grap" "$DATA/arco.src"
"$DATA/bin/costruisci" dense "$DATA/arco.src" "$DATA/arco.dense"
