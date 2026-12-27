cd /home/user/work/n3d2; B=/home/user/bin/blender; [ -z "$1" ] && $B -b -P monta.py 2>&1 | grep -i "error:\|TOTALE" | cut -c1-40
cd /home/user/gs_test; F=tools/godot/model_lab/godot_forward.sh; O=res://src/resources/equipment/outfits/outfit_laced.tres
cp /home/user/work/n3d2/wren_outfit_laced.glb assets/art/3d/characters/wren/outfits/
flock /tmp/godot.lock timeout 560 /home/user/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . --import >/tmp/g/imp.log 2>&1
for y in ${Y:-0 35 -45}; do flock /tmp/godot.lock timeout 300 bash $F --path . --write-movie /tmp/g/f$y.png --quit-after 40 -s res://tools/godot/capture_face.gd -- $O $y day >/dev/null 2>&1; done
cd /tmp/g; python3 -c "
from PIL import Image
S=Image.new('RGB',(1950,900))
for i,y in enumerate(map(int,'${Y:-0 35 -45}'.split())):
    a=Image.open(f'f{y}00000039.png').convert('RGB'); w,h=a.size; a=a.crop(((w-h*13//18)//2,0,(w+h*13//18)//2,h)); S.paste(a.resize((650,900),3),(650*i,0))
print(w,h); S.save('volto.jpg',quality=93)"
find /tmp/g -name 'f*000000[0-3][0-8].png' -delete
