"""Tavole per il giudizio: 09_tavole.py nome_tavola"""
import sys,os,numpy as np;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));import vedi,bpy,bmesh,gioco;from ossa import *;from pose import P,un,avam
from PIL import Image,ImageDraw,ImageFont
g=gioco.Gioco();C=np.load('colore.npy');V=g.V
P['spalle']=({},{})
def corpo(pose,creta=False):
    Y=g.posa(*pose);o=vedi.scena(Y,g.F,vc=None if creta else C,sub=0);m=o.data;bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
    t=(np.abs(V[:,0])<.14)&(V[:,2]>1.45);f=[q for q in bm.faces if all(t[v.index] for v in q.verts)];geo=list({v for q in f for v in q.verts})+list({e for q in f for e in q.edges})+f
    r=bmesh.ops.bisect_plane(bm,geom=geo,plane_co=(0,.05,1.553),plane_no=(0,.30,1),clear_outer=True)
    # si tiene solo il pezzo piu' grande (via bocca e orbite)
    vis=set();best=[]
    for v in bm.verts:
        if v in vis:continue
        pila=[v];vis.add(v);c=[]
        while pila:
            a=pila.pop();c.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in vis:vis.add(b);pila.append(b)
        if len(c)>len(best):best=c
    k=set(best);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in k],context='VERTS');bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0);bm.to_mesh(m);bm.free();m.shade_smooth()
    s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=1
B=[(90,0,.24,-.06,1.22,.44),(15,5,.24,-.06,1.22,.44),(-35,20,.24,-.06,1.22,.44),(165,5,.24,.0,1.22,.44)];T4=['di lato','di fronte','da dentro','da dietro']
S_=[(0,0,0,0,1.33,1.15),(40,10,0,0,1.33,1.15),(90,0,0,0,1.33,1.15),(180,0,0,0,1.33,1.15)]
L_=[(90,0,.1,.0,.60,1.15),(0,0,.0,0,.60,1.15),(45,8,.0,0,.60,1.15),(180,0,.0,0,.60,1.15)]
M_=[(90,0,.26,-.30,1.22,.42),(0,10,.30,-.30,1.22,.42),(-90,0,.26,-.30,1.22,.42),(40,45,.28,-.30,1.22,.42)]
un2=lambda a,b:un(spalla(SPALLE['giu']),a,b)
P['g90giu']=(un2(gomito(90),avam(75)),{});P['g90su']=(un2(gomito(90),avam(-75)),{});P['psu']=(un2(gomito(90),polso(60)),{});P['pgiu']=(un2(gomito(90),polso(-60)),{})
for a in(45,90,130):P[f'g{a}']=(un(spalla(SPALLE['giu']),gomito(a)),spalla(SPALLE['giu']))
P['k45']=(ginocchio(45),{});P['k90']=(ginocchio(90),{});P['k130']=(ginocchio(130),{})
fr={'DEF-foot.L':rod((1,0,0),0)}
P['a90']=(un(anca(90),ginocchio(90)),{});P['sq']=(un(anca(112,14),ginocchio(125)),)*2
for k_ in('k45','k90','k130','a90','sq'):P[k_]=(un(P[k_][0],spalla(SPALLE['t'])),un(P[k_][1],spalla(SPALLE['t'])))
P['apre']=(un(anca(0,38),spalla(SPALLE['t'])),spalla(SPALLE['t']))
TAV={'1-gomiti':(B,T4,[('g45','gomito 45°'),('g90','gomito 90°'),('g130','gomito 130°')]),
 '2-polsi':(M_,['di lato','di fronte','da dentro','da sopra'],[('psu','polso in su 60°'),('pgiu','polso in giù 60°'),('g90giu','avambraccio girato +75°'),('g90su','avambraccio girato -75°')]),
 '3-spalle':(S_,['di fronte','tre quarti','di lato','da dietro'],[('t','braccia aperte'),('alto','braccia in alto'),('avanti','braccia avanti'),('incrocio','braccio incrociato')]),
 '4-ginocchia-anche':(L_,['di lato','di fronte','tre quarti','da dietro'],[('k45','ginocchio 45°'),('k90','ginocchio 90°'),('k130','ginocchio 130°'),('a90','anca 90°'),('sq','accosciata'),('apre','gamba aperta 38°')])}
if __name__=='__main__':
    nome,riga=sys.argv[1],int(sys.argv[2]);cam,tv,ps=TAV[nome];px=int(os.environ.get('PX',620));n,t=ps[riga]
    corpo(P[n]);f=vedi.scatta(cam,f'/tmp/{nome}{riga}',px,px,20);os.makedirs('tav',exist_ok=True);vedi.unisci(f,f'tav/{nome}_{riga}.png',4,[f'{t}, {q}' for q in tv])
