"""video.py resto modulo [passo]: rende i fotogrammi i con i%modulo==resto"""
import sys;sys.path.insert(0,'/tmp/wren-corpo')
from atti import *
FPS,DUR=24,9.0;N=int(FPS*DUR);H0=dict(al=0,ab=22,av=0,go=12,gmr=0,gml=0,dt=.18,bt=0,an=0,gi=0,pi=0,bz=0,te=0,by=0)
K=[(0,{}),(.4,{}),(1.5,dict(al=95,ab=0,go=4,dt=.05,te=-8)),(2.0,dict(al=95,ab=0,go=4,dt=.05,te=-8)),(2.9,{}),(3.6,dict(go=112,ab=16,dt=1,av=8)),(4.1,dict(go=80,ab=16,dt=1,av=20,gmr=75,gml=-75)),(4.6,dict(go=80,ab=16,dt=.1,av=20,gmr=-55,gml=55)),
 (5.5,dict(an=85,gi=108,pi=-23,bz=-.365,by=.04,ab=18,av=52,go=20,te=6)),(5.8,dict(an=85,gi=108,pi=-23,bz=-.365,by=.04,ab=18,av=52,go=20,te=6)),(6.7,{}),(7.0,dict(bt=-14)),(7.5,dict(bt=40,te=0,go=25)),(8.1,dict(bt=-38,go=25)),(8.7,{}),(9.0,{})]
C=[(0,30),(2,8),(4,-35),(5.6,48),(7,25),(9,15)]
def interp(k,t,nome):
    ts=np.array([x[0] for x in K]);vs=np.array([x[1].get(nome,H0[nome]) for x in K],float);i=min(np.searchsorted(ts,t,'right')-1,len(ts)-2);u=(t-ts[i])/(ts[i+1]-ts[i]);u=np.clip(u,0,1);u=u*u*u*(u*(6*u-15)+10);return vs[i]*(1-u)+vs[i+1]*u
def cam(t):
    ts=np.array([c[0] for c in C],float);vs=np.array([c[1] for c in C],float);i=min(np.searchsorted(ts,t,'right')-1,len(ts)-2);u=(t-ts[i])/(ts[i+1]-ts[i]);u=u*u*(3-2*u);return vs[i]*(1-u)+vs[i+1]*u
# giacca: molle smorzate spinte da giro del busto, salto del bacino e vento
D_=1/240;LE={'FL':35,'SL':95,'B':180,'SR':-95,'FR':-35};st={k:[0,0,0,0] for k in LE};traccia={};pv=pw=0;pb=pz=0
for n in range(int(DUR/D_)+1):
    t=n*D_;b=math.radians(interp(K,t,'bt'))*.65;z=interp(K,t,'bz');vb=(b-pb)/D_ if n else 0;vz=(z-pz)/D_ if n else 0;ab=(vb-pv)/D_ if n else 0;pb,pz,pv=b,z,vb
    for k,a in LE.items():
        lato=math.sin(math.radians(a));vento=5+4.5*math.sin(2.1*t+a*.02)+2.5*math.sin(5.3*t+a*.05)
        ob=vento*(1.0 if a==180 or k in('FL','SL') else .55)+2.6*vb*vb-lato*vb*3.2*(1 if abs(a)<60 else .3)-vz*22
        s=st[k];w=11.;acc=w*w*(ob-s[0])-2*.32*w*s[1];s[1]+=acc*D_;s[0]+=s[1]*D_
        if s[0]<-1.5:s[0]=-1.5;s[1]*=-.2
        w=14.;acc=w*w*(s[0]*1.15-s[2])-2*.28*w*s[3];s[3]+=acc*D_;s[2]+=s[3]*D_;s[2]=max(s[2],-3)
    if n%int(1/D_/FPS)==0:traccia[n//int(1/D_/FPS)]={k:(min(v[0],42),min(v[2],50)) for k,v in st.items()}
s,co,r=scena('/tmp/wren-corpo/wren_rig.blend',720,960,12,71);s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
def posa(i):
    t=i/FPS;v={k:interp(K,t,k) for k in H0};S.azzera(r)
    for L in'LR':
        alza(r,L,v['al']);abbassa(r,L,v['ab']);avanti(r,L,v['av']);gomito(r,L,v['go']);gira_mano(r,L,v['gmr' if L=='R' else 'gml']);dita(r,L,v['dt'],min(v['dt'],.85));anca(r,L,v['an']);ginocchio(r,L,v['gi']);piede(r,L,v['an']-v['gi'])
    # i piedi restano dove sono: il bacino scende quanto chiedono le gambe
    bpy.context.view_layer.update();c=r.pose.bones['DEF-foot.L'].head;v['bz']=.085-c.z;abbassa_bacino(r,v['bz'],(.038-c.y));busto(r,(0,0,1),v['bt']);testa(r,(0,0,1),-v['bt']*.55);testa(r,(1,0,0),v['te']+1.2*math.sin(t*1.7))
    # borsa e pendenti: la coscia li spinge, il resto li fa oscillare
    o_=traccia[i];S.ruota(r,'DEF-borsa',(1,0,0),-.62*v['an']);S.ruota(r,'DEF-borsa',(0,0,1),.12*v['bt'])
    for q in(1,2):S.ruota(r,f'DEF-pendente_{q}',(1,0,0),-.80*v['an']-(o_['SL'][0]-5)*.5)
    for k,(a,b) in traccia[i].items():giacca(r,k,a,b*.6)
    bl=max([max(0,1-abs(t-q)/.09) for q in(.9,3.1,5.0,6.9,8.4)])
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks:
                if k.name.startswith('eyeBlink'):k.value=bl
    S.aiuti(r);guarda(co,cam(t),.25,4.3,(0,0,.93+.35*v['bz']))
if __name__=='__main__':
    a,m=int(sys.argv[1]),int(sys.argv[2])
    for i in range(N):
        if i%m==a and (len(sys.argv)<5 or int(sys.argv[3])<=i<=int(sys.argv[4])):posa(i);s.render.filepath=f'/tmp/wren-corpo/vid/{i:04d}.jpg';bpy.ops.render.render(write_still=True)
