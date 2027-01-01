"""Mette il braccio di Wren nelle pose delle foto vere: direzioni spalla-gomito e gomito-polso -> rotazioni locali."""
from monta import *
import json
m=Modello(D+'wren_intero.glb'); n=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def posa(l,u_,f_,gi):
    L=Lato(m,l); u,fo,h=(m.rest[m.b(f'DEF-{x}.{l}')][:3,:3] for x in('upper_arm','forearm','hand')); u_,f_=n(u_),n(f_); b=np.arccos(u_@f_); fr=n(f_-(f_@u_)*u_)
    N=np.stack([u_,fr,np.cross(u_,fr)*np.sign(np.cross(L.Fo[:,0],L.Fo[:,1])@L.Fo[:,2])],1); Du=N@L.Fo.T
    R1=L.rot_piega(b-L.beta); Rt=R1@L.giro(L.Fa,gi+90); q=lambda M:R.from_matrix(M).as_quat().tolist()
    nodi={x.get('name'):x for x in m.n}; nome=f'DEF-upper_arm.{l}'; loc=mat(nodi[nome])[:3,:3]; pad=u@loc.T
    return np.degrees(b),{nome:q(pad.T@Du@u),f'DEF-forearm.{l}':q(u.T@R1@fo),f'DEF-hand.{l}':q((R1@fo).T@Rt@h)}
Z=[('1_L','L',(.9,.4,.5),(-.65,.7,-.1),0,[.1,-.25,1],1.15),('2_R','R',(-100,65,40),(25,130,30),-70,[0,-.15,1],1.35),('3_R','R',(-65,43,15),(-45,42,25),-70,[0,-.3,1],1.45),('4_L','L',(43,-10,-45),(4,-88,40),0,[.1,-.05,-1],1.3)]
o=[]
for nome,l,u,f,gi,v,d in Z:
    b,p=posa(l,u,f,gi); print(nome,round(b)); o.append(dict(nome=nome,clip='',t=0,posa=p,lato=l,vista=[-v[0] if l=='R' else v[0],v[1],v[2]],dist=d,k=1.,nudo=True))
json.dump(o,open('f1.json','w')); a=json.load(open('a2.json')); json.dump([dict(x,dist=1.0) for x in a if x['nome'] in('Corre_R_d','Corre_L_f','Colpo_Leggero_R_f','Climb_Up_R_f')],open('f2.json','w'))
