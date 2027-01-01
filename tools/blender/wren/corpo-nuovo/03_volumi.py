"""Larghezze e profondita' delle viste approvate (serie A) riportate sulla maglia, sezione per sezione."""
import sys,numpy as np;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));from maglia import *
from PIL import Image,ImageDraw;from scipy import ndimage as nd;import mh
D='/mnt/project-files/wren/corpo-nuovo/';R=1000  # 1 px = 1 mm
def vista(f):
    I=np.asarray(Image.open(D+f).convert('RGB')).astype(float);b=np.median(np.r_[I[:40].reshape(-1,3),I[:,:40].reshape(-1,3)],0);s=I.max(2)-I.min(2)
    m=(s>28)|(I.mean(2)<95);m=nd.binary_opening(nd.binary_closing(m,iterations=3),iterations=3);l,_=nd.label(m);m=nd.binary_fill_holes(l==1+np.bincount(l.ravel())[1:].argmax())
    y=np.where(m.any(1))[0];k=1804/(y[-1]-y[0]);M=Image.fromarray((m*255).astype('u1')).resize((round(m.shape[1]*k),round(m.shape[0]*k)),Image.LANCZOS);a=np.asarray(M)>127;y=np.where(a.any(1))[0];a=a[y[0]:y[-1]+1];a=a[:1804] if len(a)>=1804 else np.pad(a,((0,1804-len(a)),(0,0)))
    h=a[1804-900:1804-500];x=np.where(h.any(0))[0];return a   # righe: z = 1804-r
def ombra(Y,F,asse,quali=None):
    W=1600;im=Image.new('1',(W,1804));d=ImageDraw.Draw(im);p=np.c_[Y[:,asse]*1000+W/2,1804-Y[:,2]*1000]
    for f in (F if quali is None else F[quali]):d.polygon([tuple(p[i]) for i in f],fill=1,outline=1)
    return np.asarray(im)
def tratti(r):
    x=np.flatnonzero(np.diff(np.r_[0,r.astype(int),0]));return [(a,b) for a,b in zip(x[::2],x[1::2]) if b-a>8]
z=np.load('avv1.npz');Y=z['v'];F=z['f'];p=np.load('posa.npz');N=mh.carica()['nomi'];H=p['H'];S,_=suddividi(p['f'],len(p['W']));W1=S@p['W']
g=lambda b:H[N.index(b+'.L')]
V={'f':vista('A-1-fronte.png'),'r':vista('A-3-retro.png'),'s':vista('A-2-sinistra.png')}
def centro(a):  # asse di simmetria dal tronco e dalle gambe
    c=[(t[0][0]+t[-1][1])/2 for q in range(200,700,10) for t in [tratti(a[1804-q])] if len(t)>=2];return np.median(c)
cx={k:centro(V[k]) for k in 'fr'};print('centri',cx)
def gambe(a,c,q,w=1):  # larghezza media delle due gambe
    t=[x for x in tratti(a[1804-q]) if x[1]-x[0]>40];
    if len(t)!=2:return np.nan
    return np.mean([x[1]-x[0] for x in t])
def busto(a,c,q):
    t=[x for x in tratti(a[1804-q]) if x[0]<c<x[1]];return t[0][1]-t[0][0] if t else np.nan
def fianco(a,q):
    t=tratti(a[1804-q]);return max(x[1]-x[0] for x in t) if t else np.nan
def braccio(a,c,A,B,s,lato):  # larghezza perpendicolare all'osso proiettato di fronte
    u=(B-A)[[0,2]];L=np.hypot(*u);u=u/L;nn=np.array([-u[1],u[0]]);o=A[[0,2]]*1000+u*s*L*1000;k=np.arange(-95,95,.5);x=(o[0]+nn[0]*k)*lato+c;y=1804-(o[1]+nn[1]*k);v=nd.map_coordinates(a.astype(float),[y,x],order=1)>.5
    l,_=nd.label(v);m=l[190-25:190+25];m=m[m>0]
    if not len(m):return np.nan
    i=np.where(l==np.bincount(m).argmax())[0];return (i[-1]-i[0])*.5 if i[0]>0 and i[-1]<len(k)-1 else np.nan
def misura(Y):
    o=ombra(Y,F,0);corpo=(W1[:,[i for i,b in enumerate(N) if b.startswith(('upperarm','lowerarm','wrist','finger','metac'))]].sum(1)[F].mean(1)<.5);os_=ombra(Y,F,1);ot=ombra(Y,F,1,corpo);M={}
    M['gamba']={q:(gambe(o,800,q),np.nanmean([gambe(V[k],cx[k],q) for k in'fr'])) for q in range(60,820,10)}
    M['busto']={q:(busto(o,800,q),np.nanmean([busto(V[k],cx[k],q) for k in'fr'])) for q in range(870,1330,10)}
    M['gambaP']={q:(fianco(os_,q),fianco(V['s'],q)) for q in range(130,760,10)}
    M['bustoP']={q:(fianco(ot if q<1290 else os_,q),fianco(V['s'],q)) for q in range(830,1440,10)}
    A,B,C=g('upperarm01'),g('lowerarm01'),g('wrist');
    for n,a,b in(('omero',A,B),('avambraccio',B,C)):
        M[n]={round(s,3):(np.nanmean([braccio(o,800,a,b,s,l) for l in(1,-1)]),np.nanmean([braccio(V[k],cx[k],a,b,s,l) for k in'fr' for l in(1,-1)])) for s in np.arange(.45 if n=='omero' else 0,1.001,.05)}
    return M
import warnings;warnings.filterwarnings('ignore')
def stampa(M):
    for k,d in M.items():
        q=list(d)[::max(1,len(d)//11)];print(k,' '.join(f'{x}:{d[x][0]:.0f}/{d[x][1]:.0f}' for x in q))
def rapporto(d):
    q=np.array(list(d));r=np.array([b/a for a,b in d.values()]);ok=np.isfinite(r);q,r=q[ok],r[ok];r=np.clip(nd.median_filter(r,5,mode='nearest'),.8,1.12);return q,nd.gaussian_filter1d(r,2,mode='nearest')
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
pr=lambda *s:W1[:,[i for i,b in enumerate(N) if b.startswith(s)]].sum(1)
for giro in range(3):
    M=misura(Y);print('giro',giro);stampa(M)
    if giro==2:break
    d=np.zeros_like(Y);x,y,h=Y[:,0],Y[:,1],Y[:,2]*1000;s=np.sign(x);s[s==0]=1
    wb=pr('upperarm','lowerarm','wrist','finger','metac');wb=ls(wb);wg=ls((880-h)/80)*(1-wb);wt=(1-wb)*(1-wg)*ls((1530-h)/60)
    # gambe: asse = centro della sezione; busto: asse = piano di mezzo e centro della profondita'
    zz=np.arange(0,1800,10);bl=np.clip((h/10).astype(int),0,179)
    def cen(v,w):
        a=np.bincount(bl,w,180);hi=np.array([v[(bl==i)&(w>.5)].max() if ((bl==i)&(w>.5)).any() else np.nan for i in range(180)]);lo=np.array([v[(bl==i)&(w>.5)].min() if ((bl==i)&(w>.5)).any() else np.nan for i in range(180)]);c=(hi+lo)/2;ok=np.isfinite(c);return np.interp(h,zz[ok]+5,nd.gaussian_filter1d(c[ok],3,mode='nearest'))
    gx,gy=cen(np.abs(x),wg),cen(y,wg);ty=cen(y,wt)
    R_={k:rapporto(M[k]) for k in M};r=lambda k,t:np.interp(t,*R_[k])
    fg=np.where(h<130,1,0)*0+ls((h-60)/60)   # il piede resta com'e'
    d[:,0]+=wg*fg*(r('gamba',h)-1)*(np.abs(x)-gx)*s;d[:,1]+=wg*fg*(r('gambaP',h)-1)*(y-gy)
    d[:,0]+=wt*(r('busto',h)-1)*x;d[:,1]+=wt*(r('bustoP',h)-1)*(y-ty)
    A,B,C=[np.array(q) for q in(g('upperarm01'),g('lowerarm01'),g('wrist'))];Q=Y*np.c_[s,np.ones_like(s),np.ones_like(s)]
    pa=lambda a,b:((Q-a)@(b-a))/((b-a)@(b-a))
    for n,a,b in(('omero',A,B),('avambraccio',B,C)):
        t=pa(a,b);o=Q-a-np.clip(t,-.3,1.2)[:,None]*(b-a);k=r(n,t)-1
        m=wb*((1-ls((pa(B,C)+.12)/.24)) if n=='omero' else ls((pa(B,C)+.12)/.24)*(1-ls((t-1.)/.25)));e=o*(m*k)[:,None];d+=e*np.c_[s,np.ones_like(s),np.ones_like(s)]
    Y=Y+d
# sistema le imperfezioni di passaggio tra le zone: lo spostamento si liscia, non la forma
np.savez('vol.npz',v=Y,f=F,W=W1,H=H,T=p['T']);S0=None
