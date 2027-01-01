"""Tavole per il giudizio dalle foto di Godot: 05_tavole.py <cartella d'uscita>. Foto attese in /tmp: w1 (in piedi x3), w2 (camicia e calzoni da soli), w3 (da vicino), d1 d2 d3 (dodici pose)"""
import sys,numpy as np;from PIL import Image,ImageDraw,ImageFont
U=sys.argv[1];T='/mnt/project-files/wren/tavole-definitive/';ft=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
def foto(n,i):return Image.open(f'/tmp/{n}_{i:02d}.png').convert('RGB')
def cella(im,w,h,te):
    k=max(w/im.width,h/im.height);im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS);x,y=(im.width-w)//2,(im.height-h)//2;im=im.crop((x,y,x+w,y+h));ImageDraw.Draw(im).text((12,10),te,font=ft(22),fill='white',stroke_width=3,stroke_fill='black');return im
def intera(im,w,h,te):
    k=min(w/im.width,h/im.height);im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS);o=Image.new('RGB',(w,h),im.getpixel((3,3)));o.paste(im,((w-im.width)//2,(h-im.height)//2));return cella(o,w,h,te)
def tavola(righe,titolo,nome):
    W=max(sum(c.width for c in r)+6*(len(r)-1) for r in righe);H=54+sum(r[0].height+6 for r in righe);t=Image.new('RGB',(W,H),(24,24,28));ImageDraw.Draw(t).text((14,12),titolo,font=ft(26),fill='white');y=54
    for r in righe:
        x=0
        for c in r:t.paste(c,(x,y));x+=c.width+6
        y+=r[0].height+6
    t.save(f'{U}/{nome}',quality=92);print(nome,t.size)
a=Image.open(T+'3-vestito.png').convert('RGB');b=Image.open(T+'7-vestito-smontato.png').convert('RGB')
def rit(im,c):return im.crop([int(v*im.width) if i%2==0 else int(v*im.height) for i,v in enumerate(c)])
tg=[(.005,.0,.305,1),(.52,.0,.69,1),(.70,.0,.995,1)]
c=lambda i,x0,x1:foto('w1',i).crop((int(x0*foto('w1',i).width),0,int(x1*foto('w1',i).width),foto('w1',i).height))
tavola([[cella(rit(a,q),w,1000,t) for q,w,t in zip(tg,(560,330,560),('tavola approvata, fronte','lato','retro'))],[cella(c(i,x,1-x),w,1000,t) for i,x,w,t in((0,.2,560,'adesso in Godot, fronte'),(1,.3,330,'lato'),(2,.2,560,'retro'))]],'Camicia e calzoni in piedi (giacca, farsetto, cintura e stivali vengono dopo)','1-in-piedi.jpg')
tavola([[cella(rit(b,(.005,.02,.225,.37)),700,620,'tavola approvata, camicia'),cella(foto('w2',0),700,620,'adesso in Godot')],[intera(rit(b,(.865,.015,.985,.455)),700,1000,'tavola approvata, calzoni'),cella(foto('w2',1).crop((180,0,1220,1400)),700,1000,'adesso in Godot')]],'I due capi da soli','2-capi.jpg')
tavola([[cella(foto('w3',i),640,640,t) for i,t in enumerate(('colletto e scollo','manica e risvolto','lacci dei calzoni'))],[cella(foto('w3',i+3),640,640,t) for i,t in enumerate(('ginocchio','spalla da dietro','gomito a 130 gradi'))]],'Da vicino, in Godot','3-da-vicino.jpg')
N=['gomito a 130 gradi','gomito a 90','braccia aperte','braccia in alto','braccia alte piegate','braccio davanti al petto','braccia avanti','avambracci girati','accosciato','affondo','gamba alzata','ginocchio a 130'];D=[foto(f'd{1+i//4}',i%4) for i in range(12)]
tavola([[cella(D[r*4+k],560,560,N[r*4+k]) for k in range(4)] for r in range(3)],'Le 12 pose, in Godot','4-dodici-pose.jpg')
