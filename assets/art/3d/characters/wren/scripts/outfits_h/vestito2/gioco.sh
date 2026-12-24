cd /home/user/gs_test; export SCREEN=1400x1400; F=tools/godot/model_lab/godot_forward.sh; O=res://src/resources/equipment/outfits/outfit_laced.tres
cp /home/user/work/n3d2/wren_outfit_laced.glb assets/art/3d/characters/wren/outfits/
flock /tmp/godot.lock timeout 560 /home/user/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . --import >/tmp/g/imp.log 2>&1
n=0; for c in "Idle:0.1,Walk:0.25,Jog_Fwd:0.3" "Sprint:0.25,Jump_Start:0.6,Climb:0.3" "Blade_Attack:0.45,Crouch_Fwd:0.3,Blade_Spin:0.4" "Pole_Slam:0.4,Ledge_Climb:0.5,Hit_Chest:0.4"; do flock /tmp/godot.lock timeout 200 bash $F --path . res://tools/godot/capture_outfit_motion.tscn -- /tmp/g/m$n.png 30 "$c" 2 laced >/dev/null 2>&1; n=$((n+1)); done
cd /tmp/g; python3 -c "
from PIL import Image
I=[Image.open(f'm{i}.png').convert('RGB') for i in range(4)]; print([i.size for i in I]); w,h=I[0].size
S=Image.new('RGB',(w*2,h*2)); [S.paste(q,(w*(i%2),h*(i//2))) for i,q in enumerate(I)]; S.thumbnail((2000,2000)); S.save('moto.jpg',quality=90)
"
