"""Mare del porto nuovo: fondale e cammino delle onde, calcolati una volta e salvati.

    python3 tools/blender/narrows_porto/mare.py

Legge la pianta esportata (porto_grigio.json) e scrive `porto_mare.bin` accanto: una griglia di
LATO x LATO caselle da un metro, quattro mezzi numeri (float16) per casella:

  R  tempo di arrivo dell'onda lunga dal largo (s)
  G  altezza dell'onda sul posto, per ogni metro che ha al largo
  B  quanto l'onda si rompe qui (0-1), da cui nasce la schiuma
  A  quota del fondale (m); sopra il mare e' spiaggia

L'onda rallenta dove l'acqua e' bassa: il tempo di arrivo e' la soluzione dell'equazione
dell'iconale (fast marching), quindi le creste girano da sole verso la spiaggia e aggirano gli
scogli. In piu' scrive `porto_sponde.bin`: per ogni quarto di metro, quanto dista la parete, lo
scoglio o il palo piu' vicino, da cui nascono i cerchi e il risucchio. L'altezza segue l'energia lungo i raggi, cala dove uno scoglio ripara dal largo e cresce
sul basso fondale, finche' supera 0,4
volte la profondita' e l'onda si rompe. Qui serve solo Python con numpy e scipy.
"""

import heapq
import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage

QUI = Path(__file__).resolve()
DATI = QUI.parents[3] / "src/levels/narrows_porto/data"
LATO = 256
ANGOLO = (-150.0, -150.0)  # x, z della prima casella
PERIODO = 5.5  # s, come `period` in harbour_sea.tres
VERSO = np.array([0.97, -0.24]) / math.hypot(0.97, 0.24)  # dove va l'onda: dal largo a est
G = 9.81
SPIAGGIA = (-2.0, 60.0, 0.0, 40.0)  # x0, x1, z0, z1: il piano di sabbia della pianta
FONDO_MAX = 9.0
ROTTURA = 0.4  # altezza (semiampiezza) su profondita' a cui l'onda si rompe
LATO_SPONDE, ANGOLO_SPONDE, METRI_SPONDE = 512, (-60.0, -70.0), 128.0
LONTANO = 8.0  # m, oltre non serve sapere quanto dista la sponda
RISALITA = 0.6  # semiampiezza sul bagnasciuga, per ogni metro al largo: risale 13 cm, 2-3 m di sabbia

RIMBALZO = 0.6  # quanto cresce l'onda contro un muro che la rimanda indietro (1 = tutta)
LARGO_RIMBALZO = 3.0  # m dal muro in cui l'aumento si spegne


def griglia():
    c = np.arange(LATO) + 0.5
    x, z = np.meshgrid(c + ANGOLO[0], c + ANGOLO[1])
    return x, z


def fondale(x, z):
    """Sabbia che scende piano dal bordo della spiaggia, con dossi larghi; piu' fonda alla banchina."""
    x0, x1, z0, z1 = SPIAGGIA
    d = np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(z0 - z, z - z1), 0))
    dossi = (
        np.sin(x * 0.21 + 1.3 * np.sin(z * 0.11)) * 0.5
        + np.sin(z * 0.17 - 0.8 * np.sin(x * 0.13) + 2.0) * 0.35
        + np.sin((x + z) * 0.43) * 0.15
    )
    giu = 0.055 * d + 0.0012 * d * d + 0.13 * np.maximum(-z, 0.0) * (d > 0)
    giu += dossi * 0.16 * np.clip(d / 6.0, 0, 1)
    return -np.clip(giu, 0.0, FONDO_MAX)


def muri(pezzi, mare, x, z):
    """Caselle occupate da roccia e muri che escono dall'acqua, spiaggia esclusa."""
    pieno = np.zeros_like(x, bool)
    for p in pezzi:
        if "scatola" not in p or p["nome"] == "spiaggia" or p.get("materiale") is None:
            continue
        x0, y0, z0, x1, y1, z1 = p["scatola"]
        if y0 < mare < y1 - 0.2:
            pieno |= (x > x0) & (x < x1) & (z > z0) & (z < z1)
    # lo sperone della torre e i due piedi dell'arco (pianta.py: la galleria e' in diagonale)
    pieno |= (x > -9.8) & (x < -0.2) & (z > -8.8) & (z < 0.8)
    asse = -16.5 + (-45.0 - z) / 17.0 * -8.5
    pieno |= (z > -62) & (z < -45) & (x > -33) & (x < -8) & (np.abs(x - asse) > 5.5)
    return pieno


def sponde(pieno, lato, angolo, metri, pali=()):
    """Distanza (m) da cio' che esce dall'acqua. `pieno(x, z)` dice dove c'e' roccia o muro,
    `pali` sono cerchi (x, z, raggio), piu' sottili di una casella."""
    fine = metri / lato / 2
    c = (np.arange(lato * 2) + 0.5) * fine
    x, z = np.meshgrid(c + angolo[0], c + angolo[1])
    dentro = pieno(x, z)
    d = np.maximum(ndimage.distance_transform_edt(~dentro) * fine - fine / 2, 0) if dentro.any() else x * 0 + LONTANO
    for px, pz, raggio in pali:
        d = np.minimum(d, np.maximum(np.hypot(x - px, z - pz) - raggio, 0))
    d = d.reshape(lato, 2, lato, 2).mean((1, 3))
    return np.minimum(d, LONTANO).astype("<f2").tobytes()


def velocita(prof):
    """Velocita' di fase (m/s) dell'onda di periodo PERIODO su ogni profondita'."""
    w = 2 * math.pi / PERIODO
    h = np.maximum(prof, 0.06)
    k = w * w / G / np.sqrt(np.tanh(w * w * h / G))
    for _ in range(12):
        t = np.tanh(k * h)
        k -= (G * k * t - w * w) / (G * t + G * k * h * (1 - t * t))
    n = 0.5 * (1 + 2 * k * h / np.sinh(np.minimum(2 * k * h, 50)))
    return w / k, n * w / k


def arrivo(c, pieno, x, z):
    """Fast marching da ovest e da sud. Restituisce i tempi e l'ordine in cui le caselle si fissano."""
    c0 = c[LATO // 2, 0]
    piano = (x * VERSO[0] + z * VERSO[1]) / c0
    t = np.full(c.shape, np.inf)
    fermo = pieno.copy()
    coda = []
    for j, i in [(j, 0) for j in range(LATO)] + [(LATO - 1, i) for i in range(LATO)]:
        if not pieno[j, i]:
            t[j, i] = piano[j, i]
            heapq.heappush(coda, (t[j, i], j, i))
    ordine = []
    while coda:
        v, j, i = heapq.heappop(coda)
        if fermo[j, i]:
            continue
        fermo[j, i] = True
        ordine.append((j, i))
        for b, a in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
            if not (0 <= b < LATO and 0 <= a < LATO) or fermo[b, a]:
                continue
            tx = min(t[b, a - 1] if a else np.inf, t[b, a + 1] if a < LATO - 1 else np.inf)
            tz = min(t[b - 1, a] if b else np.inf, t[b + 1, a] if b < LATO - 1 else np.inf)
            s = 1.0 / c[b, a]
            if abs(tx - tz) < s:
                nuovo = 0.5 * (tx + tz + math.sqrt(2 * s * s - (tx - tz) ** 2))
            else:
                nuovo = min(tx, tz) + s
            if nuovo < t[b, a]:
                t[b, a] = nuovo
                heapq.heappush(coda, (nuovo, b, a))
    return t, ordine


def energia(t, ordine, cg):
    """Flusso di energia lungo i raggi: chi arriva dopo lo riceve da chi e' arrivato prima."""
    e = np.zeros(t.shape)
    for j, i in ordine:
        lati = []
        for (b, a), (bb, aa) in (((j, i - 1), (j, i + 1)), ((j - 1, i), (j + 1, i))):
            u = t[b, a] if 0 <= b < LATO and 0 <= a < LATO else np.inf
            v = t[bb, aa] if 0 <= bb < LATO and 0 <= aa < LATO else np.inf
            qui, chi = (u, (b, a)) if u < v else (v, (bb, aa))
            if qui < t[j, i]:
                lati.append((t[j, i] - qui, chi))
        if i == 0 or j == LATO - 1 or not lati:
            e[j, i] = cg[LATO // 2, 0]
            continue
        e[j, i] = sum(p * e[chi] for p, chi in lati) / sum(p for p, _ in lati)
    # le onde vere arrivano da piu' direzioni: l'ombra dietro gli scogli si riempie un poco
    mare = np.isfinite(t).astype(float)
    return ndimage.gaussian_filter(e, 3.0) / np.maximum(ndimage.gaussian_filter(mare, 3.0), 1e-3)


def riparo(pieno):
    """Quanto mare aperto vede ogni casella dalla parte da cui viene l'onda (0-1)."""
    libero = np.zeros(pieno.shape)
    peso = 0.0
    base = math.atan2(-VERSO[1], -VERSO[0])
    for gradi in range(-60, 61, 10):
        w = math.cos(math.radians(gradi)) ** 2
        dx, dz = math.cos(base + math.radians(gradi)), math.sin(base + math.radians(gradi))
        chiuso = np.zeros(pieno.shape, bool)
        for passo in range(1, 90):
            a, b = round(dx * passo), round(dz * passo)
            spostato = np.zeros(pieno.shape, bool)
            spostato[max(-b, 0) : LATO - max(b, 0), max(-a, 0) : LATO - max(a, 0)] = pieno[
                max(b, 0) : LATO - max(-b, 0), max(a, 0) : LATO - max(-a, 0)
            ]
            chiuso |= spostato
        libero += w * ~chiuso
        peso += w
    return ndimage.gaussian_filter(libero / peso, 1.5)


def riempi(campo, buono):
    """Le caselle vuote prendono il valore della piu' vicina: la lettura sfumata non le mescola."""
    j, i = ndimage.distance_transform_edt(~buono, return_distances=False, return_indices=True)
    return campo[j, i]


def main():
    pianta = json.loads((DATI / "porto_grigio.json").read_text())
    mare = pianta["mare"]
    x, z = griglia()
    fondo = fondale(x, z)
    pieno = muri(pianta["pezzi"], mare, x, z)
    prof = mare - fondo
    c, cg = velocita(prof)
    t, ordine = arrivo(c, pieno, x, z)
    e = energia(t, ordine, cg) * (0.06 + 0.94 * riparo(pieno))
    alto = np.sqrt(np.maximum(e, 0) / np.maximum(cg, 0.3))
    buono = np.isfinite(t)
    # B si legge con il mare di una giornata serena (0,22 m al largo)
    spinta = 0.22 * alto / np.maximum(ROTTURA * np.maximum(prof, 0.0), 0.02)
    rotta = np.clip((spinta - 0.75) / 0.5, 0, 1) * np.clip(alto / 0.5, 0, 1)
    sponda = ndimage.distance_transform_edt(~pieno) < 1.6
    rotta = np.maximum(rotta, sponda * 0.55 * np.clip(alto, 0, 1))
    riva = RISALITA * np.sqrt(np.clip(e / cg[LATO // 2, 0], 0, 1))
    alto = np.where(prof < 0.8, np.maximum(np.minimum(alto, ROTTURA * np.maximum(prof, 0) / 0.22), riva), alto)
    # contro un muro l'onda che arriva e quella che torna si sommano: li' l'acqua sale e scende di piu'
    dal_muro = np.maximum(ndimage.distance_transform_edt(~pieno) - 1.0, 0.0)
    alto = alto * (1 + RIMBALZO * np.exp(-dal_muro / LARGO_RIMBALZO) * np.clip(prof / 0.5 - 0.4, 0, 1))
    dati = np.stack([riempi(np.where(buono, t, 0), buono), riempi(alto, buono), riempi(rotta, buono), fondo], -1)
    dati[..., 0] -= dati[..., 0].min()
    (DATI / "porto_mare.bin").write_bytes(dati.astype("<f2").tobytes())
    bordi = sponde(lambda a, b: muri(pianta["pezzi"], mare, a, b), LATO_SPONDE, ANGOLO_SPONDE, METRI_SPONDE)
    (DATI / "porto_sponde.bin").write_bytes(bordi)
    c0 = c[LATO // 2, 0]
    print(f"velocita al largo {c0:.3f} m/s, tempi 0-{dati[..., 0].max():.1f} s, altezza max {alto[buono].max():.2f}")
    return dati, pieno


if __name__ == "__main__":
    main()
