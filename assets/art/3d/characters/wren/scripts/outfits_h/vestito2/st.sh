for k in ${1:-0 1}; do [ -f tex/basso${k}_texel.npz ] || python3 texel.py raw/basso$k; python3 stoffe_v2.py $k || exit 1; [ $k = 0 ] && [ -z "$2" ] && rm tex/basso0_texel.npz; done
/home/user/bin/blender -b -P vicino2.py 2>&1 | grep -i error; python3 -c "
from PIL import Image
S=Image.new('RGB',(2560,1280))
for i in range(8): S.paste(Image.open(f'/tmp/g/c{i}.png').convert('RGB'),(640*(i%4),640*(i//4)))
S.resize((1800,900)).save('/tmp/g/c.jpg',quality=88)"
