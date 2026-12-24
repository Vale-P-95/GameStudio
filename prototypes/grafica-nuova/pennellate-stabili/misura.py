"""PROTOTYPE - NOT FOR PRODUCTION

Misure e tavola di confronto dalle riprese di prova.gd.

Uso: python3 -I misura.py <cartella delle riprese>
La stabilita' si misura riproiettando ogni fotogramma sul precedente (posizione nel mondo
dalla distanza, occlusioni scartate) e confrontando il valore della pennellata.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

qui = os.path.dirname(os.path.abspath(__file__))
cartella = sys.argv[1]
dati = json.load(open(os.path.join(cartella, "dati.json")))
L, A = dati["misura"]


def leggi(variante, i):
    a = np.fromfile(os.path.join(cartella, "%s_%02d.rgbaf" % (variante, i)), np.float32)
    return a.reshape(A, L, 4)


def riproietta(i, j):
    """Per ogni pixel del fotogramma j: coordinate nel fotogramma i e distanza attesa."""
    ci, cj = dati["camere"][i], dati["camere"][j]
    d = leggi("nostre", j)[..., 1] * 1000.0
    x, y = np.meshgrid((np.arange(L) + 0.5) / L * 2 - 1, 1 - (np.arange(A) + 0.5) / A * 2)
    r = np.stack([x / cj["px"], y / cj["py"], -np.ones_like(x)], -1)
    r /= np.linalg.norm(r, axis=-1, keepdims=True)
    # Le righe di "base" sono gli assi della camera espressi nel mondo.
    mondo = np.array(cj["origine"]) + (r * d[..., None]) @ np.array(cj["base"])
    v = (mondo - np.array(ci["origine"])) @ np.array(ci["base"]).T
    z = np.maximum(-v[..., 2], 1e-3)
    u = (v[..., 0] * ci["px"] / z + 1) / 2 * L - 0.5
    w = (1 - v[..., 1] * ci["py"] / z) / 2 * A - 0.5
    return u, w, np.linalg.norm(v, axis=-1), d


def stabilita(variante, coppie):
    diffe, grezze, tenuti, totale = [], [], 0, 0
    for i, j in coppie:
        u, w, attesa, d = riproietta(i, j)
        prima, dopo = leggi(variante, i), leggi(variante, j)
        di = leggi("nostre", i)[..., 1] * 1000.0
        u0, w0 = np.floor(u).astype(int), np.floor(w).astype(int)
        fu, fw = u - u0, w - w0
        buono = (d > 14.0) & (u0 >= 0) & (u0 < L - 1) & (w0 >= 0) & (w0 < A - 1)
        u0, w0 = np.clip(u0, 0, L - 2), np.clip(w0, 0, A - 2)
        campione = 0
        for du, dw, peso in ((0, 0, (1 - fu) * (1 - fw)), (1, 0, fu * (1 - fw)),
                             (0, 1, (1 - fu) * fw), (1, 1, fu * fw)):
            buono &= np.abs(di[w0 + dw, u0 + du] - attesa) < 0.015 * attesa
            campione = campione + prima[w0 + dw, u0 + du, 0] * peso
        ora = dopo[..., 0]
        diffe.append(np.abs(ora - campione)[buono] * 2)
        grezze.append(np.abs(ora - prima[..., 0])[buono] * 2)
        tenuti += buono.sum()
        totale += (d > 14.0).sum()
    e, g = np.concatenate(diffe), np.concatenate(grezze)
    return {"media": e.mean(), "p95": np.percentile(e, 95), "oltre_025": (e > 0.25).mean() * 100,
            "senza_riproiezione": g.mean(), "ampiezza": np.abs(leggi(variante, 0)[..., 0] * 2 - 1)[
                leggi("nostre", 0)[..., 1] > 0.014].mean(), "tenuti": tenuti / totale * 100}


# 0,1 m e 0,08 gradi fra i due fotogrammi di ogni coppia.
coppie = [(0, 1), (1, 2), (2, 3), (3, 4), (5, 6), (7, 8), (9, 10)]
for variante in ("nostre", "schermo"):
    print(variante, {k: round(float(v), 4) for k, v in stabilita(variante, coppie).items()})

q = leggi("nostre", 0)
d = q[..., 1] * 1000.0
letture = np.round(q[..., 2] * 10 - 2).astype(int)
cielo, vicino = d <= 0, (d > 0) & (d <= 14.0)
lontano = d > 14.0
print("pixel %% cielo %.1f vicino %.1f lontano %.1f" % (cielo.mean() * 100, vicino.mean() * 100, lontano.mean() * 100))
print("letture del foglio sui lontani: media %.2f, distribuzione %s" % (
    letture[lontano].mean(), {int(k): round(float((letture[lontano] == k).mean()) * 100, 1) for k in np.unique(letture[lontano])}))
for k in ("draw_off", "draw_on", "primitive_off", "primitive_on", "ms_off", "ms_on", "ms_effetto"):
    print(k, dati.get(k))

for passo, indice in ((0, 0), (30, 9)):
    dist = leggi("nostre", indice)[..., 1] * 1000.0
    far = dist > 14.0
    a = np.asarray(Image.open(os.path.join(cartella, "prima_%02d.png" % passo)).convert("RGB"), float)
    b = np.asarray(Image.open(os.path.join(cartella, "dopo_%02d.png" % passo)).convert("RGB"), float)
    diff = np.abs(a - b).mean(-1)
    lum = lambda im: (im @ [0.299, 0.587, 0.114])
    # Contrasto locale: scarto tipico in riquadri di 16 pixel, solo sui lontani.
    def locale(im):
        t = lum(im)[: A // 16 * 16, : L // 16 * 16].reshape(A // 16, 16, L // 16, 16)
        return t.std((1, 3))
    m = far[: A // 16 * 16, : L // 16 * 16].reshape(A // 16, 16, L // 16, 16).all((1, 3))
    print("passo %d: differenza media %.2f/255, pixel cambiati >4 %.1f%%, medie %.1f -> %.1f, contrasto locale far %.2f -> %.2f" % (
        passo, diff.mean(), (diff > 4).mean() * 100, lum(a)[far].mean(), lum(b)[far].mean(),
        np.median(locale(a)[m]), np.median(locale(b)[m])))

# Tavola di confronto.
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except OSError:
    font = ImageFont.load_default()
W = 1600
tavola = Image.new("RGB", (W, 3600), (245, 240, 228))
penna = ImageDraw.Draw(tavola)
y = 0


def riga(titoli, immagini, alto):
    global y
    larga = (W - 8 * (len(immagini) - 1)) // len(immagini)
    for k, (t, im) in enumerate(zip(titoli, immagini)):
        x = k * (larga + 8)
        penna.text((x + 6, y + 6), t, fill=(60, 40, 30), font=font)
        tavola.paste(im.resize((larga, alto), Image.LANCZOS), (x, y + 36))
    y += alto + 44


def apri(n):
    return Image.open(os.path.join(cartella, n)).convert("RGB")


riga(["Prima", "Dopo: pennellate frattali ancorate"], [apri("prima_00.png"), apri("dopo_00.png")], 448)
for riquadro, nome in (((0, 190, 480, 490), "suolo e chiome, 2x"), ((520, 160, 1000, 460), "versante lontano, 2x")):
    riga(["Prima (%s)" % nome, "Dopo"], [apri("prima_00.png").crop(riquadro), apri("dopo_00.png").crop(riquadro)], 498)
riga(["Prima (versante lontano, 4x)", "Dopo"], [apri("prima_00.png").crop((640, 180, 880, 320)), apri("dopo_00.png").crop((640, 180, 880, 320))], 464)
riga(["Dopo 22 m di cammino: prima", "dopo"], [apri("prima_30.png"), apri("dopo_30.png")], 448)
r = (0, 280, 320, 480)
riga(["Cammino: fot. 0 (+0,1 m l'uno)", "fot. 1", "fot. 2", "fot. 3"], [apri("dopo_%02d.png" % i).crop(r) for i in range(4)], 248)
u, w, attesa, d1 = riproietta(0, 1)
mappe = []
for variante in ("nostre", "schermo"):
    prima, ora = leggi(variante, 0), leggi(variante, 1)
    iu, iw = np.clip(np.round(u).astype(int), 0, L - 1), np.clip(np.round(w).astype(int), 0, A - 1)
    buono = (d1 > 14) & (np.abs(leggi("nostre", 0)[iw, iu, 1] * 1000 - attesa) < 0.015 * attesa)
    e = np.where(buono, np.abs(ora[..., 0] - prima[iw, iu, 0]) * 2, 0)
    mappe.append(Image.fromarray(np.clip(e * 3 * 255, 0, 255).astype(np.uint8)).convert("RGB"))
riga(["Errore riproiettato x3 (pixel vicino): ancorate", "controllo: incollate allo schermo"], mappe, 448)
tavola.crop((0, 0, W, y)).save(os.path.join(qui, "confronto.jpg"), quality=90)
