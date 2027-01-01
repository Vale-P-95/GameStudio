import sys,glob
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for n in sys.argv[1:]:
    I=[Image.open(p) for p in sorted(glob.glob(f'tav/{n}_*.png'))];w=I[0].width;h=sum(i.height for i in I);t=Image.new('RGB',(w,h+70),(24,26,31));d=ImageDraw.Draw(t);d.text((20,18),f'Corpo nudo, pieghe: {n[2:].replace("-"," e ")}   |   Blender 5.3.1, Cycles, {w} x {h+70} px   |   colore provvisorio, senza testa',font=ImageFont.truetype(F,28),fill='white');y=70
    for i in I:t.paste(i,(0,y));y+=i.height
    t.save(f'fuori/{n}.jpg',quality=90)
