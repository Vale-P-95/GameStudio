"""Tavole per il giudizio dalle foto di Godot: 05_tavole.py <cartella d'uscita>. Foto attese in /tmp, da foto.sh della cartella di prova: w1, w4, w5, dd; le stesse con p_ davanti per la versione di prima"""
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
# "prima" viene dalle stesse foto fatte col modello precedente, con il prefisso p_
def c(i,x0,x1,p=''):f=foto(p+'w1',i);return f.crop((int(x0*f.width),0,int(x1*f.width),f.height))
V3=((0,.2,560,'fronte'),(1,.3,330,'lato'),(2,.2,560,'retro'))
tavola([[cella(rit(a,q),w,1000,f'tavola approvata, {t}') for q,(_,_,w,t) in zip(tg,V3)]]+[[cella(c(i,x,1-x,p),w,1000,f'{n}, {t}') for i,x,w,t in V3] for p,n in(('p_','prima'),('','adesso'))],'Camicia e calzoni in piedi, Godot (giacca, farsetto, cintura e stivali dopo)','1-in-piedi.jpg')
tavola([[cella(rit(b,(.005,.02,.225,.37)),700,620,'tavola approvata, camicia')]+[cella(foto(p+'w5',0),700,620,n) for p,n in(('p_','prima'),('','adesso'))],[intera(rit(b,(.865,.015,.985,.455)),700,1000,'tavola approvata, calzoni')]+[cella(foto(p+'w4',0).crop((180,0,1220,1400)),700,1000,n) for p,n in(('p_','prima'),('','adesso'))]],'I due capi da soli, in Godot','2-capi.jpg')
N3=(('colletto e scollo','w5',1),('manica e risvolto','w5',2),('lacci dei calzoni','w4',1),('ginocchio','w5',3),('spalla da dietro','w5',4),('gomito a 130 gradi','w5',6))
for k,nome in((0,'3-da-vicino-alto.jpg'),(3,'3-da-vicino-basso.jpg')):
    tavola([[cella(foto(p+f,i),640,640,f'{n}: {t}') for t,f,i in N3[k:k+3]] for p,n in(('p_','prima'),('','adesso'))],'Da vicino, in Godot',nome)
N=['gomito a 130 gradi','gomito a 90','braccia aperte','braccia in alto','braccia alte piegate','braccio davanti al petto','braccia avanti','avambracci girati','accosciato','affondo','gamba alzata','ginocchio a 130']
tavola([[cella(foto(p+'dd',r*4+k),560,560,f'{n}: {N[r*4+k]}') for k in range(4)] for r in range(3) for p,n in(('p_','prima'),('','adesso'))],'Le 12 pose, in Godot: prima e adesso','4-dodici-pose.jpg')
v=Image.open(T+'2-volto.png').convert('RGB').crop((2000,40,2760,800))
tavola([[cella(v,640,640,'tavola approvata, profilo'),cella(foto('p_w5',5),640,640,'prima'),cella(foto('w5',5),640,640,'adesso')]],'Naso di profilo: stessa tinta, riflesso meno lucido','5-naso.jpg')
