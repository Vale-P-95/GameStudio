"""farsetto accorciato: riferimento, prima e dopo; e le pose. tavole_farsetto.py <tavola-3.png> <cartella>, dalle foto /tmp/prima_NN, dopo_NN, cinque_00"""
import sys;from PIL import Image,ImageDraw,ImageFont
R=Image.open(sys.argv[1]).convert('RGB');k=3.84;W=640;o=sys.argv[2]
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
def rif(cx,cz,w):   # cx in px della miniatura; 500 px = 1,80 m, terra a 518
    s=500/1.80;y=518-(cz+.01)*s;h=w*s/2;return R.crop([int(a) for a in((cx-h)*k,(y-h)*k,(cx+h)*k,(y+h)*k)]).resize((W,W),3)
ap=lambda d,i:Image.open(f'/tmp/{d}_{i:02}.png').convert('RGB').resize((W,W),3)
def tav(tit,righe,out,piede):
    c=len(tit);T=Image.new('RGB',(W*c+10*(c-1),60+len(righe)*(W+10)+34),(28,28,30));d=ImageDraw.Draw(T)
    for j,t in enumerate(tit):d.text((j*(W+10)+W/2,30),t,font=F(26),fill='white',anchor='mm')
    for i,r in enumerate(righe):
        for j,x in enumerate(r):T.paste(x,(j*(W+10),60+i*(W+10)))
    d.text((10,T.height-28),piede,font=F(17),fill=(210,210,210));T.save(o+'/'+out,quality=88)
n='Modello: Godot 4.7.2 (Vulkan software), scatti 1200×1200 ridotti a 640×640. Riferimento: tavola Higgsfield 3840×2160, ritaglio.'
tav(('RIFERIMENTO (tavola 3)','PRIMA','DOPO'),[(rif(159.5,.9,1.95),ap('prima',0),ap('dopo',0)),(rif(159.5,.95,.62),ap('prima',1),ap('dopo',1)),(rif(865,.95,.62),ap('prima',2),ap('dopo',2))],'14-farsetto-corto.jpg',n)
tav(('RIFERIMENTO (tavola 3)','A: COME LA TAVOLA (-8 cm)','B: -5 cm'),[(rif(159.5,.95,.62),ap('dopo',1),ap('cinque',0))],'14-farsetto-due-lunghezze.jpg',n)
tav(('ACCOSCIATO','BRACCIA ALZATE','CORSA, GAMBA SINISTRA','CORSA, GAMBA DESTRA'),[[ap(d,i) for i in(3,4,5,6)] for d in('prima','dopo')],'14-farsetto-pose.jpg','Sopra prima, sotto dopo. '+n.split(' Riferimento')[0])
