"""Maschere degli interni: usura e correnti d'aria (RGB), sagoma dei vetri proiettata a terra.

Uso: python hollow_plains_interior_masks.py interior_wear_noise.png interior_window_cookie.png
"""
import numpy as np, sys
from PIL import Image
N=512; r=np.random.default_rng(7); fx=np.fft.fftfreq(N)[:,None]*N; fy=np.fft.fftfreq(N)[None]*N
def f(H):
    H=np.where((fx==0)&(fy==0),0,H); a=np.fft.ifft2(np.fft.fft2(r.normal(size=(N,N)))*H).real; o=a.argsort(axis=None).argsort().reshape(N,N)/(N*N)   # istogramma uniforme
    return (o-.5)*.86+.5
k=np.hypot(fx,fy)+1e-6
R=f(k**-1.9); G=f(k**-1.05*np.exp(-(k/190)**2)); B=f(np.exp(-(fx/60)**2)*np.exp(-(fy/2.2)**2)*(k>3))
Image.fromarray((np.dstack([R,G,B])*255).astype('u1')).save(sys.argv[1])
# griglia di vetri per il fascio proiettato a terra
n=256; u,v=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n); s=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
U,V=(u-.2)/.6,(v-.14)/.72; m=s(-.02,.03,U)*s(1.02,.97,U)*s(-.02,.03,V)*s(1.02,.97,V)
for c in (1/2,): m*=1-s(.045,.02,abs(U-c))
for c in (1/3,2/3): m*=1-s(.035,.015,abs(V-c))
m*=.75+.25*np.sin(u*17+v*9)*np.sin(v*13); Image.fromarray((np.clip(m,0,1)*255).astype('u1')).convert('RGB').save(sys.argv[2])
