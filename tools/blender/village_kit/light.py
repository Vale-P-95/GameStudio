"""Teste dei tronchi nitide e luce delle finestre nell'atlante del villaggio.
Ridipinge i due riquadri dei tronchi tagliati (anelli fini, spacchi, segni di sega, corteccia), apre nello spazio libero fra quattro pietre
una cella chiara per vetri e lanterne accesi, e scrive la mappa di emissione, nera ovunque tranne che in quella cella.
Uso: python tools/blender/village_kit/light.py <cartella con hp_village_kit_albedo.png e hp_village_kit_relief.png>"""
import sys

import numpy as np
from PIL import Image

D = sys.argv[1]
A = np.asarray(Image.open(f"{D}/hp_village_kit_albedo.png").convert("RGB")).astype(np.float32)/255
N = np.asarray(Image.open(f"{D}/hp_village_kit_relief.png").convert("RGB")).copy()
S = A.shape[0]; K = S//N.shape[0]; CELL, ROOM = (2012, 1500, 72), (1500, 1500)                                         # x, y, lato: usata da LITC in parts.py


def band(R, h, w, lo, hi):
    """Rumore con lunghezze d'onda fra lo e hi pixel, deviazione 1."""
    f = np.hypot(np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None])
    q = np.fft.irfft2(np.fft.rfft2(R.standard_normal((h, w)))*((f > 1/hi) & (f < 1/lo))/np.maximum(f, 1e-4), (h, w)); return (q/q.std()).astype(np.float32)


def end(k, s=512):
    """Testa di tronco: altezza e colore dalla stessa forma. Anelli di larghezza irregolare, piu' fitti verso la corteccia."""
    R = np.random.default_rng(310+k); y, x = (np.mgrid[0:s, 0:s].astype(np.float32)-s/2)/(s/2); cx, cy = R.uniform(-.09, .09, 2); a = np.arctan2(y-cy, x-cx); r = np.hypot(x, y)
    c = np.hypot(x-cx, y-cy); w = sum(R.uniform(.004, .017)/j**.5*np.cos(j*a+R.uniform(0, 6.3)) for j in (2, 3, 5, 7)); q = np.clip(c/np.maximum(.86+.02*np.cos(3*a+k), .1)*(.93+.07*r)+w*(2*c)+.0035*band(R, s, s, 20, 90), 0, 1.3)
    e = np.cumsum(R.uniform(.45, 1.5, 30)*np.linspace(1.5, .62, 30)); e = np.concatenate([[0], e/e[-1]]); i = np.clip(np.searchsorted(e, q.ravel()).reshape(q.shape)-1, 0, 29); t = (q-e[i])/(e[i+1]-e[i]); tone = R.uniform(-1, 1, 30)[i]
    late = np.clip((t-.52)/.42, 0, 1)**2*np.clip((1.02-t)/.06, 0, 1)                                  # legno tardivo: riga scura e netta a fine anello
    ck = np.zeros((s, s), np.float32)
    for j in range(7):                                                                            # spacchi dal midollo e dal bordo
        th = R.uniform(0, 6.3); d = np.abs((a-th-.10*np.sin(9*c+j)*c+np.pi) % (2*np.pi)-np.pi)*c; L0, L1 = (0, R.uniform(.35, .75)) if j < 4 else (R.uniform(.5, .7), .95); f = np.clip(np.minimum((c-L0)/.12+(j < 4), (L1-c)/.2), 0, 1); ck = np.maximum(ck, np.clip(1-d/(.013*f+1e-4), 0, 1)*(f > 0))
    saw = np.sin((x*.94+y*.34+.05*y*y)*210+2*band(R, s, s, 60, 200))*.5*np.clip(band(R, s, s, 90, 300)+.4, 0, 1)
    heart = np.clip((.50-q)/.12, 0, 1); C = np.array([.86, .66, .40])*(1-heart[..., None])+np.array([.74, .49, .27])*heart[..., None]; ray = band(R, s, s, 2, 7)*.012
    C = C*(1-.40*late+.035*tone+.020*saw+ray+.03*band(R, s, s, 60, 300))[..., None]*np.stack([1+.03*late, 1-.05*late, 1-.16*late], -1); C = C*(1-.72*ck[..., None]); C *= (1-.35*np.exp(-(c/.018)**2))[..., None]
    b = np.clip((q-1.)/.012, 0, 1)[..., None]; lay = .5+.5*np.sin((q-1)*150+3*np.sin(a*11)+band(R, s, s, 10, 40)); B = np.array([.30, .20, .13])*(.65+.6*lay+.10*band(R, s, s, 4, 14))[..., None]; C = C*(1-b)+B*b; C *= (1-.45*np.exp(-((q-1.005)/.010)**2))[..., None]
    H = -.9*late+.35*saw-4*ck+(2.2*lay+1.5)*b[..., 0]; return np.clip(C, 0, 1), H


for k in range(2):
    C, H = end(k); X, Y = 2048+512*k, 3072; A[Y:Y+512, X:X+512] = C; h = H.reshape(512//K, K, 512//K, K).mean((1, 3)); gy, gx = np.gradient(h); n = np.stack([-gx*.55, gy*.55, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    N[Y//K:(Y+512)//K, X//K:(X+512)//K] = np.clip(n*127.5+127.5, 0, 255)
x, y, s = CELL; A[y:y+s, x:x+s] = (.90, .885, .855); N[y//K:(y+s)//K, x//K:(x+s)//K] = (128, 128, 255)
E = np.zeros((S//2, S//2, 3), np.float32); u = np.linspace(0, 1, s//2, dtype=np.float32)[None, :, None]; E[y//2:(y+s)//2, x//2:(x+s)//2] = np.array([.46, .095, .010])*(1-u)+np.array([1., .40, .065])*u  # da brace a fiamma lungo u
x, y = ROOM; b = np.linspace(1, 0, s//2, dtype=np.float32)[:, None, None]                        # luce delle stanze: in alto piena, in basso buio; a sinistra brace, a destra candela
E[y//2:(y+s)//2, x//2:(x+s)//2] = (np.array([1., .47, .11])*(1-u)+np.array([1., .74, .32])*u)*b**np.array([.8, 1.05, 1.5])
Image.fromarray((A*255+.5).astype(np.uint8)).save(f"{D}/hp_village_kit_albedo.png"); Image.fromarray(N).save(f"{D}/hp_village_kit_relief.png"); Image.fromarray((E*255+.5).astype(np.uint8)).save(f"{D}/hp_village_kit_glow.png")
