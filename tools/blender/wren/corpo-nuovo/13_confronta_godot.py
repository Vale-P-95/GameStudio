"""Ossa e forme lette da Godot contro il calcolo di gioco.py: scarto massimo della pelle in mm"""
import sys,os,json,numpy as np;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.dirname(Q)]
import gioco,pose,glb
g=gioco.Gioco();A=np.load('gioco/attesi.npz');U=json.load(open(sys.argv[1]));P=lambda m:np.array(m).reshape(3,4)
rip=json.load(open('gioco/ossa_riposo.json'));R={k:np.array(v) for k,v in rip.items()}
for n,d in U.items():
    if n not in A.files:continue
    X=g.V.copy()
    for k,w in d['forme'].items():
        if not k.startswith('cor_'):continue
        k,L=k[4:-2],k[-1];D=g.K[k];X+=w*(D if L=='L' else D[g.mi]*[-1,1,1])
    M=np.stack([P(d['ossa'][b])@np.linalg.inv(R[b]) for b in g.B]);Y=np.einsum('vb,bij,vj->vi',g.W,M,np.c_[glb.gira(X),np.ones(len(X))],optimize=True);e=np.linalg.norm(Y-A[n],axis=1)*1000;print(n,'scarto mm: 99%%=%.2f massimo=%.2f'%(np.percentile(e,99),e.max()))
