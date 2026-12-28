"""Capelli di Wren a strisce: ciocche guida dalla rosa sulla nuca, poi strisce che le seguono. Scrive capelli.blend."""
import bpy,numpy as np,math,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SEME=int(sys.argv[1]) if len(sys.argv)>1 else 5;rng=np.random.default_rng(SEME);U=359.
bpy.ops.wm.open_mainfile(filepath='/tmp/wren-testa/testa3.blend');o=bpy.data.objects['wren_testa'];me=o.data;n=len(me.vertices)
V=np.empty(n*3,'f');me.vertices.foreach_get('co',V);V=V.reshape(-1,3).astype(float);F=[tuple(p.vertices) for p in me.polygons];T=BVHTree.FromPolygons(V.tolist(),F)
# cuoio capelluto: dove la pelle dipinta ha i capelli rasati (rugosita' alta), senza sopracciglia
im=bpy.data.images.load('/tmp/wren-testa/f_orm.png');im.colorspace_settings.name='Non-Color';w,h=im.size;px=np.empty(w*h*4,'f');im.pixels.foreach_get(px);px=px.reshape(h,w,4)[...,1]
uv=np.empty(len(me.loops)*2,'f');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);lv=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',lv);R=np.zeros(n);R[lv]=px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)]
az=np.abs(np.arctan2(V[:,0],-V[:,1]));sopr=(az<1.05)&(V[:,2]<.80);cap=(R>.70)&~sopr&(V[:,2]>.42)&~((np.abs(V[:,0])>.205)&(V[:,2]<.74)&(V[:,1]<.1))
fa=np.array(F);cf=cap[fa].all(1);fi=np.where(cf)[0];q=V[fa[fi]];A=.5*np.linalg.norm(np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]),axis=1);print('cuoio cm2',round(A.sum()*U*U/100),'facce',len(fi),'quota min',V[cap][:,2].min().round(2))
def radici(k,peso=None):
    p=A/A.sum() if peso is None else A*peso/(A*peso).sum();i=rng.choice(len(fi),k,p=p);a,b=rng.random((2,k,1));z=q[i];return z[:,0]*(1-a)*(1-b)+z[:,1]*a*(1-b)+z[:,2]*a*b+z[:,3]*(1-a)*b
def poisson(k,**kw):   # radici ben distribuite: si tengono le piu' lontane
    c=radici(k*8,**kw);s=[0];d=np.linalg.norm(c-c[0],axis=1)
    for _ in range(k-1):j=int(d.argmax());s.append(j);d=np.minimum(d,np.linalg.norm(c-c[j],axis=1))
    return c[s]
ONDA=54.   # passo dell'onda, mm
ROSA=66.   # quanto la rosa va verso la nuca, mm
ONDE_=dict(passo=(46,66),amp=(3.2,7.4),incrocio=.21,stretta=.66)
# cuoio scuro sotto i capelli, nella texture: cosi' la riga non sembra calva
from PIL import Image,ImageDraw,ImageFilter
Q=1024;mk=Image.new('L',(Q,Q));dr=ImageDraw.Draw(mk)
for i in fi:
    pg_=me.polygons[i];dr.polygon([(uv[l][0]*Q,(1-uv[l][1])*Q) for l in pg_.loop_indices],fill=255)
mk=mk.filter(ImageFilter.GaussianBlur(5)).resize((4096,4096),Image.BILINEAR);ct=Image.open('/tmp/wren-testa/T_colore_p.png').convert('RGB');sc=Image.fromarray((np.asarray(ct)*np.array([.42,.38,.36])).astype('uint8'));Image.composite(sc,ct,mk).save('/tmp/wren-testa/T_colore_cuoio.png',compress_level=1)
for i in bpy.data.images:
    if i.filepath.endswith('T_colore_p.png'):i.filepath='/tmp/wren-testa/T_colore_cuoio.png';i.reload();print('cuoio ok')
COL={'sotto_larga':(0,.1875),'sotto_mossa':(.1875,.375),'media_s':(.375,.5),'media_z':(.5,.625),'lunga_punte':(.625,.75),'fine':(.75,.8125),'rada':(.8125,.9375),'fili_sciolti':(.9375,1)}
vs,fs,uvs,nor,tin=[],[],[],[],[]
TB=np.array([1.,1.,1.])
def striscia(P,larg,tipo,giro,punta=.55,luce=1.):
    piatta=larg<9;rb=.45+.40*math.exp(-(np.linalg.norm(P[0]-RZ2)*U/40)**2)
    ca=luce*min(1.45,rng.lognormal(-.04,.34))*np.array([1+rng.normal(.01,.05),1.,1+rng.normal(.02,.05)])
    u0,u1=COL[tipo];b=len(vs);m=len(P);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];sp=rng.random()<.5
    if sp:u0,u1=u1,u0
    for i in range(m):
        c,N,_,_=T.find_nearest(Vector(P[i]));fu=unit(P[i]-CEN)*.4+np.array(N)*.6;lat=unit(np.cross(t[i],fu));no=unit(np.cross(lat,t[i]));a=giro*(.4+.6*i/m);la=lat*math.cos(a)+no*math.sin(a);nn=unit(np.cross(la,t[i]));k=i/(m-1);wd=larg/U/2*(1-(1-punta)*k**2)*(.75+.25*min(k*6,1))
        nn=nn if nn@no>0 else -nn
        # tre vertici: la striscia e' leggermente bombata
        for e,uu in(((-1,u0),(1,u1)) if piatta else ((-1,u0),(0,(u0+u1)/2),(1,u1))):vs.append(P[i]+la*wd*e+nn*(1-abs(e))*wd*.28);uvs.append((uu,1-.005-k*.95));nor.append(unit(nn*.45+la*e*.30+fu*.7));tin.append(ca*(rb+(1-rb)*min(k*1.8,1))*(1+k**2*np.array([.30,.23,.17])))
    for i in range(m-1):
        if piatta:a=b+i*2;fs.append((a,a+1,a+3,a+2))
        else:
            for e in(0,1):a=b+i*3+e;fs.append((a,a+1,a+4,a+3))

import pickle
from scipy.spatial import cKDTree
unit=lambda v:v/max(np.linalg.norm(v),1e-9)
G=pickle.load(open('/tmp/wren-testa/guscio.pkl','rb'));CEN=G['CEN'];KD=cKDTree(G['D']);vuoto=np.clip(G['neg']-G['pres'],0,1);CM=G['col'][G['cop']].mean(0);RZ=np.asarray(G['rosa'],float);RZ2=np.array(T.find_nearest(Vector(RZ+np.array([-.02,ROSA/U,-.01])))[0])
def leggi(d):
    q,j=KD.query(d,k=6);w=1/(q+2e-3)**2;w/=w.sum();return (G['f'][j]*w[:,None]).sum(0),unit((G['N'][j]*w[:,None]).sum(0)),w@G['rs'][j],w@G['rh'][j],w@vuoto[j],w@G['col'][j]
def riga(x):
    """riga morbida sopra la fronte, alla sua sinistra: davanti alla rosa le ciocche si aprono verso i due lati invece di partire a raggiera"""
    xr=.085+.05*max(0,min(1,(x[1]+.12)/.25));s=math.tanh((x[0]-xr)/.022);q=min(1,max(0,(x[2]-.82)/.10))*min(1,max(0,(RZ2[1]-.05-x[1])/.09))
    return np.array([.80*s,-.60,0.]),.72*q
def ciocca(p,L,strato,fase,riccio,passo=4.,extra=9.,dev=0.,fuori=0.):
    """segue il verso letto dalla tavola a una quota `strato` (0 pelle, 1 profilo); si ferma dove nella tavola i capelli finiscono"""
    dr_=np.linalg.norm(p-RZ2)*U;vo=1.05*math.exp(-(dr_/34)**2)   # attorno alla rosa i capelli girano, non partono a stella
    x=p.copy();P=[x.copy()];n=int(L/passo);h=passo/U;res=extra;D=None;col=[]
    for i in range(n):
        t=(i+1)/n;d=x-CEN;r=np.linalg.norm(d);d/=r;f,N,rs,rh,vu,c=leggi(d);col.append(c)
        aw=x-RZ2;aw=unit(aw-(aw@N)*N);qa=math.exp(-(np.linalg.norm(x-RZ)*U/92)**2)*.8;f=unit(f*(1-qa)+aw*qa);rg_=riga(x);f=unit(f*(1-rg_[1])+rg_[0]*rg_[1]);f=unit(f-(f@N)*N);lat=np.cross(N,f);f=unit(f+lat*(dev+vo*(1-.55*t)))
        D=f if D is None else unit(D*.45+f*.55 if f@D>0 else D)
        qv=min((i+1)*passo/22.,1.);quota=strato*(1-(1-qv)**2)*(1+.12*fuori*t)
        x=x+D*h;d=x-CEN;d/=np.linalg.norm(d);_,N,rs,rh,vu,_=leggi(d);R=rs+(rh-rs)*quota+1.2/U;x=CEN+d*(np.linalg.norm(x-CEN)*.35+R*.65)
        c0,Np,_,_=T.find_nearest(Vector(x));k=(x-np.array(c0))@np.array(Np)
        if k<1.3/U:x=x+np.array(Np)*(1.3/U-k)
        P.append(x.copy())
        if vu>.45:
            res-=passo
            if res<=0:break
    P=np.array(P)
    if len(P)<5:return None,None
    for _ in range(2):P[1:-1]=P[:-2]*.25+P[1:-1]*.5+P[2:]*.25
    t=np.linspace(0,1,len(P))[:,None];WL=ONDE_['passo'][1]-(ONDE_['passo'][1]-ONDE_['passo'][0])*min(1.,max(0.,(riccio-2)/6));T_=np.gradient(P,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];nn=P-CEN;nn-=(nn*T_).sum(1)[:,None]*T_;nn/=np.linalg.norm(nn,axis=1)[:,None];ll=np.cross(nn,T_)
    an=fase+np.arange(len(P))[:,None]*passo/WL*2*math.pi;P=P+riccio/U*np.clip(t*1.4,0,1)**1.2*(ll*np.sin(an)+nn*(np.cos(an)*.6+.35+fuori*t*1.6))
    # punte: la parte finale si arrotola ad arco, come nella tavola
    m0=int(len(P)*PUNTE['da']);k=len(P)-m0
    if k>3 and riccio>1.5:
        ang=PUNTE['ang']*(.55+.45*math.sin(fase*2.7))*(1 if math.sin(fase*1.9)>0 else -1)*min(1.,riccio/4);lm=PUNTE['fuori']*(.5+.5*math.cos(fase*3.1))
        for i in range(1,k):
            q=i/(k-1);seg=np.diff(P0:=P.copy(),axis=0) if i==1 else seg;j=m0+i-1
            T0=seg[j];l0=np.linalg.norm(T0);T0=T0/l0;n0=nn[j]-(nn[j]@T0)*T0;n0=n0/np.linalg.norm(n0);la=np.cross(n0,T0);an_=ang*q**1.3
            P[j+1]=P[j]+l0*(T0*math.cos(an_)+(la*math.sin(an_)*.8+n0*abs(math.sin(an_))*lm))
        for i in range(m0,len(P)):
            c0,Np,_,_=T.find_nearest(Vector(P[i]));z=(P[i]-np.array(c0))@np.array(Np)
            if z<1.3/U:P[i]+=np.array(Np)*(1.3/U-z)
    return P,np.mean(col[len(col)//3:],0)
TEMPIE=20
PUNTE=dict(da=.58,ang=2.6,fuori=1.1)
ONDE=np.random.default_rng(3).normal(0,1,(24,3))*9.;ONDF=np.random.default_rng(4).uniform(0,6.28,24)
def fase_vicini(p):return float(np.sin(ONDE@p+ONDF).sum())*.62   # ciocche vicine ondeggiano insieme
def nuca(p):return p[2]<.63 and abs(math.atan2(p[0],-p[1]))>1.9
def lung(p):
    z=p[2];a=abs(math.atan2(p[0],-p[1]));L=np.interp(z,[.44,.56,.70,.82,.92,1.],[38,46,62,84,104,112]);return L*(.72 if a<1.75 and z<.80 else 1.)
def ridai(P,m=17):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];q=np.linspace(0,s[-1],min(m,max(5,int(s[-1]*U/5.5))));return np.stack([np.interp(q,s,P[:,i]) for i in range(3)],1)
def tinta(c,k=.45):l=np.clip(c.mean()/CM.mean(),.55,1.7)**k;return l
def nuova(P,c,larg,tipo,giro,punta,luce):
    if P is not None:   # nessun filo che si stacca oltre il profilo della tavola
        for v_ in P[len(P)//2::3]:
            d_=v_-CEN;q_=np.linalg.norm(d_)
            if q_>leggi(d_/q_)[3]+(25 if v_[2]>.86 else 38 if abs(P[0][1])>.13 else 70)/U:return
    if P is not None and P[:,2].max()>1.105:return   # niente fili dritti in cima
    if P is not None and P[-1][1]<-.16 and P[-1][2]>.80 and abs(P[-1][0])<.24:   # il ciuffo ricade davanti
        P=P.copy();t=np.linspace(0,1,len(P));P[:,2]-=min(.075,P[-1][2]-.775)*t**2.2
        for i in range(1,len(P)):
            c0,Np,_,_=T.find_nearest(Vector(P[i]));k=(P[i]-np.array(c0))@np.array(Np)
            if k<2.5/U:P[i]+=np.array(Np)*(2.5/U-k)
    if P is not None and abs(P[0][0])>.17 and P[0][2]<.70 and abs(math.atan2(P[0][0],-P[0][1]))<1.85:return   # davanti all'orecchio niente fili isolati
    if P is not None and abs(P[-1][0])<.225 and P[-1][2]<.755 and P[-1][1]<-.06:return   # niente fili sul sopracciglio
    if P is not None and .0<P[-1][0]<.14 and P[-1][2]<.84 and P[-1][1]<-.06:return   # fronte scoperta a sinistra, come nella tavola
    if P is not None:striscia(ridai(P),larg,tipo,giro,punta,luce*tinta(c))
# 1. strato sotto
for p in poisson(300):P,c=ciocca(p,lung(p)*rng.uniform(.6,.85),rng.uniform(.18,.45),fase_vicini(p),1.2,extra=2.);nuova(P,c,rng.uniform(16,22),rng.choice(['sotto_larga','sotto_mossa']),rng.normal(0,.12),.8,.55)
n1=len(fs)
# 2. ciocche: poche strisce larghe piene di fili fini, onda in fase con le vicine
for p in poisson(690):
    L=lung(p)*(rng.uniform(.66,1.15)*(1.35 if p[2]<.66 else 1) if not nuca(p) else rng.uniform(.55,1.55));st=rng.uniform(.4,1.10)+(.2*rng.random() if p[2]>.9 else 0);fz=fase_vicini(p)+rng.normal(0,.8);ri=rng.uniform(*ONDE_['amp']);dv=rng.normal(0,ONDE_['incrocio']);fu=max(0,rng.normal(.8,.8));ex=rng.uniform(2,20)+(15 if p[1]<-.08 and p[2]>.8 else 0)
    gu,c=ciocca(p,L,st,fz,ri,dev=dv,fuori=fu,extra=ex)
    if gu is None:continue
    for j in range(3):
        c0=T.find_nearest(Vector(p+rng.normal(0,.013,3)))[0];P,c=ciocca(np.array(c0),L*rng.uniform(.85,1.1),st*rng.uniform(.85,1.05),fz+rng.normal(0,.35),ri*rng.uniform(.8,1.25),dev=dv+rng.normal(0,.05),fuori=fu,extra=max(2,ex+rng.normal(0,4)))
        if P is None:continue
        m=min(len(P),len(gu));P=P[:m];t=np.linspace(0,1,m)[:,None];P=P+(gu[:m]-P)*ONDE_['stretta']*t**.7
        nuova(P,c,rng.uniform(5,9.5)*(.75 if nuca(p) else 1.),rng.choice(['media_s','media_z','lunga_punte','fine','rada'],p=[.15,.15,.24,.14,.32]),rng.normal(0,.35),.55,1.)
n2=len(fs)
# 3. fili sciolti
for p in poisson(760):
    P,c=ciocca(p,lung(p)*rng.uniform(.75,1.2),rng.uniform(.9,1.15),fase_vicini(p)+rng.normal(0,1.2),rng.uniform(4,8.5),extra=12.,dev=rng.normal(0,.28),fuori=rng.uniform(.3,1.5));nuova(P,c,rng.uniform(3.5,8),rng.choice(['rada','fili_sciolti'],p=[.55,.45]),rng.normal(0,.5),.6,1.05)
# 4. ciuffetti che cadono sulla fronte, come nella vista frontale della tavola
def fronte(x,z,g):
    h=T.ray_cast(Vector((x,-2,z)),Vector((0,1,0)))[0];return np.array([x,h[1]-g/U,z])
for (x0,z0),(x1,z1),cv in(((.085,.93),(.018,.668),.034),((.09,.925),(-.012,.70),.036),((.075,.935),(-.060,.715),.04),((.10,.92),(.070,.72),.014),((.115,.915),(.130,.70),-.022),((.05,.94),(-.115,.71),.034),((.095,.925),(.045,.69),.025),((.03,.945),(-.15,.72),.03)):
    for j in range(3):
        q=np.linspace(0,1,24);o=rng.normal(0,.007,2);xs=x0+o[0]*.6+(x1+o[0]-x0)*q**1.25+cv*np.sin(q*np.pi)*(1-.6*q)-.024*np.sin(q*7.5+x1*20+j*.25)*q**1.3;zs=z0+(z1+o[1]*1.6-z0)*q
        P=np.array([fronte(a,b,1+(9+j)*math.sin(min(k*1.25,1)*math.pi)**.8*(1-.35*k)+2.5*k) for a,b,k in zip(xs,zs,q)]);striscia(ridai(P,17),rng.uniform(6.,10.),rng.choice(['rada','lunga_punte','fine'],p=[.35,.45,.20]),rng.normal(0,.3),.40,.55)
# pochi fili sottili che attraversano la fronte
for _ in range(13):
    x0=rng.uniform(.0,.13);z0=rng.uniform(.90,.94);x1=x0+rng.uniform(-.17,.03);z1=rng.uniform(.725,.80);cv=rng.uniform(-.02,.045);fz=rng.uniform(0,6.28);q=np.linspace(0,1,24)
    xs=x0+(x1-x0)*q**1.2+cv*np.sin(q*np.pi)+.013*np.sin(q*8+fz)*q;zs=z0+(z1-z0)*q
    P=np.array([fronte(a,b,1+11*math.sin(min(k*1.25,1)*math.pi)**.8*(1-.3*k)+3*k) for a,b,k in zip(xs,zs,q)]);striscia(ridai(P,17),rng.uniform(3.,5.),rng.choice(['fili_sciolti','rada']),rng.normal(0,.3),.35,.6)
# tempie: ciocche che scendono davanti e sopra l'orecchio, come nel profilo della tavola
def lato(sg,y,z,g):
    h=T.ray_cast(Vector((sg*2,y,z)),Vector((-sg,0,0)))[0];return np.array([h[0]+sg*g/U,y,z]) if h else None
for sg in(-1,1):
    for k in range(TEMPIE):
        y0=rng.uniform(-.10,.10);z0=rng.uniform(.80,.90);y1=y0*.9+rng.uniform(-.055,.02);z1=rng.uniform(.52,.635) if y0<.03 else rng.uniform(.62,.68);cv=rng.uniform(-.018,.018);fz=fase_vicini(np.array([sg*.2,y0,.7]))
        for j in range(3):
            q=np.linspace(0,1,22);o=rng.normal(0,.007,2);ys=y0+o[0]+(y1-y0)*q+cv*np.sin(q*np.pi)+.011*np.sin(q*5.5+fz+j*.25)*q;zs=z0+(z1+o[1]-z0)*q;P=[lato(sg,a,b,2+(7+2*j)*math.sin(min(c*1.2,1)*math.pi*.62)+4*c**2) for a,b,c in zip(ys,zs,q)]
            if any(p is None for p in P):continue
            P=np.array(P);xs=np.abs(P[:,0]);xs=np.maximum.accumulate(xs*np.linspace(1,1.0,len(xs)))*.5+xs*.5;P[:,0]=sg*np.convolve(np.pad(xs,2,'edge'),np.ones(5)/5,'valid');striscia(ridai(P,17),rng.uniform(8,13),rng.choice(['media_s','media_z','lunga_punte','rada']),rng.normal(0,.3),.45,.92)
# sopra l'orecchio: strato corto che chiude il vuoto fra tempia e nuca
for sg in(-1,1):
    for _ in range(46):
        c0=lato(sg,rng.uniform(-.03,.115),rng.uniform(.69,.84),1.)
        if c0 is None:continue
        P,c=ciocca(np.array(T.find_nearest(Vector(c0))[0]),rng.uniform(38,62),rng.uniform(.25,.8),fase_vicini(c0),rng.uniform(2,4.5),dev=rng.normal(0,.2),extra=14)
        if P is not None and P[-1][1]>-.10 and abs(P[-1][0])>.15:striscia(ridai(P),rng.uniform(9,14),rng.choice(['media_s','media_z','lunga_punte']),rng.normal(0,.25),.5,.85)
# intorno alla rosa la testa si vede dall'alto: radici in piu'
Rz=RZ2
for i in range(190):
    a=rng.uniform(0,6.28);r=rng.uniform(.004,.085);c0=np.array(T.find_nearest(Vector(Rz+np.array([r*math.cos(a),r*math.sin(a),0])))[0]);P,c=ciocca(c0,rng.uniform(55,95),rng.uniform(.3,.9),rng.uniform(0,6.28),rng.uniform(1,4),dev=rng.normal(0,.15));nuova(P,c,rng.uniform(5,9),rng.choice(['rada','fine','lunga_punte']),rng.normal(0,.2),.5,.7)
print('strisce tri',[2*x for x in(n1,n2-n1,len(fs)-n2)],'totale',2*len(fs))
d=bpy.data.meshes.new('wren_capelli');d.from_pydata([tuple(x) for x in vs],[],fs);u=d.uv_layers.new(name='UV');L=np.empty(len(d.loops),'i');d.loops.foreach_get('vertex_index',L);u.data.foreach_set('uv',np.array(uvs,'f')[L].ravel());d.shade_smooth();d.normals_split_custom_set_from_vertices([tuple(x) for x in nor])
ta=d.color_attributes.new('tinta','FLOAT_COLOR','POINT');ta.data.foreach_set('color',np.c_[np.array(tin),np.ones(len(tin))].astype('f').ravel())
m=bpy.data.materials.new('wren_capelli');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];hs=t.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.88;hs.inputs['Value'].default_value=.92;x=t.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load('/tmp/wren-testa/wren_capelli_bc.png');t.links.new(x.outputs[0],hs.inputs['Color']);dt=t.nodes.new('ShaderNodeTexImage');dt.image=bpy.data.images.load('/tmp/wren-testa/wren_capelli_dati.png');dt.image.colorspace_settings.name='Non-Color';se=t.nodes.new('ShaderNodeSeparateColor');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=.8;mr.inputs[4].default_value=2.;t.links.new(dt.outputs[0],se.inputs[0]);t.links.new(se.outputs[1],mr.inputs[0]);t.links.new(mr.outputs[0],hs.inputs['Value']);bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.25;bu.inputs['Distance'].default_value=.002;t.links.new(se.outputs[1],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal']);at=t.nodes.new('ShaderNodeVertexColor');at.layer_name='tinta';mx=t.nodes.new('ShaderNodeVectorMath');mx.operation='MULTIPLY';uvn=t.nodes.new('ShaderNodeUVMap');mpn=t.nodes.new('ShaderNodeMapping');mpn.inputs['Scale'].default_value=(150,2.2,1);nz_=t.nodes.new('ShaderNodeTexNoise');nz_.inputs['Scale'].default_value=1;nz_.inputs['Detail'].default_value=3;nz_.inputs['Roughness'].default_value=.75;m3=t.nodes.new('ShaderNodeMapRange');m3.inputs[1].default_value=.33;m3.inputs[2].default_value=.70;m3.inputs[3].default_value=.22;m3.inputs[4].default_value=1.45;m4=t.nodes.new('ShaderNodeVectorMath');m4.operation='SCALE';t.links.new(uvn.outputs[0],mpn.inputs[0]);t.links.new(mpn.outputs[0],nz_.inputs['Vector']);t.links.new(nz_.outputs[0],m3.inputs[0]);t.links.new(hs.outputs[0],m4.inputs[0]);t.links.new(m3.outputs[0],m4.inputs['Scale']);t.links.new(m4.outputs[0],mx.inputs[0]);t.links.new(at.outputs[0],mx.inputs[1]);t.links.new(mx.outputs[0],b.inputs['Base Color']);t.links.new(x.outputs[1],b.inputs['Alpha']);b.inputs['Roughness'].default_value=.36;b.inputs['Anisotropic'].default_value=0;b.inputs['Specular IOR Level'].default_value=.10;tl=t.nodes.new('ShaderNodeBsdfTranslucent');t.links.new(mx.outputs[0],tl.inputs[0]);ms=t.nodes.new('ShaderNodeMixShader');ms.inputs[0].default_value=.35;tr=t.nodes.new('ShaderNodeBsdfTransparent');m2=t.nodes.new('ShaderNodeMixShader');b.inputs['Alpha'].links and t.links.remove(b.inputs['Alpha'].links[0]);t.links.new(b.outputs[0],ms.inputs[1]);t.links.new(tl.outputs[0],ms.inputs[2]);t.links.new(x.outputs[1],m2.inputs[0]);t.links.new(tr.outputs[0],m2.inputs[1]);t.links.new(ms.outputs[0],m2.inputs[2]);t.links.new(m2.outputs[0],[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0]);d.materials.append(m)
b.inputs['Specular IOR Level'].default_value=.16;b.inputs['IOR'].default_value=1.12;b.inputs['Roughness'].default_value=.42;b.inputs['Specular Tint'].default_value=(.75,.55,.42,1)   # riflesso radente caldo e basso: senza, la sommità diventa grigia
c=bpy.data.objects.new("wren_capelli",d);bpy.context.scene.collection.objects.link(c);bpy.ops.wm.save_as_mainfile(filepath="/tmp/wren-testa/cap16.blend")
