B=/home/user/bin/blender
[ -n "$2" ] || { python3 texel.py raw/basso0 && python3 texel.py raw/basso1 && python3 stoffe.py; rm tex/basso0_texel.npz tex/basso1_texel.npz; }
$B -b -P innesto2.py 2>&1 | grep -i "error\|line "; $B -b -P accessori.py 2>&1 | grep -i "error:\|line "; $B -b -P monta.py 2>&1 | grep -i "error:\|TOTALE\|valid\|line "
for k in ${1:-volto}; do $B -b -P foto.py -- wren_default.blend $k tieni 2>&1 | grep -i "error"; python3 unisci.py $k; done
