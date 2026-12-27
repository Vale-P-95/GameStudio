#!/usr/bin/env bash
# PROTOTYPE - NOT FOR PRODUCTION
# Redraws the evidence of the README. Usage: misura.sh [all|clusters] [folder]; "clusters" keeps the
# frames of the dense mesh and of the engine's levels from an earlier run.
WHAT="${1:-all}"
OUT="${2:-/tmp/grappoli}"
HERE="$(cd "$(dirname "$0")" && pwd)"
shot() { "$HERE/prova.sh" out="$OUT/$1" "${@:2}" 2>&1 | grep -E "SCRIPT|SHADER|cannot"; }
FAR="from=24 to=1.5 frames=5"
WALK="from=6 to=3 frames=40"
FOUR="from=9 to=5 frames=6 copies=4 turn=12"
FLAT="magenta=1 debug=1"
if [ "$WHAT" = all ]; then
	for mode in dense engine; do
		shot far-$mode mode=$mode $FAR
		shot walk-$mode mode=$mode $WALK
		shot four-$mode mode=$mode $FOUR
	done
	shot far-dense-flat mode=dense $FAR $FLAT
	shot four-dense-flat mode=dense $FOUR $FLAT
fi
shot far-clusters mode=clusters settle=2 $FAR
shot far-clusters-flat mode=clusters settle=2 $FAR $FLAT
shot walk-clusters mode=clusters pops=1 $WALK
shot four-clusters mode=clusters $FOUR
shot four-clusters-flat mode=clusters $FOUR $FLAT
shot run-hiding mode=clusters $FOUR frames=20
shot run-showing mode=clusters $FOUR frames=20 hide=0
shot colours mode=clusters debug=2 from=3 to=3
echo "frames in $OUT"
