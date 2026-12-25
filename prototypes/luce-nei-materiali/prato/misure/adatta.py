# PROTOTYPE - NOT FOR PRODUCTION
"""Fits the constants of meadow.gdshaderinc on the rays of tracer.c. Run it inside misure/.
Here the area has no factor 1.3 in front (it comes out as "clump"): in the shader it multiplies the
area, so the sky constant is divided by 1.3, the last two of `bounced` too, the first by 1.3^2."""
import numpy as np,sys
from scipy.optimize import least_squares
files={"meadow":(.375,0),"tall":(.53,0),"barley":(.83,0),"tall_bow":(.53,.2)}
D={}
for f,(H,b) in files.items():
    r={}
    for l in open(f+".txt"):
        p=l.split(); r.setdefault(p[0],[]).append([float(x) for x in p[1:]])
    D[f]=(H,b,{k:np.array(v) for k,v in r.items()})
def G(e,w,sp,sl):
    e=np.radians(e);w=np.radians(w);c=(np.sin(e)+sl*np.cos(w)*np.cos(e))/np.sqrt(1+sl*sl)
    return .6366*np.sqrt(1-sp-(1-3*sp)*c*c)
rad=np.radians
def F(L,h,q): return L*np.exp(-q[1]*h)
def resP(q,full=False):
    e=[]
    for f,(H,b,r) in D.items():
        P=r["P"];L=r["L"][0,0]
        t=np.array([q[2]*F(L,h,q)*G(el,w,q[3],q[4]*b/H)/np.sin(rad(el)) for el,w,h,_ in P])
        e.append(np.exp(-t)-P[:,3])
    if full:
        for f,x in zip(D,e): print("  P",f,"rms",np.sqrt(np.mean(x**2)).round(3),"max",abs(x).max().round(3))
    return np.concatenate(e)
def resG(q): return np.array([G(el,w,q[3],q[4]*b/H)-g for f,(H,b,r) in D.items() for el,w,g in r["G"]])
s=least_squares(lambda p:np.concatenate([resP([0,*p]),2*resG([0,*p])]),[3,1.2,.18,1.2]);q=[0,*s.x];print("fall, clump, spread, slope",np.round(q,3));resP(q,True);print("  G",np.sqrt(np.mean(resG(q)**2)).round(3),abs(resG(q)).max().round(3))
def resD(k,full=False):
    o=[np.exp(-k[0]*F(r["L"][0,0],r["D"][:,0],q))-r["D"][:,1] for H,b,r in D.values()]
    return np.concatenate(o)
s=least_squares(resD,[1.2]);print("sky",s.x.round(3),"rms",np.sqrt(np.mean(s.fun**2)).round(3),"max",abs(s.fun).max().round(3))
def glow(c,el,om,h,L):
    g=G(el,90,q[3],0);K=q[2]*g/np.sin(rad(el));A=F(L,h,q);k=c[2]*np.sqrt(1-om)
    if abs(K-k)<.03:k=K-.03
    return c[0]*om*g/(K*K-k*k)*((K+c[1])/(k+c[1])*np.exp(-k*A)-np.exp(-K*A))
def resB(c,full=False):
    o=[]
    for f,(H,b,r) in D.items():
        if b>0: continue
        B=r["B"];L=r["L"][0,0];o.append(np.array([glow(c,el,om,h,L) for el,om,h,_ in B])-B[:,3])
        if full:
            for el in (12,25,62):
                m=(B[:,0]==el)&(B[:,1]==.85);print("  ",f,el,B[m][:,3].round(2),(o[-1][m]+B[m][:,3]).round(2))
    return np.concatenate(o)
s=least_squares(resB,[1,1,1]);print("bounced",s.x.round(3),"rms",np.sqrt(np.mean(s.fun**2)).round(3),"max",abs(s.fun).max().round(3));resB(s.x,True)
def hot(hs):
    e=[];n=[]
    for H,b,r in D.values():
        S=r["S"];L=r["L"][0,0]
        for el,v,z,h,got,_ in S:
            s_=np.array([np.cos(rad(el)),0])/np.sin(rad(el));v_=np.array([np.cos(rad(z)),np.sin(rad(z))])/np.tan(rad(v))
            A=q[2]*F(L,h,q); ts=A*G(el,0,q[3],q[4]*b/H)/np.sin(rad(el));tv=A*G(v,z,q[3],q[4]*b/H)/np.sin(rad(v))
            ap=np.hypot(*(s_-v_))*max(1-h,0)*H; e.append(np.exp(-max(ts-np.sqrt(ts*tv)*hs[0]/(hs[0]+ap),0))-got);n.append(np.exp(-ts)-got)
    return np.array(e),np.array(n)
s=least_squares(lambda x:hot(x)[0],[.02]);print("hotspot",s.x,"rms",np.sqrt(np.mean(s.fun**2)).round(3),"without",np.sqrt(np.mean(hot(s.x)[1]**2)).round(3))
