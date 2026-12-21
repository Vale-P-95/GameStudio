#!/bin/bash
# usage: run_face.sh <glb> <obj> <bcname> <bc_png_in> <workdir> <passes>
set -e
G=$1; O=$2; N=$3; IN=$4; WD=$5; P=${6:-5}
mkdir -p $WD; cp $IN $WD/it0.png
export GLB=$G OBJ=$O BCNAME=$N NPZ=$WD/mesh.npz FIX=1
xvfb-run -a /home/user/bin/blender -b -P /tmp/w3d/imp_any.py -P /tmp/w3d/dump_any.py 2>&1 | grep DUMP
for i in $(seq 1 $P); do p=$((i-1))
  BC=$WD/it$p.png xvfb-run -a /home/user/bin/blender -b -P /tmp/w3d/imp_any.py -P /tmp/w3d/swap_any.py -P /tmp/w3d/emis.py -P /tmp/w3d/headcam_any.py -- $O /tmp/w3d/face16.png > /dev/null 2>&1
  [ $i = 1 ] && cp /tmp/w3d/face16.png $WD/before.png
  python3 /tmp/w3d/clean2d.py > /dev/null; python3 /tmp/w3d/backproj.py $WD/it$p.png $WD/it$i.png > /dev/null
done
BC=$WD/it$P.png xvfb-run -a /home/user/bin/blender -b -P /tmp/w3d/imp_any.py -P /tmp/w3d/swap_any.py -P /tmp/w3d/emis.py -P /tmp/w3d/headcam_any.py -- $O $WD/after.png > /dev/null 2>&1
cp $WD/it$P.png $WD/final.png; echo DONE $WD
