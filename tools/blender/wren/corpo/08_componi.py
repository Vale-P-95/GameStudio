"""compone l'atlante: tavole proiettate dove si vedono, Tripo corretto altrove; dettaglio nelle normali"""
import sys;sys.path.insert(0,'/tmp/wren-corpo')
import numpy as np,cv2;from ras import ras;from scipy import ndimage as nd
R=4096;d=np.load('low.npz');v,f,u,p,n=d['v'].astype('f8'),d['f'],d['u'],d['p'],d['n'];nf=len(f)
uu=u.reshape(-1,2);vv=np.c_[uu[:,0],np.zeros(len(uu)),uu[:,1]];I,_=ras(vv,np.arange(nf*3).reshape(-1,3),0,.5,.5,1.,R,R)
yy,xx=np.where(I>=0);t=I[yy,xx];q=u[t]*R;q[...,1]=R-q[...,1];A,B,C=q[:,0],q[:,1],q[:,2];px,py=xx+.5,yy+.5;ar=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(B[:,1]-A[:,1])*(C[:,0]-A[:,0]);l1=((px-A[:,0])*(C[:,1]-A[:,1])-(py-A[:,1])*(C[:,0]-A[:,0]))/ar;l2=((B[:,0]-A[:,0])*(py-A[:,1])-(B[:,1]-A[:,1])*(px-A[:,0]))/ar;l=np.stack([1-l1-l2,l1,l2],1).clip(0,1).astype('f4');l/=l.sum(1)[:,None]
pos=np.einsum('ij,ijk->ik',l,v[f][t].astype('f4'))/1.7;nor=np.einsum('ij,ijk->ik',l,n[t]);nor/=np.linalg.norm(nor,axis=1)[:,None]+1e-9;pz=p[t];del l,q,l1,l2
bc=np.load('b_colore.npy')[...,:3];tri=bc[yy,xx].astype('f4');ok=np.load('b_colore.npy',mmap_mode='r')[yy,xx,3]>128
col=np.zeros_like(tri);W=np.zeros(len(t),'f4');wm=np.zeros(len(t),'f4')
for k in range(4):
    D=np.load(f'V{k}.npz');ang,cx,cz,la=D['par'];Z,II=D['Z'],D['I'];H_,W_=Z.shape;T=cv2.imread(f'T{k}.png')[...,::-1];a=np.radians(ang);r=np.array([np.cos(a),np.sin(a),0]);di=np.array([np.sin(a),-np.cos(a),0])
    X=(pos@r-cx)/la*W_+W_/2-.5;Y=H_/2-(pos[:,2]-cz)/la*W_-.5;ze=pos@di;zz=cv2.remap(Z,X[None].astype('f4').reshape(-1,1),Y.astype('f4').reshape(-1,1),0).ravel() if len(X)<32000 else np.concatenate([Z[np.clip(np.round(Y[i:i+4000000]).astype(int),0,H_-1),np.clip(np.round(X[i:i+4000000]).astype(int),0,W_-1)] for i in range(0,len(X),4000000)])
    fo=nd.distance_transform_edt(II>=0).astype('f4');fz=fo[np.clip(Y.astype(int),0,H_-1),np.clip(X.astype(int),0,W_-1)]
    # lontano dai salti di profondita'
    g=cv2.morphologyEx(np.where(II>=0,Z,-.2).astype('f4'),cv2.MORPH_GRADIENT,np.ones((7,7)));salto=cv2.GaussianBlur((g>.012).astype('f4'),(0,0),2)[np.clip(Y.astype(int),0,H_-1),np.clip(X.astype(int),0,W_-1)]
    if k>1:  # nei fianchi la mano copre il vestito: margine largo attorno ai salti grandi
        gg=cv2.dilate((cv2.morphologyEx(np.where(II>=0,Z,Z[II>=0].min()).astype('f4'),cv2.MORPH_GRADIENT,np.ones((5,5)))>.035).astype('u1'),cv2.getStructuringElement(2,(61,61)));salto=np.maximum(salto,(pz<4)*cv2.GaussianBlur(gg.astype('f4'),(0,0),6)[np.clip(Y.astype(int),0,H_-1),np.clip(X.astype(int),0,W_-1)])
    w=np.clip((nor@di.astype('f4')-.30)/.55,0,1)**2*(np.abs(zz-ze)<.0045)*np.clip((fz-3)/6,0,1)*np.clip(1-salto*1.2,0,1)
    pass
    m=w>0;c=np.zeros_like(tri);i=np.where(m)[0]
    for j in np.array_split(i,max(1,len(i)//30000)):c[j]=cv2.remap(T,X[j].astype('f4').reshape(-1,1),Y[j].astype('f4').reshape(-1,1),3).reshape(-1,3)
    w3=(w**2).astype('f4');col+=c*w3[:,None];W+=w3;wm=np.maximum(wm,w);print('vista',k,'texel',m.sum())
col/=np.maximum(W,1e-6)[:,None];cop=np.clip(wm/.12,0,1);print('coperti',(cop>.9)[pz<6].mean())
# mappa di copertura ammorbidita nello spazio della texture
M=np.zeros((R,R),'f4');M[yy,xx]=cop;Mb=np.minimum(cv2.GaussianBlur(M,(0,0),3)/np.maximum(cv2.GaussianBlur((I>=0).astype('f4'),(0,0),3),1e-3),M)[yy,xx]
out=tri.copy()
for k in range(6):
    s=pz==k;b=s&(cop>.95)&ok;g=(np.median(col[b],0)+1)/(np.median(tri[b],0)+1);print('pezzo',k,'correzione',g.round(2));out[s]=tri[s]*g
out=out*(1-Mb[:,None])+col*Mb[:,None]
# bracciale: il pezzo aperto della tavola 7, steso attorno all'avambraccio
P7=cv2.imread('/mnt/project-files/wren/tavole-definitive/7-vestito-smontato.png')[...,::-1];E=np.load('bracciale.npz');s=np.where(pz==4)[0];q=pos[s]*1.7-E['c0'];a=q@E['u0'];ss=E['ss'];k=np.clip((a-ss[0])/(ss[-1]-ss[0]),0,1);k_=k*(len(ss)-1);g_=np.arange(len(ss));x1=(q@E['e1']-np.interp(k_,g_,E['C'][:,0]))/np.interp(k_,g_,E['Ra'][:,0]);x2=(q@E['e2']-np.interp(k_,g_,E['C'][:,1]))/np.interp(k_,g_,E['Ra'][:,1]);th=np.arctan2(x2,x1)/(2*np.pi)%1;S7=2688/1600
bez=lambda A,B,C,t:((1-t)**2)[:,None]*A+(2*t*(1-t))[:,None]*B+(t**2)[:,None]*C
su=bez(np.array([497,452.]),np.array([640,397.]),np.array([784,452.]),th);giu=bez(np.array([528,616.]),np.array([640,598.]),np.array([754,616.]),th);xy=(su+(giu-su)*np.clip(k,.012,.985)[:,None])*S7
out[s]=np.concatenate([cv2.remap(P7,xy[i:i+30000,0].astype('f4').reshape(-1,1),xy[i:i+30000,1].astype('f4').reshape(-1,1),3).reshape(-1,3) for i in range(0,len(xy),30000)]);liscio_=np.zeros((R,R),'f4');liscio_[yy[s],xx[s]]=1
s=(pz==8)|(pz>=12);out[s]=np.array([168,124,82],'f4')*(1+.10*np.random.default_rng(2).normal(0,1,s.sum())[:,None]*.6)
# farsetto nascosto: trama delle coste presa dalla tavola di fronte
T=cv2.imread('T0.png')[...,::-1];par=np.load('V0.npz')['par'];H_,W_=T.shape[:2];toppa=T[1300:1560,868:1068].astype('f4');toppa=toppa-cv2.GaussianBlur(toppa,(0,0),60)+toppa.mean((0,1));toppa=np.concatenate([toppa,toppa[::-1]],0)
s=pz==6;ang=np.arctan2(pos[s,0],-(pos[s,1]-.012));gx=(ang/(2*np.pi)*3000).astype(int)%toppa.shape[1];gy=((1-pos[s,2])*3604).astype(int)%toppa.shape[0];out[s]=toppa[gy,gx]
# colletto: panno del farsetto; fianco dei lacci: panno pulito al posto del disegno strisciato, con la fessura
s=(pz==9)|(pz==10);ang=np.degrees(np.arctan2(pos[s,0],-(pos[s,1]*1.7-.005)/1.7));gx=(ang*6.2).astype(int)%toppa.shape[1];gy=((1-pos[s,2])*3604).astype(int)%toppa.shape[0];out[s]=toppa[gy,gx]*np.where(pz[s]==10,.80,1.02)[:,None]
s=np.where((pz==1)&(pos[:,0]>.022)&(pos[:,2]*1.7>1.03)&(pos[:,2]*1.7<1.41)&(nor[:,1]<.35))[0];x,z=pos[s,0]*1.7,pos[s,2]*1.7;xl=.0795+(1.315-z)/.23*.0135;w=np.clip((x-(xl-.031))/.005,0,1)*np.clip((z-1.032)/.008,0,1);w=np.where(z>1.335,np.clip((x-(xl-.031+np.clip((z-1.335)*.35,0,.02)))/.006,0,1),w);gx=(x/1.7*3604).astype(int)%toppa.shape[1];gy=((1-pos[s,2])*3604).astype(int)%toppa.shape[0];t_=toppa[gy,gx]
fe=np.exp(-((x-xl)/.0011)**2)*(z<1.325)*(z>1.07);co_=np.exp(-((np.abs(x-xl)-.0045)/.0008)**2)*.25*(z<1.33);t_=t_*(1-.72*fe-co_)[:,None];out[s]=out[s]*(1-w[:,None])+t_*w[:,None];liscio_[yy[s],xx[s]]=np.maximum(liscio_[yy[s],xx[s]],w*.85)
# sotto i lembi della giacca le tavole non vedono: panno pulito, non il residuo nero del modello generato
s=np.where((pz==1)&(pos[:,2]*1.7>1.032))[0];an=np.arctan2(pos[s,0],-(pos[s,1]-.012));gx=(an/(2*np.pi)*3000).astype(int)%toppa.shape[1];gy=((1-pos[s,2])*3604).astype(int)%toppa.shape[0];w=1-np.clip((Mb[s]-.45)/.4,0,1);w=np.maximum(w,(out[s].sum(1)<95)*1.)[:,None]*np.clip((pos[s,2]*1.7-1.032)/.006,0,1)[:,None];out[s]=out[s]*(1-w)+toppa[gy,gx]*w;liscio_[yy[s],xx[s]]=np.maximum(liscio_[yy[s],xx[s]],w[:,0])
rg=np.random.default_rng(1);nz=cv2.GaussianBlur(rg.normal(0,1,(R,R)).astype('f4'),(0,0),1.6);nz/=nz.std();n2=cv2.GaussianBlur(rg.normal(0,1,(R//8,R//8)).astype('f4'),(0,0),3);n2=cv2.resize(n2/n2.std(),(R,R),interpolation=3);s=(pz==7)|(pz==11);li=P7[int(668*S7):int(884*S7),int(1240*S7):int(1300*S7)].astype('f4');li=li-cv2.GaussianBlur(li,(0,0),30)+li.mean((0,1));li=np.concatenate([li,li[::-1]],0);li=np.concatenate([li,li[:,::-1]],1);gx=(np.arctan2(pos[s,0],-pos[s,1])*1100).astype(int)%li.shape[1];gy=(pos[s,2]*3604).astype(int)%li.shape[0];out[s]=li[gy,gx]*(np.where(pz[s]==11,1.06,.86)+.05*n2[yy,xx][s])[:,None]
# pelle della mano rimasta sulla stoffa: colore preso dal lato opposto del corpo
from scipy.spatial import cKDTree
for k in(1,2):
    s=np.where(pz==k)[0];c_=out[s];md=np.median(c_,0);male=(c_[:,0]-c_[:,2]>(md[0]-md[2])+32)&(c_[:,0]>md[0]+28)&(np.abs(pos[s,0])*1.7>.10)&(pos[s,2]*1.7<1.0)&(pos[s,2]*1.7>.62)
    mk=np.zeros((R,R),'u1');mk[yy[s[male]],xx[s[male]]]=1;mk=cv2.dilate(mk,np.ones((15,15)));b_=mk[yy[s],xx[s]]>0;buoni=s[~b_][::4];q=pos[s[b_]].copy();q[:,0]*=-1
    if len(q):out[s[b_]]=out[buoni[cKDTree(pos[buoni]).query(q,workers=4)[1]]]
    print('stoffa ripulita',k,b_.sum())
# ascella e interno manica: residuo nero -> cuoio in ombra
s=np.where((pz==0)&(Mb<.5))[0];w=np.clip((88-out[s].sum(1)/3*2.2)/30,0,1)[:,None];out[s]=out[s]*(1-w)+np.array([92,63,41],'f4')*(1+.05*n2[yy,xx][s])[:,None]*w
O=np.zeros((R,R,3),'f4');O[yy,xx]=out
vuoto=I<0;ii=nd.distance_transform_edt(vuoto,return_distances=False,return_indices=True);O=O[ii[0],ii[1]];pzm=np.zeros((R,R),'u1');pzm[yy,xx]=pz;pzm=pzm[ii[0],ii[1]]
cv2.imwrite('W_colore.png',O.clip(0,255).astype('u1')[...,::-1],[16,1])
# normali: Tripo + rilievo fine dalla tavola
N=np.load('b_normale.npy')[...,:3].astype('f4')/65535*2-1;al=np.load('b_normale.npy',mmap_mode='r')[...,3]<30000;N[al|(np.abs(N).sum(2)<.1)]=(0,0,1);s=(pzm>=6)|(pzm==4);N[s]=(0,0,1)
N=N*(1-liscio_[...,None])+np.array([0,0,1.],'f4')*liscio_[...,None]
g=O.mean(2);h=cv2.GaussianBlur(g,(0,0),.8)-cv2.GaussianBlur(g,(0,0),5);h=np.clip(h,-14,14);dx=cv2.Sobel(h,5,1,0,ksize=3)/8;dy=cv2.Sobel(h,5,0,1,ksize=3)/8;fz=.045;N[...,0]-=dx*fz;N[...,1]+=dy*fz;N/=np.linalg.norm(N,axis=2)[...,None];N=N[ii[0],ii[1]]
cv2.imwrite('W_normale.png',((N*.5+.5)*255).clip(0,255).astype('u1')[...,::-1],[16,1])
ru=np.load('b_rug.npy')[...,1].astype('f4');me=np.load('b_rug.npy')[...,2].astype('f4');base=np.array([.60,.88,.90,.56,.54,.52,.88,.92,.7,.9,.88,.92,.7,.55])[pzm]*255
r=base+np.clip(ru-128,-60,60)*.18-np.clip(h,-10,10)*1.6
cint=(pzm==1)&False;metal=(me>140)&(pzm==1);r[metal]=95;r=r[ii[0],ii[1]];m=(metal*255).astype('u1')[ii[0],ii[1]]
cv2.imwrite('W_orm.png',np.dstack([m,r.clip(30,250).astype('u1'),np.full((R,R),255,'u1')]),[16,1]);print('metallo',metal.mean())
