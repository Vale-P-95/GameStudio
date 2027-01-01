import sys; from piega import *; import rend, pickle
o=pickle.load(open(sys.argv[1],'rb')); L=Lato(Modello(D+'wren_intero.glb'),'L'); X,f,w=o['X'],o['f'],o['w']
s=rend.scena(400,6); me=rend.mat((.55,.40,.32)); ri=[];U=L.Fo; nn=[]
PP=[(50,0,0),(72,0,1),(90,70,2),(128,40,4)]
for p,gi,k in PP:
    Y=deforma(X+o['mo'][k],w,posa_nodi(L,p,gi)); ob=rend.maglia(Y,f,me); q=[]
    for j,v in enumerate((U[:,2],U[:,2]+U[:,1],-U[:,2],U[:,2]-U[:,1])): g_=f'/tmp/w/q4_{p}_{gi}_{j}.png'; rend.foto(s,L.go+.03*(U[:,1]-U[:,0]),v,-L.xo,.36,g_); q.append(g_)
    ri.append(q); nn.append(f'{p} {gi}'); rend.bpy.data.objects.remove(ob)
rend.griglia(ri,nn,'p4.png')
