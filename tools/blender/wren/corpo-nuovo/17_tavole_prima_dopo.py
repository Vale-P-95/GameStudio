"""Tavole prima e dopo dalle foto di Godot (/tmp/P*.png prima, /tmp/N*.png adesso, fatte con viste.sh). Uso: 17_tavole_prima_dopo.py cartella_uscita"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
D='/mnt/project-files/wren/corpo-nuovo/';O=sys.argv[1];os.makedirs(O,exist_ok=True)
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
def tavola(nome,tit,righe):
    W=max(sum(i.width+6 for i,_ in r)-6 for r in righe);H=70+sum(r[0][0].height+6 for r in righe)-6;t=Image.new('RGB',(W,H),(24,25,30));d=ImageDraw.Draw(t);y=70
    d.text((18,16),tit+f', {W} x {H} px',font=F(30),fill='white')
    for r in righe:
        x=0
        for i,n in r:t.paste(i,(x,y));d.text((x+12,y+10),n,font=F(26),fill='white',stroke_width=3,stroke_fill='black');x+=i.width+6
        y+=r[0][0].height+6
    t.save(f'{O}/{nome}.jpg',quality=90);print(nome,t.size)
g=lambda a,i:Image.open(f'/tmp/{a}_{i:02d}.png').convert('RGB')
V=('fronte','lato','retro');rif=[]
for f,n in zip(('1-fronte','2-sinistra','3-retro'),V):rif.append((Image.open(D+f'A-{f}.png').convert('RGB').crop((180,0,2380,3200)).resize((880,1280)),'vista approvata, '+n))
c=lambda p,e:[(g(p+'1',i).crop((203,0,1097,1300)).resize((880,1280)),e+', '+n) for i,n in enumerate(V)]
tavola('1-in-piedi','Wren in piedi: vista approvata, prima, adesso. Foto del modello in Godot 4.7.2',[rif,c('P','prima'),c('N','adesso')])
def coppia(nome,tit,q):tavola(nome,tit,[[(g(p+a,i).resize((800,800)),e+', '+n) for a,i,n in q] for p,e in (('P','prima'),('N','adesso'))])
coppia('2-gomito-e-braccio','Gomito e avambraccio, stesse pose e stessa luce. Godot 4.7.2',[('2',0,'gomito 130° fronte'),('2',2,'gomito 130° dietro'),('2',6,'braccia alte'),('2',7,'braccia alte, dietro')])
coppia('3-da-vicino','Volto, polso, braccio aperto, polso piegato. Godot 4.7.2',[('3',6,'volto e collo'),('3',7,'mano e polso'),('3',0,'braccio aperto'),('2',5,'polso piegato')])
