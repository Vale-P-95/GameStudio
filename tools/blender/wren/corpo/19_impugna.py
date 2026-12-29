"""impugna.py: chiude la mano sul manico della spada. Trova la posa per contatto (manico ovale, falangi come capsule, palmo dalla mesh)
e la scrive in presa.json: gradi per osso e posizione della spada rispetto alla mano. Riferimento: tavola 8b."""
import bpy,json,numpy as np,sys
from scipy.optimize import least_squares
sys.path.insert(0,'/tmp/wren-corpo')
A_,B_=.0138,.0186   # semiassi del manico: B_ nel piano del filo, che segue le nocche; A_ verso il palmo
# (fino al 28/12 erano scambiati e la spada colpiva di piatto: docs/ERRORI.md, E-260)
def rot(ax,a):
    ax=np.asarray(ax,float);ax=ax/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
J=json.load(open('/tmp/wren-corpo/giunte_mani.json'));bpy.ops.wm.open_mainfile(filepath='/tmp/wren-corpo/wren_rig.blend');OUT={}
for L in'RL':
    j={k:np.array(x,float) for k,x in J[L].items()};o=bpy.data.objects['wren_mano_dx' if L=='R' else 'wren_mano_sx'];M=np.array(o.matrix_world);X=np.array([M[:3,:3]@np.array(v.co)+M[:3,3] for v in o.data.vertices]);g={x.index:x.name for x in o.vertex_groups}
    W={}
    for v in o.data.vertices:
        for q in v.groups:W.setdefault(g[q.group],np.zeros(len(X)))[v.index]=q.weight
    F=['f_index','f_middle','f_ring','f_pinky'];wm=j['f_middle'][3]-j['f_middle'][0];wm/=np.linalg.norm(wm);tr=j['f_index'][0]-j['f_pinky'][0];tr-=(tr@wm)*wm;tr/=np.linalg.norm(tr);n=np.cross(wm,tr);n*=np.sign(n[1])   # verso il palmo
    def rf(d,i):
        a,b=j[d][i],j[d][i+1];u=b-a;s=W[f'DEF-{d}.0{i+1}.{L}']>.6;t=np.clip((X[s]-a)@u/(u@u),0,1);k=(t>.2)&(t<.8);e=X[s]-a-t[:,None]*u;return np.median(np.linalg.norm(e[k],axis=1))
    r={d:[rf(d,i) for i in range(3)] for d in F+['thumb']}
    palmo=X[(W[f'DEF-hand.{L}']>.75)&((X-j['f_middle'][0])@n>0)]
    c0=np.mean([j[d][0] for d in F],0)
    def manico(p):   # a lungo le dita, b fuori dal palmo, inclinazione, giro della sezione
        ax=np.cos(p[2])*tr+np.sin(p[2])*wm;ax/=np.linalg.norm(ax);c=c0+wm*p[0]+n*p[1];e1=n-(n@ax)*ax;e1/=np.linalg.norm(e1);e2=np.cross(ax,e1);ro=rot(ax,p[3]);return c,ax,ro@e1,ro@e2
    def dist(P,h):  # distanza con segno dalla superficie del manico
        c,ax,e1,e2=h;q=P-c;u,v=q@e1,q@e2;k=np.sqrt((u/A_)**2+(v/B_)**2)+1e-9;ro=np.hypot(u,v);return ro*(1-1/k)
    def catena(d,q,ap):
        p=j[d];w=p[3]-p[0];w/=np.linalg.norm(w);ax=np.cross(w,n);ax/=np.linalg.norm(ax);R=rot(n,ap);out=[p[0]]
        for i in range(3):R=R@rot(ax,q[i]);out.append(out[-1]+R@(p[i+1]-p[i]))
        return np.array(out),ax
    base=np.radians([62,88,48])
    def res(x):
        h=manico(x[:4]);e=[];dp=dist(palmo,h);s=np.sort(dp);e+=[(s[:12].mean()+.0015)*4e2,(x[0]+.012)*30,(x[2]-np.radians(16))*1.2,(x[3])*1.0]
        for k,d in enumerate(F):
            q=x[4+4*k:8+4*k];P,_=catena(d,q[:3],q[3])
            for i in range(3):
                t=np.linspace(.15,.95,5)[:,None];S=P[i]+(P[i+1]-P[i])*t;dd=dist(S,h)-r[d][i];m=dd.min();e.append(np.minimum(dd,-.0012).sum()*250+.3*250*.0012*5*0);e.append((m+.0012)*(500 if i else 160))
            e+=list((q[:3]-base)*np.array([.5,.4,.6]));e.append(q[3]*2.)
            e+=list(np.minimum(q[:3]-np.radians([10,25,8]),0)*20)+list(np.maximum(q[:3]-np.radians([95,112,75]),0)*20)
            if k:  # dita vicine senza compenetrarsi
                for i in(1,2):e.append(min(np.linalg.norm((P[i]+P[i+1])/2-(Po[i]+Po[i+1])/2)-r[d][i]-r[F[k-1]][i]+.0015,0)*500)
            Po=P
        return np.array(e)
    x0=np.r_[-.012,.026,np.radians(16),0,np.tile(np.r_[base,0],4)];b=least_squares(res,x0,max_nfev=80);x=b.x;h=manico(x[:4])
    print(L,'manico',np.round(x[:2]*1000,1),np.degrees(x[2:4]).round(1),'dita',{d:np.degrees(x[4+4*k:8+4*k]).round() .tolist() for k,d in enumerate(F)},'costo',round(b.cost,3))
    CH={d:catena(d,x[4+4*k:7+4*k],x[7+4*k])[0] for k,d in enumerate(F)}
    # pollice: polpastrello sopra la seconda falange dell'indice e del medio, di traverso
    p=j['thumb'];w=p[3]-p[0];w/=np.linalg.norm(w)
    def poll(y):
        R=rot(tr,y[0])@rot(wm,y[1])@rot(n,y[2]);out=[p[0]];ax=np.cross(w,np.cross(tr,w)+n*.8);ax/=np.linalg.norm(ax);out.append(out[-1]+R@(p[1]-p[0]))
        for i in(1,2):R=R@rot(ax,y[2+i]);out.append(out[-1]+R@(p[i+1]-p[i]))
        return np.array(out),ax
    ib=(CH['f_index'][2]+CH['f_index'][3])/2;mb=(CH['f_middle'][2]+CH['f_middle'][3])/2;c,ax,e1,e2=h;me=.55*ib+.45*mb;fu=me-c-((me-c)@ax)*ax;fu/=np.linalg.norm(fu);bers=me+fu*(r['f_index'][2]+r['thumb'][2]-.002)
    def rt(y):
        P,_=poll(y);e=list((((P[2]+2*P[3])/3-bers))*300);
        for i in(1,2):
            for t in(.2,.5,.8,1):e.append(min(dist(P[i]+(P[i+1]-P[i])*t,h)-r['thumb'][i]+.001,0)*400)
            for d in('f_index','f_middle'):
                for k in range(3):e.append(min(np.linalg.norm((P[i]+P[i+1])/2-(CH[d][k]+CH[d][k+1])/2)-r['thumb'][i]-r[d][k]+.002,0)*300)
        return np.array(e+list(np.array(y)*[.8,.8,.8,.5,.5])+[min(y[3],0)*20,min(y[4],0)*20,max(y[3]-1.2,0)*20,max(y[4]-1.3,0)*20])
    best=min((least_squares(rt,np.array(s)) for s in((0,0,0,.4,.4),(.6,0,0,.4,.4),(-.6,0,0,.4,.4),(0,.6,0,.4,.4),(0,-.6,0,.4,.4),(0,0,.6,.4,.4),(0,0,-.6,.4,.4))),key=lambda q:q.cost);y=best.x;P,axp=poll(y);print('  pollice',np.degrees(y).round(),'punta a mm',round(np.linalg.norm((P[2]+2*P[3])/3-bers)*1000,1),'costo',round(best.cost,3))
    # guardia: l'indice la sfiora
    ii=CH['f_index'];lato=1 if ax@tr>0 else -1;sopra=max((ii[i]-c)@ax*lato for i in range(1,4))+r['f_index'][1]+.0015
    OUT[L]=dict(dita={d:dict(asse=catena(d,[0,0,0],0)[1].tolist(),gradi=np.degrees(x[4+4*k:7+4*k]).tolist(),apre=float(np.degrees(x[7+4*k]))) for k,d in enumerate(F)},n=n.tolist(),tr=tr.tolist(),wm=wm.tolist(),pollice=dict(asse=axp.tolist(),gradi=np.degrees(y).tolist()),centro=c.tolist(),lungo=(ax*lato).tolist(),filo=e2.tolist(),guardia=float(sopra))
json.dump(OUT,open('/tmp/wren-corpo/presa.json','w'),indent=1)
