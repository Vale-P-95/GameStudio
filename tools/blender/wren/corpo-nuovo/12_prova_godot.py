"""Prima prova in Godot: corpo nudo in un pezzo solo e poi diviso, con le forme correttive. Scrive gioco/corpo_intero.glb, gioco/corpo_pezzi.glb, correttive.json e pose.json"""
import sys,os,json,numpy as np;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.dirname(Q)]
import bpy,gioco,pose,glb,correttive_dati as CD;from maglia import *;from ossa import *
def scheletro():
    bpy.ops.wm.open_mainfile(filepath='fuori/wren_corpo_nudo_pieghe.blend');a=next(o for o in bpy.data.objects if o.type=='ARMATURE').data;K=np.eye(4);K[:3,:3]=glb.C;return [(b.name,b.parent.name if b.parent else None,K@np.array(b.matrix_local)) for b in a.bones]
def forme(g):
    o={}
    for k,d in g.K.items():o[f'cor_{k}_L']=d;o[f'cor_{k}_R']=d[g.mi]*[-1,1,1]
    return o
def parte(V,N,UV,W,Fo,No,idx,ff,F,tutte=False):
    """estrae le facce ff; tiene solo le forme che muovono qualcosa"""
    t=F[ff];v,i=np.unique(t,return_inverse=True);i=i.reshape(-1,4);J,w=glb.quattro(W[v],idx);f={k:dict(POSITION=glb.gira(d[v]),NORMAL=glb.gira(No[k][v])) for k,d in Fo.items() if tutte or (np.linalg.norm(d[v],axis=1)>0).any()}
    return dict(POSITION=glb.gira(V[v]),NORMAL=glb.gira(N[v]),TEXCOORD_0=UV[v],JOINTS_0=J,WEIGHTS_0=w,i=np.r_[i[:,[0,1,2]],i[:,[0,2,3]]],forme=f)
def locali(ossa,p,lato):
    """rotazioni in assi del mondo -> quaternioni locali dell'osso in assi glTF (giro dal riposo)"""
    M={o[0]:o[2][:3,:3] for o in ossa};SX=np.diag([-1.,1,1]);r={}
    for b,R in p.items():
        if lato=='R':b=b[:-1]+'R';R=SX@R@SX
        R=glb.C@R@glb.C.T;q=M[b];r[b]=glb.quat(q.T@R@q).tolist()
    return r
if __name__=='__main__':
    g=gioco.Gioco();os.makedirs('gioco',exist_ok=True);os_=scheletro();nn=[o[0] for o in os_];idx=[nn.index(b) for b in g.B];F=g.F;N=norm(g.V,F);Fo=forme(g);No={k:norm(g.V+d,F)-N for k,d in Fo.items()};UV=np.zeros((len(g.V),2))
    x=np.abs(g.V[:,0]);z=g.V[:,2];c=g.V[F].mean(1);brac=g.W[:,[i for i,b in enumerate(g.B) if b.startswith(('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-hand','DEF-f_','DEF-thumb'))]].sum(1)[F].mean(1)
    s=c[:,0]>0;zona=np.where(brac>.97,np.where(s,1,2),np.where(c[:,2]>1.08,0,np.where(c[:,2]>.72,3,np.where(s,4,5))))
    for nome,z_ in(('corpo_intero',np.zeros(len(F),int)),('corpo_pezzi',zona)):
        w=glb.Scrivi();w.scheletro(os_);tot=0
        for k in np.unique(z_):
            p=parte(g.V,N,UV,g.W,Fo,No,idx,np.where(z_==k)[0],F);w.pezzo(f'corpo_{k}',[p]);tot+=len(p['POSITION'])*len(p['forme']);print(nome,k,'punti',len(p['POSITION']),'forme',len(p['forme']))
        w.salva(f'gioco/{nome}.glb');print(nome,'punti x forme',tot)
    json.dump(CD.dati(g),open('gioco/correttive.json','w'))
    json.dump({n:{**locali(os_,a,'L'),**locali(os_,b,'R')} for n,(a,b) in pose.P.items()},open('gioco/pose.json','w'))
    json.dump({o[0]:o[2].tolist() for o in os_},open('gioco/ossa_riposo.json','w'))
    np.savez('gioco/attesi.npz',**{n:glb.gira(g.posa(a,b)) for n,(a,b) in pose.P.items() if n in('gomito130','t','alto','accosciata','incrocio','polsosu')})
