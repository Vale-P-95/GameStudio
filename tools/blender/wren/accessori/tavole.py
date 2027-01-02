"""riferimento, prima e dopo affiancati: tavole.py <tavola-3.png> <cartella>"""
import sys;from PIL import Image,ImageDraw,ImageFont
R=Image.open(sys.argv[1]).convert('RGB');k=3.84;W=900
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
def rif(cx,cz,w):   # cx in px della miniatura; 500 px = 1,80 m, terra a 518
    s=500/1.80;y=518-(cz+.01)*s;h=w*s/2;b=[(cx-h)*k,(y-h)*k,(cx+h)*k,(y+h)*k];return R.crop([int(a) for a in b]).resize((W,W),3)
def ap(d,i):return Image.open(f'/tmp/{d}_{i:02}.png').convert('RGB').resize((W,W),3)
def tav(righe,out,tit):
    H=70;T=Image.new('RGB',(W*3+20,H+len(righe)*(W+10)+44),(28,28,30));d=ImageDraw.Draw(T)
    for j,t in enumerate(('RIFERIMENTO (tavola 3)','PRIMA','DOPO')):d.text((j*(W+10)+W/2,H/2),t,font=F(34),fill='white',anchor='mm')
    for i,(r,n) in enumerate(righe):
        for j,x in enumerate((rif(*r),ap('prima',n),ap('dopo',n))):T.paste(x,(j*(W+10),H+i*(W+10)))
    d.text((12,T.height-34),tit,font=F(22),fill=(210,210,210));T.save(out,quality=88)
n='Prima e dopo: Godot 4.7.2 (Vulkan software), scatti 1400×1400 ridotti a 900×900. Riferimento: tavola Higgsfield 3840×2160, ritaglio.'
o=sys.argv[2]
tav([((159.5,.9,1.95),0),((910-51+6,.9,1.95),5)],o+'/13-tavola-intero.jpg',n)
tav([((161,.24,.56),1),((605,.24,.56),4),((161,1.0,.46),2),((262,1.02,.34),3)],o+'/13-tavola-pezzi.jpg',n)
