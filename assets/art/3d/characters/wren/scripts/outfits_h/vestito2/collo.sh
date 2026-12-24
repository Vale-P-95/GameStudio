cd /home/user/gs_test; cp /home/user/work/n3d2/wren_outfit_laced.glb assets/art/3d/characters/wren/outfits/
flock /tmp/godot.lock timeout 400 /home/user/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . --import >/tmp/g/imp.log 2>&1
SCREEN=1400x1400 flock /tmp/godot.lock timeout 200 bash tools/godot/model_lab/godot_forward.sh --path . res://tools/godot/capture_outfit_motion.tscn -- /tmp/g/m0.png 30 "Idle:0.1,Climb:0.3,Crouch_Fwd:0.3" 2 laced >/dev/null 2>&1
for y in -40 0 40; do flock /tmp/godot.lock timeout 200 bash tools/godot/model_lab/godot_forward.sh --path . --write-movie /tmp/g/k$y.png --quit-after 40 -s res://tools/godot/capture_collo.gd -- res://src/resources/equipment/outfits/outfit_laced.tres $y day >/dev/null 2>&1; done
cd /tmp/g; python3 -c "
from PIL import Image
S=Image.new('RGB',(1800,600))
for i,y in enumerate((-40,0,40)): a=Image.open(f'k{y}00000039.png').convert('RGB'); w,h=a.size; a=a.crop(((w-h)//2,0,(w+h)//2,h)); S.paste(a.resize((600,600),3),(600*i,0))
S.save('collo.jpg',quality=92)"; find /tmp/g -name 'k*000000[0-3][0-8].png' -delete
