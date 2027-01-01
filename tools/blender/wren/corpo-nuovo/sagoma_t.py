"""braccio a 90 gradi: alto e basso della sagoma, vista approvata T contro modello (mm rispetto alla spalla)"""
import sys,numpy as np;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from PIL import Image,ImageDraw;from scipy import ndimage as nd
D='/mnt/project-files/wren/corpo-nuovo/'
def vista(f):
    I=np.asarray(Image.open(D+f).convert('RGB')).astype(float);s=I.max(2)-I.min(2);m=(s>28)|(I.mean(2)<95);m=nd.binary_opening(nd.binary_closing(m,iterations=3),iterations=3);l,_=nd.label(m);m=nd.binary_fill_holes(l==1+np.bincount(l.ravel())[1:].argmax());y=np.where(m.any(1))[0];return m,1804/(y[-1]-y[0]),y[-1]
xs=np.arange(160,480,20)
def prof(m,k,suolo,cx):
    o=[]
    for x in xs:
        r=[]
        for s in(1,-1):
            c=m[:,int(round(cx+s*x/k))];l=np.flatnonzero(np.diff(np.r_[0,c.astype(int),0]));t=[(a,b) for a,b in zip(l[::2],l[1::2]) if b-a>12/k];a,b=min(t,key=lambda q:q[0]);r.append(((suolo-a)*k,(suolo-b)*k))
        o.append(np.mean(r,0))
    return np.array(o)
def viste():
    o=[]
    for f in('T-1-fronte.png','T-3-retro.png'):
        m,k,s=vista(f);q=m[int(s-700/k):int(s-200/k)];c=np.median([(a[0]+a[-1])/2 for a in(np.flatnonzero(r) for r in q) if len(a)]);o.append(prof(m,k,s,c))
    return np.mean(o,0)
def modello(Y,F):
    W=2400;im=Image.new('1',(W,2200));d=ImageDraw.Draw(im);p=np.c_[Y[:,0]*1000+W/2,2100-Y[:,2]*1000]
    for f in F:
        if Y[f[0],2]>.9:d.polygon([tuple(p[i]) for i in f],fill=1,outline=1)
    return prof(np.asarray(im),1.,2100,W/2)
if __name__=='__main__':
    import gioco;from ossa import *
    v=viste();z=np.load('vol.npz');V,F=z['v'],z['f'];q=np.load((sys.argv[1] if len(sys.argv)>1 else 'sim')+'/spalla_t.npz');Y=V[:, :].copy();p=spalla(SPALLE['t']);M=fk(p)['DEF-upper_arm.L'];k=(V[:,0]>.24)&(V[:,2]<1.5);k&=((V-G['gomito'])@A1)>-.05;Y[k]=V[k]@M[0].T+M[1];Y[q['vi']]=q['d'];Y=np.where((Y[:,:1]<0),Y,Y);Fl=F[(V[F][:,:,0]>-.001).all(1)];Y2=np.r_[Y,Y*[-1,1,1]];m=modello(Y2,np.r_[Fl,Fl+len(Y)])
    print('x    vista alto/basso/spess | modello');[print(x,a.round(0),round(a[0]-a[1]),'|',b.round(0),round(b[0]-b[1])) for x,a,b in zip(xs,v,m)]
