"""Tavole per il giudizio dalle foto di Godot: 05_tavole.py <cartella d'uscita>. Foto attese in /tmp, da foto.sh della cartella di prova: w1, w6 e dd vestito intero, v1 e w5 senza farsetto, w4 soli calzoni, m1 e m2 braccia aperte e alte, prec_* e pre2_* le versioni subito prima; p_w1, p_w4, p_w5, p_dd per la versione di prima"""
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
def c(n,i,x0,x1):f=foto(n,i);return f.crop((int(x0*f.width),0,int(x1*f.width),f.height))
V3=((0,.2,560,'fronte'),(1,.3,330,'lato'),(2,.2,560,'retro'))
tavola([[cella(rit(a,q),w,1000,f'tavola approvata, {s}') for q,(_,_,w,s) in zip(tg,V3)]]+[[cella(c(n,i,x,1-x),w,1000,f'{e}, {s}') for i,x,w,s in V3] for n,e in(('v1','adesso, senza farsetto'),('w1','adesso, con farsetto'))],'In piedi, in Godot (giacca, cintura e stivali dopo)','1-in-piedi.jpg')
tavola([[cella(c(n,i,x,1-x),w,1000,f'{e}, {s}') for n,e in(('p_w1','prima'),('v1','adesso')) for i,x,w,s in V3]],'Camicia e calzoni: prima e adesso','2-camicia-e-calzoni-prima-e-adesso.jpg')
tavola([[intera(rit(b,(.235,.02,.335,.37)),560,720,'tavola approvata, fronte'),cella(foto('w6',0).crop((110,0,890,1000)),560,720,'adesso, fronte'),intera(rit(b,(.355,.02,.455,.37)),560,720,'tavola approvata, retro'),cella(foto('w6',1).crop((110,0,890,1000)),560,720,'adesso, retro')],
    [cella(rit(b,(.327,.73,.49,.985)),563,720,'tavola approvata, trapunta e laccio'),cella(foto('w6',3),563,720,'adesso, laccio'),cella(foto('w6',2),563,720,'adesso, collo'),cella(foto('w6',5),563,720,'adesso, orlo')]],'Farsetto, in Godot','3-farsetto.jpg')
N3=(('scollo','w5',1),('manica e risvolto','w5',2),('spalla da dietro','w5',4),('gomito a 130 gradi','w5',5),('lacci dei calzoni','w4',1),('ginocchio','w5',3))
for k,nome in((0,'4-da-vicino-sopra.jpg'),(3,'4-da-vicino-sotto.jpg')):
    tavola([[cella(foto(p+f,i),640,640,f'{n}: {s}') for s,f,i in N3[k:k+3]] for p,n in(('p_','prima'),('','adesso'))],'Camicia e calzoni da vicino, in Godot',nome)
N=['gomito a 130 gradi','gomito a 90','braccia aperte','braccia in alto','braccia alte piegate','braccio davanti al petto','braccia avanti','avambracci girati','accosciato','affondo','gamba alzata','ginocchio a 130']
tavola([[cella(foto('dd',r*4+k),640,640,N[r*4+k]) for k in range(4)] for r in range(3)],'Le 12 pose con il farsetto, in Godot','5-dodici-pose.jpg')
Q=lambda n,i:foto(n,i).crop((150,110,650,610))   # dalle 12 pose, la posa a braccia aperte o alte da vicino; prec_ = le stesse foto della versione di prima
tavola([[cella(Q('prec_n_dd',2),640,640,'prima: camicia'),cella(Q('n_dd',2),640,640,'adesso: camicia'),cella(Q('prec_dd',2),640,640,'prima: con farsetto'),cella(Q('dd',2),640,640,'adesso: con farsetto')],
    [cella(foto('m1',i),640,640,'adesso: '+s) for i,s in((1,'sotto il braccio'),(2,'dorsali'),(3,'di tre quarti dietro'),(5,'braccia in alto'))],
    [cella(foto('m2',i),640,640,'adesso: '+s) for i,s in((1,'sotto il braccio'),(2,'dorsali'),(3,'di tre quarti dietro'),(5,'braccia in alto'))]],'Braccia aperte, in Godot: la camicia segue fianco e dorsali','6-braccia-aperte.jpg')
R=lambda n,i,q:rit(foto(n,i),q)   # pre2_ = le stesse foto della versione approvata, prima delle tre correzioni
tavola([[intera(rit(b,(.235,.02,.335,.37)),560,720,'tavola approvata'),cella(R('pre2_w6',0,(.11,0,.89,1)),560,720,'prima'),cella(R('w6',0,(.11,0,.89,1)),560,720,'adesso')],
    [cella(R(p+'w6',i,(0,0,1,1)),560,560,e+', '+s) for p,e in(('pre2_','prima'),('','adesso')) for i,s in((2,'collo'),)]+[cella(R('w6',1,(.2,0,.8,.6)),560,560,'adesso, collo dietro')]],'Farsetto: colletto diritto e cucitura in mezzo, in Godot','7-correzioni-farsetto.jpg')
tavola([[cella(R(p+f,i,q),640,640,f'{e}: {s}') for p,e in(('pre2_','prima'),('','adesso')) for f,i,q,s in C8] for C8 in((('m2',0,(.55,.1,.95,.5),'bordo sulla spalla'),('dd',10,(.3,0,.9,.6),'a gamba alzata')),(('n_dd',8,(.35,.05,.75,.45),'camicia, accosciato'),('n_dd',10,(.35,.1,.75,.5),'camicia, gamba alzata')))],'Le correzioni nelle pose, in Godot','8-correzioni-pose.jpg')
