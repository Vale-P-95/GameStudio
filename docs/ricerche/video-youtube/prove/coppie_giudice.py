"""Coppie concept e gioco senza etichette per il giudice alla cieca.

Uso, dalla cartella di uscita: python3 coppie_giudice.py. Legge le tavole del 26/12/2026 in /mnt/project-files/ambienti/
e stampa la chiave (da non dare al giudice).
"""
import random
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
A='/mnt/project-files/ambienti/'
t=Image.open(A+'luce-e-colori/luce-tutte-le-terre-2026-12-26.jpg').convert('RGB')
c=Image.open(A+'cedar-deep-villaggio/quarto-giro-tavola-prima-dopo.jpg').convert('RGB')
s=t.width/1555
rows=[37,319,602,885,1168,1450,1733]
names=['stillmere','cedar','narrows','pianure','scrivenhold','vales','floe']
random.seed(7); key={}
for i,(n,y) in enumerate(zip(names,rows)):
    if n=='cedar':
        ref=c.crop((0,40,1000,880)); game=c.crop((2020,40,3020,880))
    else:
        ref=t.crop(tuple(int(v*s) for v in (6,y,311,y+259))); game=t.crop(tuple(int(v*s) for v in (628,y,933,y+259)))
    pair=[ref,game]; flip=random.random()<0.5
    if flip: pair=pair[::-1]
    w,h=900,int(900*ref.height/ref.width)
    out=Image.new('RGB',(w*2+20,h+40),(20,20,22)); d=ImageDraw.Draw(out)
    for k,im in enumerate(pair):
        out.paste(im.resize((w,h),Image.LANCZOS),(k*(w+20),40)); d.text((k*(w+20)+10,12),'AB'[k],fill=(255,255,255))
    out.save(f'coppia_{i+1}.jpg',quality=92); key[f'coppia_{i+1}']=(n,'gioco=A' if flip else 'gioco=B')
print(key)
