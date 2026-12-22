"""Accessori delle versioni ricavate di leprecauno e fate, costruiti in Blender senza crediti: ognuno ha la sua sagoma.

  leprecauno_fiera      tenda a spicchi da fiera montata sulla botte, con monete che pendono dall'orlo
  leprecauno_cenciaio   cappello di paglia sfrangiato, sacco di stracci rattoppato, strisce di stoffa e pertica con l'uncino
  fata_uomo_autunno     corona di rametti ramificati con bacche e foglie d'acero
  fata_tonda_ninfea     fiore di ninfea aperto sulla foglia e due boccioli su steli curvi

Tutti i pezzi di una versione stanno in un solo oggetto con un solo atlante (colore, ORM, normale) dipinto qui. Le misure sono in altezze
della base, con lo stesso riferimento di `varianti_piccolo_popolo.py` (il file .json accanto alla forma); i punti di appoggio si cercano
con un raggio sulla mesh del corpo. L'oggetto si chiama <versione>_Accessori, con l'origine dove si attacca, e si anima da solo.

Uso: blender -b --python-exit-code 1 --python accessori_piccolo_popolo.py -- <versione> corpo.glb forma.glb.json uscita.glb [lato=2048] [finezza=1.0]
"""
import json
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter

arg = sys.argv[sys.argv.index("--") + 1 :]
VERSIONE, IN, RIF, OUT = arg[:4]
TX = int(arg[4]) if len(arg) > 4 else 2048
FINE = float(arg[5]) if len(arg) > 5 else 1.0
caso = np.random.default_rng(11)
rif = json.load(open(RIF, encoding="utf-8"))
ORI, H = np.array(rif["origine"]), rif["H"]


def hexa(s):
    return np.array([int(s[i : i + 2], 16) for i in (0, 2, 4)]) / 255


def passo(v, a, b):
    k = np.clip((v - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def mondo(P):
    """Da (x, altezza, avanti) in altezze della base ai metri di Blender (z in alto, davanti = -y)."""
    q = np.asarray(P, float) * H + ORI
    return np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(IN))
for vecchio in [o for o in bpy.data.objects if "_Accessori" in o.name]:        # si può rilanciare su un modello già completo
    bpy.data.objects.remove(vecchio)
    bpy.data.orphans_purge(do_recursive=True)
corpo = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
corpo.name = corpo.data.name = VERSIONE
albero = BVHTree.FromPolygons([corpo.matrix_world @ v.co for v in corpo.data.vertices], [p.vertices[:] for p in corpo.data.polygons])


def cade(x, z, da=3.0):
    """Altezza del corpo sotto il punto (x, z), venendo dall'alto."""
    colpo = albero.ray_cast(Vector(mondo([x, da, z])), Vector((0, 0, -1)))[0]
    return None if colpo is None else (colpo.z - ORI[1]) / H


def dietro(x, y):
    """Profondità della schiena (o dello zaino) nel punto (x, y), venendo da dietro."""
    colpo = albero.ray_cast(Vector(mondo([x, y, -3.0])), Vector((0, -1, 0)))[0]
    return None if colpo is None else (-colpo.y - ORI[2]) / H


# --- atlante: ogni materiale dipinge il suo riquadro (u0, v0, u1, v1) ---
colore, orm, alto = np.zeros((TX, TX, 3)), np.ones((TX, TX, 3)), np.zeros((TX, TX))
orm[..., 1], orm[..., 2] = 0.8, 0


def rumore(h, w, su, giro):
    n = gaussian_filter(caso.normal(size=(h, w)), (su * TX / 2048, giro * TX / 2048), mode="wrap")
    return n / (n.std() + 1e-9)


def dipingi(riquadro, fn):
    u0, v0, u1, v1 = (int(round(k * TX)) for k in riquadro)
    h, w = v1 - v0, u1 - u0
    v, u = np.meshgrid((np.arange(h) + 0.5) / h, (np.arange(w) + 0.5) / w, indexing="ij")
    c, r, m, a = fn(u, v, lambda su, giro: rumore(h, w, su, giro))
    colore[v0:v1, u0:u1], orm[v0:v1, u0:u1, 1], orm[v0:v1, u0:u1, 2], alto[v0:v1, u0:u1] = np.clip(c, 0, 1), r, m, a


# --- geometria: ogni pezzo è una griglia (n, m, 3) con le sue UV dentro un riquadro ---
vertici, facce, uv, conta = [], [], [], 0
pezzi, dentro_di = [], set()                                         # pezzo di ogni griglia; pezzi aperti che si vedono dall'interno


def griglia(P, riquadro, u=None, v=None, unito=False, interno=False):
    """P: (n, m, 3). u lungo m, v lungo n. `unito`: stesso pezzo della griglia prima; `interno`: le facce guardano il centro."""
    global conta
    pezzi.append(pezzi[-1] if unito else len(pezzi))
    if interno:
        dentro_di.add(pezzi[-1])
    n, m = P.shape[:2]
    v = np.linspace(0, 1, n) if v is None else v
    u = np.linspace(0, 1, m) if u is None else u
    bordo = 0.012
    U = riquadro[0] + (riquadro[2] - riquadro[0]) * (bordo + (1 - 2 * bordo) * u)
    V = riquadro[1] + (riquadro[3] - riquadro[1]) * (bordo + (1 - 2 * bordo) * v)
    vertici.append(mondo(P.reshape(-1, 3)))
    for i in range(n - 1):
        for j in range(m - 1):
            facce.append([conta + i * m + j, conta + i * m + j + 1, conta + (i + 1) * m + j + 1, conta + (i + 1) * m + j])
            uv.extend([(U[j], V[i]), (U[j + 1], V[i]), (U[j + 1], V[i + 1]), (U[j], V[i + 1])])
    conta += n * m


def q(n, minimo=3):
    return max(minimo, int(round(n * FINE)))


def tubo(punti, raggi, riquadro, anelli=24, lati=10):
    """Tubo lungo una curva; i raggi sono dati negli stessi punti. Ai capi si chiude."""
    punti, raggi = np.asarray(punti, float), np.asarray(raggi, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(punti, axis=0), axis=1))])
    s /= s[-1]
    t = np.linspace(0, 1, q(anelli, 4))
    C = CubicSpline(s, punti)(t) if len(punti) > 2 else punti[0] + (punti[1] - punti[0]) * t[:, None]
    R = np.interp(t, s, raggi)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    A = np.array([0.0, 0, 1]) if abs(T[0, 2]) < 0.9 else np.array([1.0, 0, 0])
    lista = []
    for k in range(len(t)):                                          # terna trasportata: niente torsioni
        A = A - T[k] * (A @ T[k])
        A /= np.linalg.norm(A)
        lista.append((A, np.cross(T[k], A)))
    th = np.linspace(0, 2 * np.pi, q(lati, 5) + 1)
    P = np.stack([C[k] + R[k] * (np.cos(th)[:, None] * lista[k][0] + np.sin(th)[:, None] * lista[k][1]) for k in range(len(t))])
    P = np.concatenate([np.repeat(C[:1, None], len(th), 1), P, np.repeat(C[-1:, None], len(th), 1)])
    griglia(P, riquadro, v=np.concatenate([[0], 0.01 + 0.98 * t, [1]]))
    return C


def giro(profilo, centro, riquadro, lati=48, forma=None, inclina=0.0, passi=None, interno=False):
    """Solido di rotazione: profilo (raggio, altezza) lungo v. `forma(th, v)` dà (scala del raggio, spostamento in alto)."""
    profilo = np.asarray(profilo, float)
    v = np.linspace(0, 1, passi or len(profilo))
    s = np.linspace(0, 1, len(profilo))
    r, y = np.interp(v, s, profilo[:, 0]), np.interp(v, s, profilo[:, 1])
    th = np.linspace(0, 2 * np.pi, q(lati, 8) + 1)
    V, TH = np.meshgrid(v, th, indexing="ij")
    k, su = forma(TH, V) if forma else (1.0, 0.0)
    R, Y = r[:, None] * k, y[:, None] + su
    P = np.stack([R * np.sin(TH), Y + 0 * TH, R * np.cos(TH)], -1)
    a = np.radians(inclina)
    P = np.stack([P[..., 0], P[..., 1] * np.cos(a) - P[..., 2] * np.sin(a), P[..., 1] * np.sin(a) + P[..., 2] * np.cos(a)], -1)
    P += np.asarray(centro)
    griglia(P, riquadro, interno=interno)
    return P


def lamina(S, spesso, riquadro):
    """Foglio con spessore: superficie S (n, m, 3), assottigliata ai bordi e chiusa dietro."""
    n, m = S.shape[:2]
    N = np.cross(np.gradient(S, axis=0), np.gradient(S, axis=1))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    a, b = np.linspace(0, 1, n)[:, None], np.linspace(0, 1, m)[None]
    e = (np.minimum(np.minimum(a, 1 - a) * (n - 1), np.minimum(b, 1 - b) * (m - 1))).clip(0, 1) * spesso / 2
    griglia(S + N * e[..., None], riquadro)
    griglia((S - N * e[..., None])[:, ::-1], riquadro, u=np.linspace(1, 0, m), unito=True)


def sfera(c, r, riquadro, lati=12, schiaccia=1.0):
    a = np.linspace(0, np.pi, q(lati, 6) // 2 + 2)
    giro(np.stack([r * np.sin(a), -r * schiaccia * np.cos(a)], 1), c, riquadro, lati)


def disco(c, r, spesso, riquadro, gira=0.0, lati=18):
    """Moneta appesa di taglio: disco verticale che guarda avanti, ruotato di `gira` radianti."""
    th = np.linspace(0, 2 * np.pi, q(lati, 8) + 1)
    righe = []
    for rr, zz in ((0, 1), (0.78, 1), (0.84, 0.75), (0.93, 1), (1, 0.6), (1, -0.6), (0.93, -1), (0.84, -0.75), (0.78, -1), (0, -1)):
        x, y, z = rr * r * np.sin(th), rr * r * np.cos(th), np.full_like(th, zz * spesso / 2)
        righe.append(np.stack([x * np.cos(gira) + z * np.sin(gira), y, -x * np.sin(gira) + z * np.cos(gira)], -1) + c)
    griglia(np.stack(righe), riquadro, v=np.linspace(0, 1, len(righe)))


# --- materiali dipinti ---
def legno(base):
    def fn(u, v, n):
        f, g, k = n(60, 2.0), n(50, 30), n(2.5, 1.2)
        c = hexa(base) * (1 + 0.17 * f + 0.10 * g + 0.04 * k)[..., None] * (1 - 0.42 * passo(-f, 0.9, 1.7))[..., None]
        return c, 0.84, 0.0, 0.5 * f
    return fn


def metallo(base, ruvido=0.42):
    def fn(u, v, n):
        g, k = n(24, 24), n(2.5, 2.5)
        return hexa(base) * (1 + 0.10 * g + 0.05 * k)[..., None], ruvido + 0.05 * g.clip(-1, 1), 0.85, 0.12 * k
    return fn


def tela(base, macchia="5A4634", trama=150):
    def fn(u, v, n):
        g, p, k = n(40, 40), n(14, 14), n(1.6, 1.6)
        t = np.sin(u * trama * 2 * np.pi) * np.sin(v * trama * 2 * np.pi)
        c = hexa(base) * (1 + 0.09 * g + 0.05 * p + 0.03 * k + 0.05 * t)[..., None]
        s = 0.35 * passo(g, 1.1, 2.2)[..., None]
        return c * (1 - s) + hexa(macchia) * s, 0.92, 0.0, 0.25 * t + 0.35 * p
    return fn


def baffi(R):
    """Baffi a manubrio: ciocche affusolate che partono sotto il naso, si aprono sulle guance e si arricciano in su."""

    def pelo(u, v, n):
        f, g, k = n(90, 1.6), n(60, 6), n(24, 24)
        c = hexa("8A5128") * (1 + 0.20 * f + 0.10 * g + 0.05 * k)[..., None]
        c = c * (1 - 0.38 * passo(-f, 0.7, 1.6))[..., None] * (0.72 + 0.28 * passo(v, 0.0, 0.22))[..., None]
        q_ = passo(v, 0.62, 1.0)[..., None]
        return c * (1 - q_) + c * [1.22, 1.16, 1.05] * q_, 0.62, 0.0, 0.9 * f + 0.4 * g

    dipingi(R, pelo)
    naso, baffo, guancia = (np.array(rif["segni"][k]) for k in ("naso", "baffo", "guancia"))

    def pelle(x, y):
        """Superficie del viso davanti al punto (x, y)."""
        colpo = albero.ray_cast(Vector(mondo([x, y, 1.0])), Vector((0, 1, 0)))[0]
        return -1.0 if colpo is None else (-colpo.y - ORI[2]) / H

    asse = np.array([[0.003, naso[1] - 0.012], [0.052, baffo[1] + 0.012], [0.108, baffo[1] - 0.004], [0.160, guancia[1] - 0.004], [0.200, guancia[1] + 0.022], [0.212, guancia[1] + 0.060], [0.190, guancia[1] + 0.082], [0.168, guancia[1] + 0.070]])
    s0 = np.array([0, 0.16, 0.36, 0.55, 0.70, 0.82, 0.92, 1.0])
    curva = CubicSpline(s0, asse)
    # (scarto in alto a metà ciocca, rialzo dal viso, grossezza, dove finisce)
    ciocche = [(-0.024, 0.000, 0.0165, 0.80), (0.018, 0.001, 0.0165, 0.90), (-0.003, 0.007, 0.0185, 1.0), (-0.014, 0.010, 0.0120, 0.93), (0.011, 0.011, 0.0115, 0.97), (-0.030, 0.004, 0.0100, 0.66), (0.026, 0.004, 0.0100, 0.74), (0.002, 0.016, 0.0085, 0.95), (0.040, 0.002, 0.0125, 0.60), (0.050, 0.000, 0.0085, 0.50)]
    for lato in (-1, 1):
        for i, (su, fuori, grosso, fine) in enumerate(ciocche):
            t = np.linspace(0, fine, 15)
            p = curva(t)
            tan = curva(t, 1)
            nor = np.stack([-tan[:, 1], tan[:, 0]], 1) / np.linalg.norm(tan, axis=1, keepdims=True)
            apre = np.sin(np.pi * np.clip(t / 0.62, 0, 1)) ** 0.8 * (t < 0.62)
            p = p + nor * (su * (0.35 + 0.65 * apre) * (1 - passo(t, 0.55, 0.85)))[:, None]
            zz = np.array([pelle(lato * min(a, 0.150), b) if t_ < 0.62 else np.nan for (a, b), t_ in zip(p, t)])
            zz = np.where(zz < 0.05, np.nan, zz)
            k = np.where(~np.isnan(zz))[0]
            fondo = np.interp(t, [0.5, 0.75, 1.0], [guancia[2] + 0.012, guancia[2] - 0.004, guancia[2] + 0.010])
            zz = np.where(t <= t[k[-1]], np.interp(t, t[k], zz[k]), fondo)
            zz = np.convolve(np.r_[zz[0], zz[0], zz, zz[-1], zz[-1]], [0.1, 0.2, 0.4, 0.2, 0.1], "valid")
            r = grosso * (0.55 + 0.45 * passo(t, 0, 0.20)) * (1 - 0.94 * passo(t / fine, 0.40, 1.0) ** 0.9)
            tubo(np.stack([lato * p[:, 0], p[:, 1], zz + fuori + 0.35 * grosso], 1), r, R, 44, 12)


def fiera():
    T, V, P, M, C = (0, 0.5, 1, 1), (0, 0.30, 1, 0.5), (0, 0, 0.2, 0.3), (0.2, 0, 0.5, 0.3), (0.5, 0, 0.6, 0.3)
    spicchi = 10

    def strisce(orlo):
        def fn(u, v, n):
            g, p, k = n(50, 50), n(16, 5), n(1.6, 1.6)
            s = (u * spicchi) % 1
            chiaro = ((u * spicchi).astype(int) % 2)[..., None]
            c = hexa("E8D9B4") * chiaro + hexa("B5532F") * (1 - chiaro)
            c = c * (1 + 0.08 * g + 0.06 * p + 0.03 * k)[..., None]
            cucito = np.exp(-(((s - 0.5) * 2) ** 2 - 1) ** 2 / 0.0012)
            c = c * (1 - 0.45 * cucito)[..., None]
            if orlo:                                                 # fascia d'oro lungo l'orlo e ombra sotto la giunta
                b = passo(v, 0.70, 0.74)[..., None]
                c = c * (1 - b) + hexa("C99A3C") * (1 + 0.10 * p)[..., None] * b
                c = c * (0.72 + 0.28 * passo(v, 0, 0.22))[..., None]
            else:
                c = c * (0.80 + 0.20 * passo(v, 0.02, 0.35))[..., None]
            return c, 0.88, 0.0, 0.5 * p - 1.4 * cucito
        return fn

    dipingi(T, strisce(False))
    dipingi(V, strisce(True))
    dipingi(P, legno("6B4326"))
    dipingi(M, metallo("C9953A", 0.36))
    dipingi(C, tela("8A6B42", trama=40))
    baffi((0.6, 0, 1, 0.3))
    zb = dietro(0, 0.62)
    zp = zb + 0.055                                                  # dentro la botte, vicino al fondo
    centro = np.array([0, cade(0, 0.02) + 0.045, zp + 0.10])
    r, cresce = 0.37, 0.145
    tubo([[0, 0.60, zp], [0, 0.9, zp + 0.012], [0, 1.12, zp + 0.05], centro + [0, cresce + 0.035, 0]], [0.013, 0.012, 0.011, 0.009], P, 26, 12)
    a = np.linspace(0, 1, q(22, 7))
    prof = np.stack([r * a, cresce * (1 - a**1.55) + 0.020 * np.exp(-((a / 0.12) ** 2))], 1)

    def telo(th, v):
        s = (th / (2 * np.pi) * spicchi) % 1
        arco = np.sin(np.pi * s)                                      # tra una stecca e l'altra la stoffa cede e rientra
        return 1 - 0.055 * arco * v**2, -0.022 * arco * v**1.5

    lati = spicchi * 8
    n_th = q(lati, spicchi * 4) // spicchi * spicchi
    sopra = giro(prof, centro, T, n_th / FINE, telo, 9)
    # interno, un filo più sotto, e balza a festoni
    giro(np.stack([prof[::-1, 0] * 0.992, prof[::-1, 1] - 0.006], 1), centro, T, n_th / FINE, lambda th, v: telo(th, 1 - v), 9, interno=True)
    orlo = sopra[-1]
    m = orlo.shape[0]
    s = (np.linspace(0, spicchi * 2, m)) % 1
    giu = 0.040 + 0.024 * np.sin(np.pi * s)
    nv = q(6, 3)
    righe = np.stack([orlo - np.stack([np.zeros(m), giu * k, np.zeros(m)], -1) + (orlo - centro) * [0.05, 0, 0.05] * np.sin(np.pi * k) for k in np.linspace(0, 1, nv)])
    lamina(righe, 0.006, V)
    sfera(centro + [0, cresce + 0.045, 0], 0.022, M, 16)
    for i in range(spicchi):
        k = int(round(i / spicchi * (m - 1)))
        p = orlo[k]
        tubo([centro + [0, cresce * 0.96, 0], (centro + p) / 2 + [0, cresce * 0.42, 0], p - [0, 0.002, 0]], [0.004] * 3, P, 12, 6)
        giuy = 0.050 + 0.020 * (i % 3)
        fine = p - [0, 0.036 + giuy, 0]
        tubo([p - [0, 0.03, 0], fine], [0.0022, 0.0022], C, 4, 5)
        disco(fine - [0, 0.019, 0], 0.021, 0.006, M, caso.uniform(-0.6, 0.6))


def cenciaio():
    PA, SA, TO, PE, FE, ST, CO = (0, 0.5, 0.5, 1), (0.5, 0.5, 1, 1), (0, 0.25, 0.25, 0.5), (0.25, 0.25, 0.4, 0.5), (0.4, 0.25, 0.5, 0.5), (0.5, 0.25, 1, 0.5), (0, 0, 0.25, 0.25)

    def paglia(u, v, n):
        giri, k, g = 34, n(1.4, 5), n(40, 40)
        t = (v * giri) % 1
        intreccio = np.sin(u * 170 * 2 * np.pi + (np.floor(v * giri) % 2) * np.pi)
        c = hexa("C49A4E") * (1 + 0.10 * k + 0.09 * g + 0.10 * intreccio)[..., None]
        c = c * (1 - 0.50 * np.exp(-((np.minimum(t, 1 - t) / 0.10) ** 2)))[..., None]
        bordo = passo(v, 0.90, 1.0)[..., None]
        fascia = (passo(v, 0.30, 0.31) * (1 - passo(v, 0.42, 0.43)))[..., None]
        c = c * (1 - 0.35 * bordo)
        c = c * (1 - fascia) + hexa("4C6272") * (1 + 0.10 * g + 0.06 * k)[..., None] * fascia
        return c, 0.88, 0.0, (0.6 * intreccio - 1.5 * np.exp(-((np.minimum(t, 1 - t) / 0.12) ** 2))) * (1 - fascia[..., 0])

    def sacco(u, v, n):
        c, r, m, a = tela("9A8157", "5E4B34", 120)(u, v, n)
        for (cu, cv, du, dv), t in zip(
            [(0.20, 0.52, 0.055, 0.10), (0.47, 0.36, 0.05, 0.08), (0.44, 0.63, 0.045, 0.075), (0.72, 0.50, 0.06, 0.095), (0.92, 0.38, 0.045, 0.08), (0.06, 0.34, 0.04, 0.07), (0.60, 0.66, 0.04, 0.06)],
            ["7A3B2C", "4C6272", "B08A3E", "6D7A4E"[:6], "7A3B2C", "4C6272", "8D5A6A"],
        ):
            t = "5B5566" if t == "6D7A4E" else t                      # niente verde addosso ai leprecauni
            x, y = np.abs(u - cu) / du, np.abs(v - cv) / dv
            d = np.maximum(x, y)
            k = (1 - passo(d, 0.97, 1.0))[..., None]
            punto = np.exp(-(((d - 0.88) / 0.03) ** 2)) * (np.sin(np.where(x > y, v / dv, u / du) * 26) > 0.1)
            c = c * (1 - k) + hexa(t) * (1 + 0.5 * (a / 3))[..., None] * k
            c = c * (1 - 0.55 * np.exp(-(((d - 1.0) / 0.035) ** 2)))[..., None]
            c = c * (1 - punto[..., None]) + hexa("E3D3AC") * punto[..., None]
            a = a + 0.9 * k[..., 0] + 0.8 * punto
        return c, r, m, a

    stoffe = ["7A3B2C", "4C6272", "B08A3E", "8D5A6A", "C9B68C"]

    def strisce(u, v, n):
        g, p, k = n(30, 30), n(20, 4), n(1.6, 1.6)
        i = (u * 5).astype(int).clip(0, 4)
        c = np.array([hexa(s) for s in stoffe])[i] * (1 + 0.10 * g + 0.10 * p + 0.04 * k)[..., None]
        t = np.abs((u * 5) % 1 - 0.5) * 2
        return c * (1 - 0.35 * passo(t, 0.82, 1))[..., None] * (1 - 0.35 * passo(v, 0.86, 1))[..., None], 0.93, 0.0, 0.6 * p

    dipingi(PA, paglia)
    dipingi(SA, sacco)
    dipingi(TO, tela("B99A63", "6B5232", 30))
    dipingi(PE, legno("5E4630"))
    dipingi(FE, metallo("6A625A", 0.55))
    dipingi(ST, strisce)
    dipingi(CO, tela("8A6B42", trama=30))
    # cappello: posa sulla cupola bassa del cappuccio
    zc, pende = 0.112, 7.0                                            # la falda segue la linea del cappuccio, appena calata sulla fronte
    rr = np.array([0, 0.055, 0.098, 0.116, 0.121, 0.128, 0.160, 0.214, 0.272])
    yy = np.array([0.064, 0.062, 0.052, 0.030, 0.012, 0.001, -0.003, -0.008, -0.010])
    s = np.linspace(0, 1, len(rr))
    v = np.linspace(0, 1, q(30, 9))
    prof = np.stack([CubicSpline(s, rr)(v), CubicSpline(s, yy)(v)], 1)

    def falda(th, v_):
        onda = 0.55 * np.sin(2 * th + 0.6) + 0.35 * np.sin(3 * th + 2.0) + 0.25 * np.sin(5 * th)
        fr = np.sin(th * 23) * np.sin(th * 14 + 1) + 0.6 * np.sin(th * 37 + 2)
        dietro_ = 0.24 * (0.5 - 0.5 * np.cos(th)) ** 2 * passo(v_, 0.50, 1.0)                   # dietro è più corta: c'è il sacco
        ovale = 0.16 * np.cos(th) ** 2 * (1 - passo(v_, 0.55, 1.0))                           # la cupola è ovale come la testa
        return 1 + ovale + 0.045 * onda * v_**3 + 0.030 * fr * passo(v_, 0.90, 1.0) - dietro_, 0.018 * onda * passo(v_, 0.45, 1.0) - 0.040 * np.sin(th) ** 2 * passo(v_, 0.55, 1.0) ** 1.5

    # quota: la falda scende finché tocca il cappuccio, la cupola ne avvolge la cima
    th, w = np.meshgrid(np.linspace(-1.9, 1.9, 60), np.linspace(0, 1, 40), indexing="ij")
    k, su = falda(th, w)
    r_, alto_ = np.interp(w, v, prof[:, 0]) * k, np.interp(w, v, prof[:, 1]) + su - 0.006
    a = np.radians(pende)
    X, Y, Z = r_ * np.sin(th), alto_ * np.cos(a) - r_ * np.cos(th) * np.sin(a), alto_ * np.sin(a) + r_ * np.cos(th) * np.cos(a) + zc
    sotto = np.array([(cade(i, j) or -1) - h for i, j, h in zip(X.ravel(), Z.ravel(), Y.ravel())])
    centro = [0, float(sotto.max()) + 0.002, zc]
    peggio = int(sotto.argmax())
    print("RESULT cappello: quota", round(centro[1], 3), "tocca in", X.ravel()[peggio].round(3), Z.ravel()[peggio].round(3))
    giro(prof, centro, PA, 96, falda, pende)
    giro(prof[::-1] - [0, 0.006], centro, PA, 96, lambda th, v_: falda(th, 1 - v_), pende, interno=True)
    # sacco sopra la gerla
    zb = dietro(0, 0.70)
    zs = zb + 0.105
    ys = cade(0, zs)
    v = np.linspace(0, 1, q(40, 13))
    quote = np.array([0, 0.03, 0.10, 0.24, 0.42, 0.58, 0.70, 0.78, 0.83, 0.88, 0.94, 1.0])
    base = np.stack([np.interp(v, quote, [0, 0.45, 0.80, 1.0, 1.0, 0.88, 0.62, 0.30, 0.20, 0.30, 0.47, 0.58]), np.interp(v, quote, [0, 0.0, 0.03, 0.13, 0.30, 0.46, 0.57, 0.63, 0.67, 0.72, 0.79, 0.84])], 1)
    base[1:-1] = (base[:-2] + 2 * base[1:-1] + base[2:]) / 4

    def gonfio(th, v_):
        k = 1 + 0.06 * np.sin(3 * th + 1) * np.sin(np.pi * v_) + 0.05 * np.sin(5 * th + 7 * v_) + 0.03 * np.sin(9 * th - 11 * v_)
        k = k * (1 - 0.13 * np.exp(-(((v_ - 0.34) / 0.035) ** 2)))    # la corda stringe la stoffa
        ciuffo = passo(v_, 0.62, 0.95)
        return k * (1 + ciuffo * (0.16 * np.sin(8 * th) + 0.10 * np.sin(13 * th + 1))), 0.035 * passo(v_, 0.86, 1.0) * np.sin(5 * th + 1)

    P = giro(base, [0, 0, 0], SA, 72, gonfio)
    vertici.pop()
    piega_ = 0.10 * passo(P[..., 1], 0.35, 0.9)                      # il ciuffo pende da un lato
    P = P * [0.225, 0.46, 0.135] + [0, ys - 0.045, zs] + np.stack([piega_, 0 * piega_, -0.35 * piega_], -1)
    P = np.roll(P[:, :-1], P.shape[1] // 2, 1)
    P = np.concatenate([P, P[:, :1]], 1)                              # la giunta della texture va dietro
    vertici.append(mondo(P.reshape(-1, 3)))
    alti = int(0.80 * (len(v) - 1))
    dentro = P[alti:][::-1] + (P[alti:][::-1].mean(1, keepdims=True) - P[alti:][::-1]) * 0.06
    griglia(dentro, (SA[0], SA[1] + 0.02, SA[2], SA[1] + 0.10), interno=True)
    for quota in (0.34, 0.815, 0.845):
        i = int(round(quota * (P.shape[0] - 1)))
        L = P[i, :-1][:: max(1, int(3 * FINE))]
        L = np.concatenate([L, L[:1]])
        tubo(L, [0.0065] * len(L), CO, 60, 7)
    # strisce di stoffa che pendono dai lati della gerla
    for i in range(9):
        lato = -1 if i % 2 else 1
        x0, z0 = lato * (0.150 + 0.012 * (i % 3)), zs - 0.075 + 0.020 * i
        lungo, largo = 0.20 + 0.05 * (i % 4), 0.030 + 0.006 * (i % 3)
        t, b = np.linspace(0, 1, q(14, 5))[:, None], np.linspace(-1, 1, q(5, 3))[None]
        S = np.stack(
            [
                x0 + lato * (0.028 * np.sin(np.pi * t.clip(0, 0.5) * 2 / 2) + 0.012 * np.sin(5 * t + i)) + 0 * b,
                ys + 0.045 - lungo * t + 0.010 * b * t * (1 if i % 3 else -1),
                z0 + largo / 2 * b * (1 - 0.35 * t) + 0.012 * np.sin(4 * t + 2 * i),
            ],
            -1,
        )
        k = (i * 2) % 5
        lamina(S, 0.005, (ST[0] + (ST[2] - ST[0]) * k / 5, ST[1], ST[0] + (ST[2] - ST[0]) * (k + 1) / 5, ST[3]))
    # pertica con l'uncino, infilata nella gerla
    piede, testa = np.array([-0.075, 0.42, zb + 0.09]), np.array([-0.285, 1.20, zb + 0.02])
    tubo([piede, piede * 0.6 + testa * 0.4 + [0.010, 0, 0.006], piede * 0.25 + testa * 0.75 - [0.008, 0, 0.004], testa], [0.0105, 0.0100, 0.0095, 0.0085], PE, 30, 10)
    tubo([testa - [-0.012, 0.045, 0], testa + [-0.006, 0.030, 0], testa + [-0.050, 0.062, 0], testa + [-0.098, 0.034, 0], testa + [-0.094, -0.018, 0]], [0.0125, 0.0085, 0.0075, 0.0060, 0.0016], FE, 28, 9)
    for d in (0.045, 0.058, 0.071):
        c = testa - (testa - piede) / np.linalg.norm(testa - piede) * d
        sfera(c, 0.0145, TO, 12, 0.45)


def acero(centro, asse, su, lungo, riquadro, piega=0.35):
    """Foglia d'acero a cinque punte: griglia polare curva attorno al picciolo."""
    asse, su = np.asarray(asse, float), np.asarray(su, float)
    asse /= np.linalg.norm(asse)
    su = su - asse * (su @ asse)
    su /= np.linalg.norm(su)
    lato = np.cross(asse, su)
    m, n = q(90, 40), q(6, 3)
    th = np.linspace(-np.pi, np.pi, m + 1)
    r = 0.36 + 0.0 * th
    for dove, alta, stretta in ((0, 1.0, 0.31), (0.92, 0.90, 0.28), (-0.92, 0.90, 0.28), (1.85, 0.60, 0.28), (-1.85, 0.60, 0.28)):
        d = np.abs(th - dove)
        r = np.maximum(r, alta * (1 - (d / (stretta * 2.1)).clip(0, 1)) ** 0.75)
        for f in (-1, 1):                                            # dentini ai lati di ogni punta
            r = np.maximum(r, alta * 0.76 * (1 - (np.abs(th - dove - f * stretta * 0.85) / 0.17).clip(0, 1)))
    t = np.linspace(0, 1, n)[:, None]
    a, b = t * r * np.cos(th) * lungo, t * r * np.sin(th) * lungo
    c = -piega * (a**2 + 1.6 * b**2) / lungo + 0.05 * lungo * np.abs(np.sin(2.5 * th)) * t**2
    S = np.asarray(centro) + a[..., None] * asse + b[..., None] * lato + c[..., None] * su
    # UV: la foglia vista dall'alto dentro il riquadro
    N = su * 0.004
    for segno in (1, -1):
        global conta
        P = S + N * segno * (1 - t**4)[..., None] / 2
        pezzi.append(pezzi[-1] if segno < 0 else len(pezzi))
        vertici.append(mondo(P.reshape(-1, 3)))
        U = riquadro[0] + (riquadro[2] - riquadro[0]) * (0.5 + 0.48 * b / lungo)
        V = riquadro[1] + (riquadro[3] - riquadro[1]) * (0.40 + 0.56 * a / lungo)
        k = m + 1
        for i in range(n - 1):
            for j in range(m):
                f = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                facce.append([conta + x * k + y for x, y in f])
                uv.extend([(U[x, y], V[x, y]) for x, y in f])
        conta += n * k


def autunno():
    LE, FA, FB, BA = (0, 0, 0.3, 1), (0.3, 0.5, 0.8, 1), (0.3, 0, 0.8, 0.5), (0.8, 0, 1, 0.3)

    def foglia(dentro, fuori):
        def fn(u, v, n):
            x, y = (u - 0.5) / 0.48, (v - 0.40) / 0.56
            th, r = np.arctan2(x, y), np.hypot(x, y)
            g, k = n(26, 26), n(1.8, 1.8)
            vena = np.zeros_like(u)
            for d in (0, 0.95, -0.95, 1.95, -1.95):
                lon = r * np.cos(th - d)
                tra = np.abs(r * np.sin(th - d))
                vena = np.maximum(vena, np.exp(-((tra / (0.016 * (1.2 - lon.clip(0, 1)))) ** 2)) * (lon > 0))
                rami = np.abs(((lon - tra * 0.9) * 7) % 1 - 0.5) * 2
                vena = np.maximum(vena, 0.55 * passo(rami, 0.86, 1.0) * (np.abs(th - d) < 0.42) * (lon > 0.12))
            q_ = passo(r + 0.10 * g, 0.15, 0.95)[..., None]
            c = (hexa(dentro) * (1 - q_) + hexa(fuori) * q_) * (1 + 0.08 * g + 0.04 * k)[..., None]
            c = c * (1 - 0.40 * vena)[..., None]
            return c, 0.72, 0.0, 1.6 * vena + 0.2 * g
        return fn

    def bacca(u, v, n):
        g = n(20, 20)
        c = hexa("B3231C") * (1 + 0.10 * g)[..., None]
        punta = passo(v, 0.88, 0.94)[..., None]
        return c * (1 - punta) + hexa("2E1A14") * punta, 0.28, 0.0, 0 * u

    dipingi(LE, legno("6A4A30"))
    dipingi(FA, foglia("E0902A", "B8321E"))
    dipingi(FB, foglia("EBB53A", "D9701F"))
    dipingi(BA, bacca)
    for lato in (-1, 1):
        s = np.array([lato, 1, 1])
        x0, z0 = 0.040, 0.030
        y0 = max((cade(lato * x0 * k, z0) or 0) for k in (0.7, 1.0, 1.3)) - 0.045
        tronco = np.array([[x0, y0 - 0.02, z0], [0.075, y0 + 0.060, 0.022], [0.128, y0 + 0.118, 0.000], [0.150, y0 + 0.190, -0.012], [0.135, y0 + 0.262, -0.004]])
        C = tubo(tronco * s, [0.0125, 0.0105, 0.0085, 0.0062, 0.0022], LE, 34, 10)
        rami = [(0.30, [0.030, 0.080, 0.040], 0.0062), (0.48, [0.085, 0.040, -0.018], 0.0062), (0.63, [-0.050, 0.085, 0.018], 0.0050), (0.80, [0.060, 0.045, 0.012], 0.0042)]
        for i, (t, d, r) in enumerate(rami):
            p = C[int(t * (len(C) - 1))]
            d = np.array(d) * s
            fine = p + d
            tubo([p, p + d * 0.5 + np.array([0.012 * s[0], -0.006, 0]), fine], [r, r * 0.75, 0.0018], LE, 14, 7)
            if i in (0, 2):                                           # bacche a gruppi di tre
                for k in range(3):
                    b = p + d * (0.55 + 0.16 * k) + np.array([0.008 * np.cos(2.1 * k) * s[0], -0.007, 0.008 * np.sin(2.1 * k) + 0.002])
                    sfera(b, 0.0095, BA, 12)
            else:
                acero(fine - d * 0.1, d + np.array([0, -0.02, 0]), [0.1 * lato, 0.5, 0.85], 0.088 - 0.007 * i, FA if (i + (lato > 0)) % 2 else FB)
        acero(C[-1] - [0, 0.008, 0], [-0.3 * lato, 0.9, 0.1], [0.2 * lato, 0.1, 1], 0.088, FB if lato > 0 else FA)
        acero(C[int(0.2 * len(C))], [0.9 * lato, 0.1, 0.5], [0, 0.45, 0.9], 0.090, FB if lato < 0 else FA)


def petalo(centro, giro_, apre, lungo, largo, riquadro, curva=0.55):
    """Petalo a barchetta: `apre` gradi dalla verticale, `giro_` attorno al fiore."""
    t, b = np.linspace(0, 1, q(12, 6))[:, None], np.linspace(-1, 1, q(8, 4))[None]
    w = largo * (np.sin(np.pi * (0.06 + 0.94 * t) ** 0.80)).clip(0.03) ** 0.75
    x = w * b / 2
    fondo = 0.32 * w * b**2                                          # i bordi si alzano: petalo concavo
    ang = np.radians(apre) * (1 - curva * t * 0.6)
    su, via = lungo * t * np.cos(ang) + fondo * np.sin(ang), lungo * t * np.sin(ang) - fondo * np.cos(ang)
    via = via + 0.012
    a = giro_
    S = np.stack([x * np.cos(a) + via * np.sin(a), su + 0 * b, -x * np.sin(a) + via * np.cos(a)], -1) + np.asarray(centro)
    lamina(S, 0.0045, riquadro)


def ninfea():
    PE, ST, OR, BO = (0, 0, 0.5, 1), (0.5, 0, 0.65, 1), (0.65, 0, 0.8, 0.5), (0.8, 0, 1, 1)

    def pet(u, v, n):
        p, g = n(60, 3), n(30, 30)
        q_ = passo(v, 0.0, 0.75)[..., None]
        c = hexa("D4708C") * (1 - q_) + hexa("F6E3E2") * q_
        punta = passo(v, 0.86, 1.0)[..., None]
        c = c * (1 - 0.35 * punta) + hexa("D98CA0") * 0.35 * punta
        vena = passo(np.abs(((u - 0.5) * (1 + 0.6 * (1 - v)) * 16) % 1 - 0.5) * 2, 0.80, 1.0) * (1 - v) ** 0.5
        c = c * (1 + 0.04 * p + 0.03 * g)[..., None] * (1 - 0.14 * vena)[..., None]
        bordo = passo(np.abs(u - 0.5) * 2, 0.90, 1.0)[..., None]
        return c * (1 - 0.22 * bordo), 0.55, 0.0, 0.5 * p - 0.7 * vena

    def stelo(u, v, n):
        f, g = n(70, 3), n(30, 30)
        c = hexa("6F7E45") * (1 + 0.10 * f + 0.08 * g)[..., None]
        q_ = passo(v, 0.55, 1.0)[..., None]
        return c * (1 - q_) + hexa("8E5F4C") * (1 + 0.08 * f)[..., None] * q_, 0.62, 0.0, 0.5 * f

    def oro(u, v, n):
        g, k = n(16, 16), n(2, 2)
        q_ = passo(v, 0.3, 1.0)[..., None]
        return (hexa("C8811F") * (1 - q_) + hexa("F4C94A") * q_) * (1 + 0.08 * g + 0.05 * k)[..., None], 0.7, 0.0, 0.5 * k

    def bocciolo(u, v, n):
        p, g = n(60, 3), n(30, 30)
        t = (u * 5 + 0.12 * np.sin(v * 5)) % 1
        q_ = passo(v, 0.15, 0.85)[..., None]
        c = (hexa("7C8A4C") * (1 - q_) + hexa("E59BAE") * q_) * (1 + 0.05 * p + 0.04 * g)[..., None]
        riga = np.exp(-((np.minimum(t, 1 - t) / 0.05) ** 2))
        return c * (1 - 0.45 * riga)[..., None], 0.55, 0.0, 0.4 * p - 1.6 * riga

    dipingi(PE, pet)
    dipingi(ST, stelo)
    dipingi(OR, oro)
    dipingi(BO, bocciolo)
    z0 = 0.045
    y0 = cade(0.0, z0)
    c = np.array([0, y0 - 0.006, z0])
    for quanti, apre, lungo, largo, sfasa in ((9, 80, 0.165, 0.078, 0.0), (9, 58, 0.152, 0.072, 0.35), (8, 36, 0.130, 0.062, 0.1), (6, 17, 0.100, 0.048, 0.4)):
        for i in range(quanti):
            k = caso.uniform(-1, 1)
            petalo(c + [0, 0.004, 0], sfasa + 2 * np.pi * i / quanti + 0.05 * k, apre + 3 * k, lungo * (1 + 0.04 * k), largo, PE)
    sfera(c + [0, 0.022, 0], 0.026, OR, 18, 0.7)
    for i in range(q(34, 12)):
        a, d = i * 2.39996, 0.030 * np.sqrt((i + 0.5) / q(34, 12))
        p = c + np.array([d * np.sin(a), 0.030, d * np.cos(a)])
        fine = p + np.array([0.35 * d * np.sin(a), 0.034 - 0.25 * d, 0.35 * d * np.cos(a)])
        tubo([p, (p + fine) / 2 + [0, 0.002, 0], fine], [0.0024, 0.0020, 0.0034], OR, 5, 6)
    for lato in (-1, 1):
        s = np.array([lato, 1, 1])
        ax, az = 0.085, 0.020
        ya = cade(lato * ax, az) - 0.012
        fine = np.array([0.300, ya + 0.120, 0.075])
        L = np.array([[ax, ya, az], [0.125, ya + 0.120, 0.028], [0.205, ya + 0.200, 0.045], [0.278, ya + 0.182, 0.066], fine])
        tubo(L * s, [0.0075, 0.0062, 0.0052, 0.0046, 0.0050], ST, 34, 9)
        a = np.linspace(0, 1, q(18, 7))
        prof = np.stack([0.031 * np.sin(np.pi * a**0.72) ** 0.85, 0.006 - 0.092 * a], 1)
        prof[0, 0] = prof[-1, 0] = 0
        giro(prof, fine * s, BO, 20, lambda th, v: (1 + 0.05 * np.cos(5 * th + 0.6 * v), 0.0), -6)
        for i in range(4):                                           # sepali verdi che abbracciano il bocciolo
            t, b = np.linspace(0, 1, q(8, 4))[:, None], np.linspace(-1, 1, q(5, 3))[None]
            g = 2 * np.pi * i / 4 + 0.4
            rr = 0.0335 * np.sin(np.pi * (0.75 * t.clip(0.02)) ** 0.72) ** 0.85 + 0.0025
            av = g + 0.62 * b * (1 - t**2)
            S = np.stack([rr * np.sin(av), 0.007 - 0.062 * t + 0 * b, rr * np.cos(av)], -1) + fine * s
            lamina(S, 0.0035, (ST[0], 0, ST[2], 0.45))


{"leprecauno_fiera": fiera, "leprecauno_cenciaio": cenciaio, "fata_uomo_autunno": autunno, "fata_tonda_ninfea": ninfea}[VERSIONE]()

# --- oggetto, normali e materiale ---
V = np.concatenate(vertici)
perno = {"leprecauno_fiera": [0, 0.62, -0.20], "leprecauno_cenciaio": [0, 0.62, -0.15], "fata_uomo_autunno": [0, 0.88, 0.03], "fata_tonda_ninfea": [0, 0.90, 0.04]}[VERSIONE]
perno = mondo(np.array(perno))
me = bpy.data.meshes.new(f"{VERSIONE}_Accessori")
me.from_pydata((V - perno).tolist(), [], facce)
strato = me.uv_layers.new(name="UVMap")
strato.data.foreach_set("uv", np.array(uv, np.float32).ravel())
bm = bmesh.new()
bm.from_mesh(me)
segno = bm.verts.layers.int.new("pezzo")
di = np.concatenate([np.full(len(v), k) for v, k in zip(vertici, pezzi)])
for v, k in zip(bm.verts, di):
    v[segno] = int(k)
for k in range(max(pezzi) + 1):                                      # si salda solo dentro ogni pezzo: due pezzi che si toccano restano separati
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v[segno] == k], dist=2e-5 * H)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6 * H)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
gruppi = {}
for f in bm.faces:
    gruppi.setdefault(f.verts[0][segno], []).append(f)
for k, ff in gruppi.items():                                         # verso delle facce: fuori, o dentro per fodere e sottofalde
    centro = sum((f.calc_center_median() for f in ff), Vector()) / len(ff)
    if any(e.is_boundary for f in ff for e in f.edges):
        centro.z -= 0.10 * H                                         # calotte aperte: il centro sta sotto
    volume = sum(f.calc_area() * f.normal.dot(f.calc_center_median() - centro) for f in ff)
    if (volume > 0) == (k in dentro_di):
        bmesh.ops.reverse_faces(bm, faces=ff)
bm.verts.layers.int.remove(segno)
bmesh.ops.triangulate(bm, faces=bm.faces)
for f in bm.faces:
    f.smooth = True
bm.to_mesh(me)
bm.free()
rilievo = gaussian_filter(alto, 0.9 * TX / 2048)
dy, dx = np.gradient(rilievo)
forza = 1.1 * 2048 / TX
n = np.stack([-dx * forza, -dy * forza, np.ones_like(dx)], -1)
n = n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5
mat = bpy.data.materials.new(f"M_{VERSIONE}_Accessori")
mat.use_nodes = True
nt = mat.node_tree
pr = nt.nodes["Principled BSDF"]


def immagine(nome, a, dati):
    im = bpy.data.images.new(nome, TX, TX)
    im.colorspace_settings.name = "Non-Color" if dati else "sRGB"
    im.pixels.foreach_set(np.dstack([a.clip(0, 1), np.ones((TX, TX))]).astype(np.float32).ravel())
    im.pack()
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = im
    return t.outputs["Color"]


nt.links.new(immagine(f"T_{VERSIONE}_Accessori_BC", colore, False), pr.inputs["Base Color"])
s = nt.nodes.new("ShaderNodeSeparateColor")
nt.links.new(immagine(f"T_{VERSIONE}_Accessori_ORM", orm, True), s.inputs[0])
nt.links.new(s.outputs["Green"], pr.inputs["Roughness"])
nt.links.new(s.outputs["Blue"], pr.inputs["Metallic"])
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(immagine(f"T_{VERSIONE}_Accessori_N", n, True), nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], pr.inputs["Normal"])
me.materials.append(mat)
o = bpy.data.objects.new(me.name, me)
bpy.context.scene.collection.objects.link(o)
o.location = Vector(perno)
bpy.context.view_layer.update()
mw = o.matrix_world.copy()
o.parent = corpo
o.matrix_parent_inverse = corpo.matrix_world.inverted()
o.matrix_world = mw
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_yup=True, export_image_format="AUTO", export_tangents=True)
print("RESULT accessori", VERSIONE, "triangoli", len(me.polygons))
