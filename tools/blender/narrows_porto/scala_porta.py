"""La scala della porta finita: soglia, due rampe, pianerottolo del sale e muri ai lati.

    python3 scala_porta.py USCITA.glb

Le misure vengono da `pianta.py`: se la pianta cambia, si rilancia e la scala si rifà.
Ogni gradino è di due o tre blocchi, consumati al centro dove passano da secoli i portatori di sale; il muschio resta
negli angoli contro i muri, dove nessuno mette il piede. Il grigio sotto resta disegnato: i piani gli stanno sopra di
0,5-1,6 cm e i muri sporgono di 1-4 cm.
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import pianta  # noqa: E402
from pezzi_veri import MUSCHIO, Cantiere, blocco, corsi, cuscino, lastricato, muro, onda, scatola, tinta_pietra  # noqa: E402

RAMPE = [pianta.SCALE["Porta, prima rampa"], pianta.SCALE["Porta, seconda rampa"]]
PX0, PX1, PY0, PY1, SALE = pianta.PIANEROTTOLI["Pianerottolo del sale"]
SOGLIA = pianta.PIANI["Soglia della porta"]
CIMA = pianta.PIANI["Testa della scala"][4]
FINE = pianta.PIANI["Testa della scala"][2]  # dove la scala arriva alla terrazza
CENTRO = RAMPE[0][0]
X0, X1 = PX0, PX1  # il passaggio, da muro a muro
INIZIO = RAMPE[0][1]

# muri accanto alla scala: in pianta.py sono scatole scritte dentro `costruisci`, qui le stesse misure
SPESSO = 0.5
OVEST_BASSO = PY0  # il muro ovest basso finisce qui, poi c'è la soglia del sale
OVEST_ALTO = 17.0  # e qui ricomincia quello alto
ALTO_BASSO, ALTO = SALE + 1.0, CIMA + 1.0
GRADONI = pianta.muro_scala_est()  # il muro est scende con i gradini: (y0, y1, cima)
VICOLO = 1.0  # quanto la faccia esterna del muro est scende sotto il gradino vicino
ROCCIA = 18.0  # da qui in poi la faccia est è interrata fino alla terrazza

SOPRA = 0.016  # quanto il piano finito sta sopra il grigio
CONSUMO = 0.007  # quanto se n'è andato al centro
NASO = 0.036  # quanto il gradino sporge dall'alzata grigia
FUORI = 0.026  # quanto la faccia media dei muri sporge dal grigio
MALTA = np.array([0.33, 0.30, 0.25])


def passaggio(x):
    """1 dove si cammina, 0 contro i muri."""
    return np.exp(-((np.asarray(x) - CENTRO) / 0.78) ** 2)


def piede(y):
    """La linea degli angoli interni dei gradini: sotto, il muro non si vede."""
    z = np.full(np.shape(y), RAMPE[0][2], float)
    for _, y0, z0, _, _, n, alto, pedata in RAMPE:
        z = np.where(np.asarray(y) >= y0, z0 + np.clip((np.asarray(y) - y0) / (n * pedata), 0, 1) * alto, z)
    return z


def ritocca(can, da, tingi=None, visto=None):
    """Ripassa i pezzi aggiunti dal numero `da`: `tingi(punti, colori)` li tinge, `visto(punti)` dice quali punti si vedono."""
    for i in range(da, len(can.parti["pietra"])):
        p, f, uv, c, liscio = can.parti["pietra"][i]
        if not liscio:  # la malta, piana, resta com'è
            continue
        if visto is not None:
            tieni = visto(p)[f].any(1)
            if not tieni.any():
                tieni[:1] = True
            f, uv = f[tieni], uv[tieni]
            usati, g = np.unique(f, return_inverse=True)
            p, c, f = p[usati], c[usati], g.reshape(f.shape)
        if tingi is not None:
            c = tingi(p, c)
        can.parti["pietra"][i] = (p, f, uv, c, liscio)


def inverdisci(c, quanto):
    return c * (1 - quanto[:, None]) + MUSCHIO * 1.3 * quanto[:, None]


# ---------------------------------------------------------------- gradini

def alzata(c, y, z_sotto, z, fondo, x0=X0, x1=X1, evita=()):
    """Una fila di due o tre blocchi: alzata e pedata insieme. Restituisce le giunte, da sfalsare nella fila dopo."""
    for _ in range(60):
        n = 2 if c.caso.random() < 0.4 else 3
        g = np.sort(c.caso.uniform(x0 + 0.5, x1 - 0.5, n - 1))
        if np.diff(np.r_[x0, g, x1]).min() > 0.55 and all(abs(a - b) > 0.16 for a in g for b in evita):
            break
    for x in (x0 + 0.02, *g, x1 - 0.02):  # la malta scura nelle giunte: copre il grigio sull'alzata e sulla pedata
        q = np.array([(x - 0.02, y - 0.005, z_sotto), (x + 0.02, y - 0.005, z_sotto), (x + 0.02, y - 0.005, z + 0.004),
                      (x - 0.02, y - 0.005, z + 0.004), (x + 0.02, y + fondo, z + 0.004), (x - 0.02, y + fondo, z + 0.004)])
        f = np.array([[0, 1, 2, 3], [3, 2, 4, 5]])
        c.aggiungi("pietra", q, f, np.array([q[f[0]][:, [0, 2]], q[f[1]][:, [0, 1]]]), MALTA, False)
    da = len(c.parti["pietra"])
    alto = z + SOPRA - z_sotto + 0.03
    largo_y = NASO + fondo + 0.02
    seme = int(c.caso.integers(1 << 30))
    for a, b in zip(np.r_[x0, g], np.r_[g, x1]):
        storto = c.caso.uniform(-0.010, 0.010, 3)
        giu = c.a_caso(0, 0.001)

        def porta(p, a=a, storto=storto, giu=giu):
            x = p[:, 0] + a + 0.005 + storto[0] * (p[:, 1] / largo_y - 0.5)
            uso = passaggio(x)
            t = np.clip(1 - p[:, 1] / 0.017, 0, 1)  # 1 sul filo, 0 prima che cominci il grigio
            su = np.clip(p[:, 2] / alto, 0, 1)
            w = np.stack([x, x, x], 1)
            arretra = uso * 0.012 * su + (onda(w, seme, 0.7) * 0.004 + storto[1] * 0.4) * (1 - uso)
            scende = uso * CONSUMO * su + t * su * uso * 0.024 + giu * su
            return np.stack([x, y - NASO + p[:, 1] + arretra * t, z_sotto - 0.03 + p[:, 2] - scende], 1)

        blocco(c, "pietra", (b - a - 0.010, largo_y, alto), porta, c.a_caso(0.017, 0.027), 0.28, 0.0008, 0.0012,
               tinta_pietra(c, 1.0, c.a_caso(0, 0.45)), senza=((2, 0), *(((1, 1),) if fondo < 0.3 else ()), *(((0, 0),) if a == x0 else ()), *(((0, 1),) if b == x1 else ())),
               dentro=0.28)

    def tingi(p, col):
        uso = passaggio(p[:, 0])
        muri = np.minimum(p[:, 0] - x0, x1 - p[:, 0]).clip(0)
        basso = np.exp(-(p[:, 2] - z_sotto).clip(0) / 0.045) * (p[:, 1] < y)  # ombra dove l'alzata tocca la pedata
        retro = np.exp(-(y + fondo - NASO - p[:, 1]).clip(0) / 0.05) * (fondo < 0.3)
        col = col * (1 + 0.16 * uso * (p[:, 2] > z) - 0.16 * (1 - uso) - 0.40 * basso - 0.30 * retro)[:, None]
        umido = np.maximum(basso, retro)
        verde = np.clip(1.5 * np.exp(-muri / 0.20) * (0.35 + umido) + 0.35 * umido * (1 - uso) + 0.18 * onda(p, seme + 5, 0.45) * (1 - uso), 0, 0.85)
        return inverdisci(col, verde)

    ritocca(c, da, tingi)
    return list(g)


def ciuffi(c, y, z, quanti=0.6, x0=X0, x1=X1):
    """Cuscinetti di muschio nell'angolo fra pedata, alzata e muro."""
    for lato, x in ((1, x0), (-1, x1)):
        if c.caso.random() < quanti:
            r = c.a_caso(0.06, 0.12)
            cuscino(c, (x + lato * c.a_caso(0.05, 0.09), y - NASO - r * 0.55, z + SOPRA - 0.008), r, lungo_y=c.a_caso(1.0, 1.5), alto=c.a_caso(0.25, 0.5))
        if c.caso.random() < quanti * 0.5:
            cuscino(c, (x + lato * c.a_caso(0.14, 0.42), y - NASO - 0.012, z + SOPRA - 0.008), c.a_caso(0.025, 0.05), alto=0.45)


def gradini(c):
    sporco = lambda x, y: 1 - 0.20 * math.exp(-min(abs(x - X0), abs(x - X1)) / 0.25)
    verde = lambda x, y: 0.04 + 0.80 * (1 - float(passaggio(x))) ** 2

    a, b, y0, y1, z = SOGLIA
    lastricato(c, a, b, y0, y1, z + SOPRA, riga=(0.36, 0.44), pezzo=(0.6, 1.2), sporco=sporco, muschio=verde)
    for k, (_, y, z, _, _, n, alto, pedata) in enumerate(RAMPE):
        giunte = []
        for i in range(n):
            ultimo = i == n - 1  # l'ultima alzata è il bordo del piano: lastre più profonde
            sinistra = X0 - SPESSO if ultimo and k == 0 else X0
            riga = y + i * pedata
            giunte = alzata(c, riga, z + alto * i / n, z + alto * (i + 1) / n, 0.42 if ultimo else pedata, sinistra, X1, giunte)
            ciuffi(c, riga, z + alto * i / n)
    # il pianerottolo, fino alla porta del deposito del sale
    lastricato(c, X0 - SPESSO, X1, PY0 + 0.41, PY1, SALE + SOPRA, riga=(0.5, 0.64), pezzo=(0.6, 1.15), sporco=sporco,
               muschio=lambda x, y: verde(x, y) * (0.4 if x < X0 + 0.2 else 1))


# ---------------------------------------------------------------- muri

def faccia(x, verso, y0, y1, z0):
    """Posa di un muro lungo la scala. `verso` +1 guarda a est, -1 a ovest. Il rilievo si schiaccia quanto basta a restare davanti al grigio."""
    if verso > 0:
        return lambda p: np.stack([x + FUORI - p[:, 1] * 0.62, y0 + p[:, 0], z0 + p[:, 2]], 1)
    return lambda p: np.stack([x - FUORI + p[:, 1] * 0.62, y1 - p[:, 0], z0 + p[:, 2]], 1)


def parete(c, x, verso, y0, y1, z0, z1, scala=False, sotto=0.26, **come):
    """Un muro visto da una parte sola. Con `scala` si ferma poco sotto i gradini e in basso è scuro e verde.

    `sotto`: di quanto scende sotto la linea dei gradini; None se arriva fino a `z0`.
    """
    posa = faccia(x, verso, y0, y1, z0)
    da = len(c.parti["pietra"])
    lungo = (lambda s: y0 + s) if verso > 0 else (lambda s: y1 - s)
    fondo = (lambda s: np.maximum(piede(lungo(np.asarray(s))) - sotto - z0, 0)) if sotto is not None else None
    come = {**dict(pezzo=(0.34, 0.95), corso=(0.27, 0.45), sporge=0.018, storto=0.014, tondo=0.036, passo=0.45, chiara=1.10, spesso=0.12, sporco=0), **come}
    muro(c, y1 - y0, z1 - z0, posa, fondo=fondo, **come)
    # la malta di `muro` è a strisce fitte dove c'è un fondo: qui basta un piano solo, i gradini ne coprono il resto
    c.parti["pietra"][da:] = [q for q in c.parti["pietra"][da:] if q[4]]
    q = np.array([(0, 0.035, 0), (y1 - y0, 0.035, 0), (y1 - y0, 0.035, z1 - z0), (0, 0.035, z1 - z0)])
    c.aggiungi("pietra", posa(q), [[0, 1, 2, 3]], q[None][:, :, [0, 2]], MALTA * 1.3, False)
    seme = int(c.caso.integers(1 << 30))

    def tingi(p, col):
        if scala:
            h = (p[:, 2] - piede(p[:, 1])).clip(0)
        else:
            h = np.full(len(p), 2.0)
        cima = (z1 - p[:, 2]).clip(0)
        macchia = onda(p, seme, 1.6)
        col = col * (1 - 0.34 * np.exp(-h / 0.22) - 0.20 * np.exp(-cima / 0.25) + 0.07 * macchia)[:, None]
        # il muschio sale dal piede e cola sotto la copertina
        verde = 1.05 * np.exp(-h / 0.50) + 0.35 * np.exp(-cima / 0.35) + 0.10
        return inverdisci(col, np.clip(verde * (0.75 + 0.6 * onda(p, seme + 1, 0.55)), 0, 0.8))

    grigio = 0.012  # più in dentro c'è la malta
    ritocca(c, da, tingi, lambda p: (p[:, 0] - x) * verso > grigio)


def cantonali(c, x0, x1, y, verso, z0, z1, sporge=0.034, vede=None):
    """La testa di un muro: pietre grandi a tutta larghezza, una lunga e una corta. `verso`: -1 guarda il mare, +1 la montagna."""
    d = 0.006  # il nocciolo di malta, appena davanti al grigio
    a, b = (y - d, y + 0.3) if verso < 0 else (y - 0.3, y + d)
    q = np.array([(x, y_, z) for z in (z0, z1) for x, y_ in ((x0 - d, a), (x1 + d, a), (x1 + d, b), (x0 - d, b))])
    f = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    c.aggiungi("pietra", q, f, q[f][:, :, [0, 2]], MALTA * 1.3, False)
    t = corsi(c, z1 - z0, 0.30, 0.44) + z0
    for i, (a, b) in enumerate(zip(t[:-1], t[1:])):
        lungo = (0.36, 0.62)[i % 2] * c.a_caso(0.9, 1.1)
        s = sporge + c.a_caso(-0.006, 0.004)
        da = y - s if verso < 0 else y - lungo + s
        blocco(c, "pietra", (x1 - x0 + 2 * s, lungo, b - a - 0.012), (x0 - s, da, a + 0.006), c.a_caso(0.028, 0.045), 0.4, 0.003, 0.005,
               tinta_pietra(c, 1.03), dentro=0.3, muschio=0.28 * c.a_caso(0, 1), senza=((1, 1 if verso < 0 else 0),))


def copertina(c, x0, x1, y0, y1, z):
    """Le lastre in cima al muro: sporgono e fanno gocciolare la pioggia lontano dalla malta."""
    q = np.array([(x0 + 0.05, y0 + 0.05, z + 0.01), (x1 - 0.05, y0 + 0.05, z + 0.01), (x1 - 0.05, y1, z + 0.01), (x0 + 0.05, y1, z + 0.01)])
    c.aggiungi("pietra", q, [[0, 1, 2, 3]], q[None][:, :, :2], MALTA * 1.3, False)  # il letto: chiude le giunte sul grigio
    y = y0
    while y < y1 - 0.05:
        w = min(c.a_caso(0.55, 1.05), y1 - y)
        if y1 - y - w < 0.4:
            w = y1 - y
        h = c.a_caso(0.14, 0.18)
        s = c.caso.uniform(-0.008, 0.008, 2)
        blocco(c, "pietra", (x1 - x0 + s[0], w - 0.012, h), (x0 + s[1], y + 0.006, z - 0.03), 0.042, 0.30, 0.005, 0.010, tinta_pietra(c, 1.02),
               dentro=0.3, muschio=0.45 * c.a_caso(0.2, 1), senza=())
        y += w


def muro_a_gradoni(c, est, sporto, grosse):
    """Il muro est: una fascia di corsi per ogni gradone, che comincia con la sua testata e corre fin dentro la salita."""
    z = RAMPE[0][2] - 0.3
    for k, (y0, y1, cima) in enumerate(GRADONI):
        primo, ultimo = k == 0, k == len(GRADONI) - 1
        da = y0 - 0.015 if primo else y0
        ys = np.arange(y0, FINE, 0.05)
        dentro = ys[piede(ys) - 0.26 < cima]  # più in su la fascia è già sotto i gradini
        parete(c, X1, -1, da, FINE if dentro[-1] > FINE - 0.1 else dentro[-1], z, cima, scala=True)
        if y0 < ROCCIA:  # verso il vicolo
            fuori = ys[(piede(ys) - VICOLO < cima) & (ys < ROCCIA)]
            parete(c, est, 1, da, min(fuori[-1] + 0.05, ROCCIA), z, cima, sotto=VICOLO, **grosse)
        if cima > CIMA:  # sopra il terrapieno
            parete(c, est, 1, max(y0, ROCCIA), FINE, max(z, CIMA - 0.05), cima, sotto=None, **grosse)
        if not primo:  # il primo gradone parte dietro la porta
            cantonali(c, X1, est, y0, -1, z, cima)
        copertina(c, X1 - sporto, est + sporto, y0 - (0 if primo else 0.06), FINE + 0.05 if ultimo else y1, cima)
        z = cima


def muri(c):
    ovest = X0 - SPESSO
    est = X1 + SPESSO
    sporto = 0.055
    # verso la scala; il centimetro in più entra dietro la porta e chiude lo spigolo
    parete(c, X0, 1, INIZIO - 0.015, OVEST_BASSO, RAMPE[0][2] - 0.3, ALTO_BASSO, scala=True)
    parete(c, X0, 1, OVEST_ALTO, FINE, SALE - 0.3, ALTO, scala=True)
    # fuori: solo dove spuntano
    grosse = dict(pezzo=(0.45, 1.0), corso=(0.32, 0.48), passo=0.6)
    parete(c, ovest, -1, OVEST_ALTO + 0.6, FINE, CIMA - 0.05, ALTO, sotto=None, **grosse)
    parete(c, ovest, -1, OVEST_ALTO, OVEST_ALTO + 0.65, SALE + 1.9, ALTO, sotto=None, **grosse)
    # le teste
    cantonali(c, X1, est, FINE, 1, CIMA - 0.02, ALTO)
    cantonali(c, ovest, X0, OVEST_ALTO, -1, SALE, ALTO, sporge=0.030)
    cantonali(c, ovest, X0, FINE, 1, CIMA - 0.02, ALTO)
    cantonali(c, ovest + 0.02, X0, OVEST_BASSO, 1, SALE, ALTO_BASSO)
    muro_a_gradoni(c, est, sporto, grosse)
    copertina(c, ovest - sporto, X0 + sporto, OVEST_ALTO - 0.05, FINE + 0.05, ALTO)
    copertina(c, ovest + 0.01, X0 + sporto, INIZIO, OVEST_BASSO + 0.05, ALTO_BASSO)


def ombra(c):
    """I muri pieni, un po' più piccoli del vero."""
    r = 0.07
    for y0, y1, cima in GRADONI:
        scatola(c, X1 + r, X1 + SPESSO - r, y0 + r, min(y1 + r, FINE - r), RAMPE[0][2] - 0.3, cima - r)
    scatola(c, X0 - SPESSO + r, X0 - r, INIZIO + r, OVEST_BASSO - r, RAMPE[0][2] - 0.3, ALTO_BASSO - r)
    scatola(c, X0 - SPESSO + r, X0 - r, OVEST_ALTO + r, FINE - r, SALE - 0.3, ALTO - r)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, (nome, fai) in enumerate((("ScalaGradini", gradini), ("ScalaMuri", muri), ("Ombra_Scala", ombra))):
        c = Cantiere(200 + i)
        fai(c)
        o = c.finisci(nome)
        print(f"{nome}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangoli")


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
