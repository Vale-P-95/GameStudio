"""vista approvata, modello Tripo e maglia nuova, stessa inquadratura"""
import sys,numpy as np;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));import importlib,vedi;t9=importlib.import_module('09_tavole');from PIL import Image,ImageDraw,ImageFont
D='/mnt/project-files/wren/corpo-nuovo/';quale=sys.argv[1];px=620;CAM=[(0,0,0,0,.9,1.35),(-270,0,0,0,.9,1.35),(180,0,0,0,.9,1.35)];T=[(0,0,0,0,1.25,2.0),(180,0,0,0,1.25,2.0)]
def foto(f,cx_m,cz,w,ar,out):  # taglia la vista alla stessa scala
    import sagoma_t as ST;m,k,s=ST.vista(f);I=Image.open(D+f).convert('RGB');q=m[int(s-700/k):int(s-200/k)];cx=np.median([(a[0]+a[-1])/2 for a in(np.flatnonzero(r) for r in q) if len(a)]) if 'inistra' not in f else np.flatnonzero(m.any(0))[[0,-1]].mean()
    W=w*1000/k;H=W*ar;y=s-cz*1000/k;c=Image.new('RGB',(int(W),int(H)),(150,150,152));c.paste(I,(int(W/2-cx),int(H/2-y)));c.resize((px,int(px*ar))).save(out)
if quale=='tripo':
    z=np.load('tr.npz');vedi.scena(z['v'],z['t']);vedi.scatta(CAM,'/tmp/c_tripo',px,int(px*1.45),16)
elif quale=='nuovo':
    t9.corpo(t9.P['riposo'],creta=True);vedi.scatta(CAM,'/tmp/c_nuovo',px,int(px*1.45),16)
elif quale=='t':
    t9.corpo(t9.P['t']);vedi.scatta(T,'/tmp/c_t',930,500,20)
else:
    for i,f in enumerate(('A-1-fronte.png','A-2-sinistra.png','A-3-retro.png')):foto(f,0,.9,1.35,1.45,f'/tmp/c_vista_{i}.png')
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26);h=int(px*1.45);t=Image.new('RGB',(px*3,h*3+70+560*2),(24,26,31));d=ImageDraw.Draw(t);d.text((20,20),f'Vista approvata, modello Tripo, maglia nuova   |   Blender 5.3.1, Cycles, {t.width} x {t.height} px',font=F,fill='white')
    for r,(n,e) in enumerate((('vista','vista approvata'),('tripo','Tripo (prima)'),('nuovo','maglia nuova (dopo)'))):
        for c,q in enumerate(('fronte','lato sinistro','retro')):t.paste(Image.open(f'/tmp/c_{n}_{c}.png').convert('RGB'),(c*px,70+r*h));d.text((c*px+10,78+r*h),f'{e}, {q}',font=F,fill='white',stroke_width=2,stroke_fill='black')
    px=930
    for c,f in enumerate(('T-1-fronte.png','T-3-retro.png')):
        foto(f,0,1.25,2.0,500/930,f'/tmp/c_vt_{c}.png');y=70+3*h
        for r,(p,e) in enumerate(((f'/tmp/c_vt_{c}.png','vista a braccia aperte'),(f'/tmp/c_t_{c}.png','maglia nuova piegata dalle ossa'))):t.paste(Image.open(p).convert('RGB'),(c*930,y+r*540));d.text((c*930+10,y+r*540+8),e,font=F,fill='white',stroke_width=2,stroke_fill='black')
    t.save('fuori/0-confronto.jpg',quality=90)
