import numpy as np,re
from PIL import Image
from scipy.ndimage import distance_transform_edt,gaussian_filter
src=open('stoffe.py').read(); exec(src[:src.index("\nfor k in (0,1):\n    z=")])
def scrivi(nome,C,h,ro,me,ao,ok,sx,sy):
    """sx,sy: pixel per metro lungo u e v"""
    lib=distance_transform_edt(ok)>1.6; gx=np.zeros_like(h);gy=np.zeros_like(h); gx[:,1:-1]=(h[:,2:]-h[:,:-2])/2; gy[1:-1]=(h[2:]-h[:-2])/2; gx=np.where(lib,gx*sx,0);gy=np.where(lib,gy*sy,0); q=np.hypot(gx,gy); l=np.minimum(1,.8/np.maximum(q,1e-6)); n=np.stack([-gx*l,-gy*l,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    i=distance_transform_edt(~ok,return_distances=False,return_indices=True)
    for A,t in ((C,'BC'),(n*127.5+127.5,'N'),(np.stack([ao,np.clip(ro,.2,1),me],-1)*255,'ORM')): Image.fromarray(np.clip(A[i[0],i[1]],0,255).astype('u1')[::-1]).save(f'tex/T_Wren_{nome}_{t}.png',compress_level=4)
# fazzoletto: lana sottile color ruggine
z=np.load('tex/Fazzoletto_texel.npz'); P,I=z['P'],z['I']; ok=I>=0; n=I.shape[0]; vv,uu=np.mgrid[0:n,0:n]/n
ring=vv>.545; nodo=~ring&(uu<.25); Lu=np.where(ring,.42,np.where(nodo,.05/.24,.060/.23)); Lv=np.where(ring,.11/.45,np.where(nodo,.10/.26,.045/.52))
pt=.0013; f1,f2,f3=rumore(P,I,40.,11),rumore(P,I,130.,12),rumore(P,I,500.,13); a,b=uu*Lu/pt+.1*f2,vv*Lv/pt+.1*f3; ia,ib=np.floor(a),np.floor(b); w=np.maximum(np.sin(np.pi*(a-ia))*(((ia+ib)%2)>0),np.sin(np.pi*(b-ib))*(((ia+ib)%2)<1)); tin=(hsh(ia,2)+hsh(ib,3)-1)
# profondita' delle pieghe: raggio rispetto alla media locale
ao=np.asarray(Image.open('tex/ao_faz.png').convert('L').resize((n,n),Image.BICUBIC))[::-1]/255. if __import__('os').path.exists('tex/ao_faz.png') else np.ones((n,n))
C=np.array([170,74,36],'f4')*(1+.11*f1+.06*f2+.07*tin)[...,None]*(.86+.18*w)[...,None]; C=C*(1-(1-ao)[...,None]*np.array([.55,.62,.62])); C*=(1+.10*np.clip(ao-.8,0,.2)*5*np.maximum(0,f2))[...,None]
scrivi('Fazzoletto',C,(.00009*w+.00004*f3).astype('f4'),.9-.05*w,np.zeros((n,n)),ao,ok,2048/.42,2048/.24)
# cinture e fibbia
z=np.load('tex/cuoio_texel.npz'); P,I=z['P'],z['I']; ok=I>=0; n=I.shape[0]; vv,uu=np.mgrid[0:n,0:n]/n; f1,f2,f3,f4=[rumore(P,I,q,20+i) for i,q in enumerate((30.,110.,420.,1100.))]; cr=(1-abs(rumore(P,I,300.,27)))**6
ott=vv<.575; base=np.where(((vv>.81)[...,None]),np.array([112,58,36],'f4'),np.array([92,56,40],'f4')); C=base*(1+.16*f1+.10*f2+.09*f3+.05*f4-.14*cr)[...,None]; h=-.00010*cr+.00004*f4+.00004*f3; ro=.60+.10*f2; me=np.zeros((n,n))
for v0,v1,lun,lar in ((.70,.80,1.02,.030),(.82,.92,1.45,.024)):
    m=(vv>=v0-.004)&(vv<=v1+.004); y=(vv-v0)/(v1-v0); T=1/11.; 
    # il nastro ha 11 punti di sezione: le file piatte vanno da .27 a .64
    e=np.minimum(abs(y-.40),abs(y-.50)); s=uu*lun; 
    for yc in (.385,.615):
        d=abs(y-yc)*lar*1.6; da=ss(np.sin(s*2*np.pi/.0072),-.3,.1); g=np.exp(-(d/.0009)**2)*m; p=np.exp(-(d/.0006)**4)*da*m; C=C*(1-.35*g[...,None]); C=C*(1-p[...,None])+np.array([205,166,112],'f4')*p[...,None]; h=h-.00020*g+.00035*p
    bo=m*np.maximum(ss(abs(y-.5),.24,.36),0); C=C*(1-.28*bo[...,None]*ss(abs(y-.5),.30,.40)[...,None]); C=C*(1+.18*(bo*np.clip(f3,0,1))[...,None])
O=np.array([196,146,74],'f4')*(1+.12*f1+.10*f3-.35*np.clip(-f2,0,1))[...,None]; C=np.where(ott[...,None],O,C); ro=np.where(ott,.40+.14*f2,ro); me=np.where(ott,.9,0); h=np.where(ott,.00003*f3,h)
scrivi('Cinture',C,h.astype('f4'),ro,me,np.ones((n,n)),ok,4096/1.2,4096/.4)
# borsa e boccette: mappe gia' cotte, si uniscono nel formato del gioco
for a,b in (('borsa','Borsa'),('inchiostro','Boccette')):
    g=lambda t:Image.open(f'acc/T_Wren_{a}_{t}.png'); bc=g('BC').convert('RGB'); A=np.asarray(bc).astype('f4'); R,Rr=np.asarray(g('AO').convert('L')),np.asarray(g('R').convert('L')); ott=(A[...,0]>150)&(A[...,0]-A[...,2]>85)&(A[...,1]>95)&(A[...,1]<175); ott=gaussian_filter(ott.astype('f4'),1.5) if a=='borsa' else ott*0.
    print(b,'ottone',ott.mean()); bc.save(f'tex/T_Wren_{b}_BC.png'); g('N').convert('RGB').save(f'tex/T_Wren_{b}_N.png'); Image.fromarray(np.dstack([R,Rr,(ott*230).astype('u1')])).save(f'tex/T_Wren_{b}_ORM.png')
