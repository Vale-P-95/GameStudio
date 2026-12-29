import numpy as np,cv2
O=np.load('mO.npy');R=2048;rg=np.random.default_rng(7);O=O*np.array([.84,.885,.93]);g=lambda M,s:cv2.GaussianBlur(M.astype('f4'),(0,0),s)
for lato,seme in(('dx',7),('sx',21)):
    rg=np.random.default_rng(seme);z=g(rg.normal(0,1,(R//8,R//8)),7);z=cv2.resize(z/z.std(),(R,R),interpolation=3);A=O*(1+.022*z[...,None]);L=np.zeros((R,R),'f4')
    for _ in range(170):x,y=rg.integers(0,R,2);cv2.circle(L,(int(x),int(y)),int(rg.integers(1,4)),float(rg.uniform(.2,.65)),-1)
    L=g(L,1.1)[...,None];A=A*(1-L*np.array([.30,.42,.48]));cv2.imwrite(f'M_colore_{lato}.png',A.clip(0,255).astype('u1')[...,::-1])
N=cv2.imread('M_normale.png');N[...,2]=255-N[...,2];cv2.imwrite('M_normale_sx.png',N)
