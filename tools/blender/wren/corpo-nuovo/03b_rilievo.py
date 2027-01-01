"""Muscoli di busto, schiena e arti letti dal modello Tripo e riportati sulla maglia, senza vene. Solo il rilievo sotto i 6-7 cm: volumi e misure restano quelli delle viste. Scrive rilievo.npz"""
import sys,os,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.spatial import cKDTree;from maglia import *;import scipy.sparse as sp
ls=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
z=np.load('avv1.npz');P,F=z['v'],z['f'];n=len(P);N=norm(P,F);t=np.load('tr.npz')['v']
d,i=cKDTree(t).query(P,k=24,workers=4);w=np.exp(-(d/.004)**2)+1e-12;h=((((t[i]*w[:,:,None]).sum(1)/w.sum(1)[:,None])-P)*N).sum(1)
L=sp.identity(n)-lap(F,n);s=h.copy()
for _ in range(60):s=L@s
b=np.clip(h-s,-.006,.006);m=b.copy()
for _ in range(3):m=L@m                 # sugli arti le vene spariscono, restano i muscoli
V=np.load('vol.npz')['v'];x=np.abs(V[:,0]);zz=V[:,2];W=np.load('pesi.npz');B=[str(q) for q in W['B']];pr=lambda *k:W['W'][:,[j for j,q in enumerate(B) if q.startswith(k)]].sum(1)
arti=ls(pr('DEF-upper_arm','DEF-forearm','DEF-elbow','DEF-thigh','DEF-shin','DEF-knee'));mani=ls(pr('DEF-hand','DEF-f_','DEF-thumb')*1.5);testa=ls((zz-1.50)/.03)
b=(b+L@b)/2;r=(b*1.7*(1-arti)+m*.8*arti)*(1-mani)*(1-testa)*ls((zz-.10)/.06)
# dove stanno i pantaloncini Tripo ha pieghe di stoffa: niente rilievo
r*=1-ls((zz-.70)/.03)*(1-ls((zz-1.04)/.03))
r*=1-.8*(1-ls((x-.004)/.014))*ls((zz-1.2)/.04)   # gobbette finte sulla linea dello sterno
np.savez('rilievo.npz',r=r);print('rilievo mm 1/99%',np.percentile(r*1000,[1,99]).round(1))
