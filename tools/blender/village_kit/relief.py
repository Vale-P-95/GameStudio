"""Pietra e intonaco del villaggio: sedici pietre diverse, ognuna con facce scheggiate, spigoli rotti, crepe e venature proprie,
e un intonaco steso a frattazzo con crepe sottili. Colore e rilievo nascono dalla stessa forma, quindi combaciano.
Uso: python tools/blender/village_kit/relief.py <albedo di atlas.py> <hp_house_kit_relief.png> <cartella uscita>"""
import sys

import numpy as np
from PIL import Image
from scipy.interpolate import LinearNDInterpolator

A = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32)/255
N = np.asarray(Image.open(sys.argv[2]).convert("RGB")).astype(np.float32)/127.5-1
S, K = A.shape[0], A.shape[0]//N.shape[0]


def band(R, h, w, lo, hi, sx=1., sy=1.):
    """Rumore con lunghezze d'onda fra lo e hi pixel, deviazione 1, ripetibile ai bordi; sx e sy lo stirano."""
    f = np.hypot(np.fft.fftfreq(h)[:, None]*sy, np.fft.rfftfreq(w)[None]*sx)
    q = np.fft.irfft2(np.fft.rfft2(R.standard_normal((h, w)))*((f > 1/hi) & (f < 1/lo))/np.maximum(f, 1e-4), (h, w))
    return (q/q.std()).astype(np.float32)


def blur(a, r):
    f = np.exp(-2*(np.pi*r)**2*(np.fft.fftfreq(a.shape[0])[:, None]**2+np.fft.rfftfreq(a.shape[1])[None]**2))
    return np.fft.irfft2(np.fft.rfft2(a)*f, a.shape).astype(np.float32)


def cells(R, h, w, n):
    """Distanza dal bordo fra celle irregolari e indice della cella, ripetibili."""
    p = R.random((n, 2))*(h, w); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x += 9*band(R, h, w, 40, 200); y += 9*band(R, h, w, 40, 200)
    d = np.stack([np.hypot((y-a+h/2) % h-h/2, (x-b+w/2) % w-w/2) for a, b in p]); i = d.argmin(0); s = np.partition(d, 1, axis=0)
    return s[1]-s[0], i


def cracks(R, h, w, n, width, keep):
    """Crepe: bordi di celle grandi, tenuti solo dove un rumore largo lo permette, piu' sottili verso la fine."""
    e, _ = cells(R, h, w, n); m = np.clip((band(R, h, w, 120, 500)-keep)*1.6, 0, 1)
    return np.clip(1-e/(width*(.35+m)), 0, 1)*(m > .02)


def facets(R, s, n, amp, sx=1., clump=.5):
    """Superficie spezzata: punti di altezza casuale uniti da triangoli piani. I punti addensati danno schegge piccole accanto a facce grandi."""
    m = int(n*clump); c = R.random((3, 2)); p = np.vstack([R.random((n-m, 2)), (c[R.integers(0, 3, m)]+R.normal(0, .09, (m, 2))) % 1]); z = R.normal(0, amp, n)*np.r_[np.ones(n-m), np.full(m, .45)]
    p = np.vstack([p+(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); z = np.tile(z, 9); y, x = np.mgrid[0:s, 0:s].astype(np.float32)/s; w = .010*band(R, s, s, 90, 400)+.0012*band(R, s, s, 8, 40)
    return LinearNDInterpolator(p*(1, sx), z)(np.clip(y+w, -.9, 1.9), np.clip(x+w[::-1], -.9, 1.9)*sx).astype(np.float32)


def rock(k):
    R = np.random.default_rng(700+k); s = S//8; kind = k % 4
    H = facets(R, s, (16, 11, 26, 20)[kind], (.050, .060, .026, .045)[kind], (1, 1, .28, 1)[kind], (.5, .3, .1, .6)[kind])
    H += facets(R, s, (60, 34, 70, 90)[kind], (.008, .006, .007, .010)[kind], (1, 1, .3, 1)[kind], .7)
    cr = cracks(R, s, s, 6, 4., .75)*(kind != 1); H -= .012*cr; H += .0006*band(R, s, s, 3, 9)*np.clip(band(R, s, s, 60, 300), 0, 2)
    gy, gx = np.gradient(blur(H, .8)*s); cur = np.clip((blur(H, 1.2)-blur(H, 4.))/.0016, -1, 1)
    L = 1+np.clip((-gx-gy)*.20, -.15, .15)+.13*np.clip(cur, 0, 1)-.15*np.clip(-cur, 0, 1)-.36*cr+.028*band(R, s, s, 5, 60, .3, 2.2)+.05*band(R, s, s, 80, 400)
    C = np.ones((s, s, 3), np.float32)*L[..., None]; C *= 1+.016*band(R, s, s, 90, 500)[..., None]*np.array([1., .1, -1.2], np.float32)
    if kind == 1:                                                                                 # venature chiare di quarzo
        v = np.abs(band(R, s, s, 90, 420, .5, 1.3)); m = (np.clip(1-v/.045, 0, 1)*np.clip(band(R, s, s, 100, 400)+.3, 0, 1))[..., None]; C = C*(1-.4*m)+.4*m*np.array([1.14, 1.12, 1.06], np.float32)
    if k % 5 in (1, 3): m = np.clip((band(R, s, s, 14, 70)+.7*band(R, s, s, 120, 400)-1.9)*3, 0, 1)[..., None]; C = C*(1-.45*m)+.45*m*np.array([.98, .98, .78], np.float32)          # licheni
    if k % 6 == 2: m = np.clip(band(R, s, s, 60, 260, 1.6, .5)-.7, 0, 1)[..., None]*.25; C = C*(1-m)+m*np.array([.95, .72, .52], np.float32)     # ruggine
    return H*s*.55, C


def coat(h, w):
    R = np.random.default_rng(91); y, x = np.mgrid[0:h, 0:w].astype(np.float32); H = np.zeros((h, w), np.float32)
    for _ in range(70):                                                                           # passate di frattazzo ad arco
        cx, cy, r, t = R.uniform(0, w), R.uniform(0, h), R.uniform(90, 230), R.uniform(0, 6.28); dx, dy = (x-cx+w/2) % w-w/2, (y-cy+h/2) % h-h/2; d = np.hypot(dx, dy); q = np.abs((np.arctan2(dy, dx)-t+np.pi) % (2*np.pi)-np.pi)
        H += np.where(q < 1., np.exp(-((d-r)/26)**2)*np.cos(q*1.57)*R.uniform(-1, 1), 0)*2.2
    cr = np.maximum(cracks(R, h, w, 16, 1.9, .7), .6*cracks(R, h, w, 60, 1.4, 1.15)); H += .5*band(R, h, w, 60, 300)+.13*band(R, h, w, 3, 10)-1.6*cr
    L = 1-.36*cr+.035*np.clip(blur(H, 3)-blur(H, 14), -1, 1)+.02*band(R, h, w, 6, 40, .5)
    return H, L[..., None]


def carve(y0, x0, H, keep=.0):
    """Somma le pendenze di H (pixel dell'albedo) alla normale, a risoluzione ridotta."""
    h, w = H.shape[0]//K, H.shape[1]//K; H = H.reshape(h, K, w, K).mean((1, 3))/K; p = N[y0//K:y0//K+h, x0//K:x0//K+w]; gy, gx = np.gradient(H); z = np.maximum(p[..., 2], .2)
    a, b = p[..., 0]/z*keep-gx, p[..., 1]/z*keep+gy; k = 1/np.sqrt(a*a+b*b+1); p[..., 0], p[..., 1], p[..., 2] = a*k, b*k, k      # verde verso l'alto (OpenGL)


T = S//8
for k in range(16):
    y, x = 2*T+(k//8)*T, (k % 8)*T; H, C = rock(k); p = A[y:y+T, x:x+T]; m = p.mean((0, 1)); A[y:y+T, x:x+T] = np.clip(m*C/C.mean()*(1+.0*p), 0, 1); carve(y, x, H)
H, L = coat(2*T, 4*T); A[4*T:6*T, :4*T] = np.clip(A[4*T:6*T, :4*T]*L, 0, 1); carve(4*T, 0, H)
Image.fromarray((A*255+.5).astype(np.uint8)).save(sys.argv[3]+"/hp_village_kit_albedo.png"); Image.fromarray(np.clip((N+1)*127.5+.5, 0, 255).astype(np.uint8)).save(sys.argv[3]+"/hp_village_kit_relief.png")
