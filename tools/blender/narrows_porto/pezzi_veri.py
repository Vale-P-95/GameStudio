"""Pezzi veri e riutilizzabili del porto: pietre, archi, travi, ardesie, lastre, persiane, oggetti.

Ogni pezzo nasce dalle sue misure in metri: cambiando la pianta si rifà da solo, senza stirare niente.
Assi di Blender: x lungo la banchina, y verso la montagna, z in alto. Le misure `uv` sono metri veri, divisi per
il lato della ripetizione del materiale (LATI). Il colore dei vertici moltiplica il materiale: dà a ogni
pietra e a ogni asse la sua tinta, lo sporco in basso e l'ombra nelle giunte.
"""

import math

import bpy
import numpy as np

LATI = {"pietra": 1.5, "intonaco": 4.0, "ardesia": 2.0, "legno": 0.7, "stanza_finta": 0.7, "ferro": 1.0, "corda": 0.12, "pesce": 1.0, "ombra": 1.0, "ardesia_lontana": 1.0, "corno": 1.0, "vimini": 1.0, "lastra": 2.0, "giunta": 0.8, "assito": 1.6, "calce": 2.4}
# superfici nuove dell'1/1/2027: assets/art/environments/narrows_porto/superfici/README.md
LATI.update({"quercia_carico": 1.2, "ferro_carico": 0.5})
LATI.update({
    "intonaco_rosa": 2, "intonaco_rosa_riparo": 2, "intonaco_rosa_rovinato": 2, "ardesia_licheni": 1.5, "trave_vecchia": 1.2, "trave_al_sole": 1.2,
    "corteccia_vite": 0.5, "assi_mare": 1, "assi_mare_umide": 1, "tela_cerata": 1.2, "tela_cerata_bagnata": 1.2, "granito": 1.5,
    "blocchi_pilone": 1.5, "assi_calpestate": 1, "canapa_grossa": 0.16, "fasciame_rosso": 1, "fasciame_ocra": 1, "fasciame_nudo": 1, "fasciame_pece": 1, "cabina_rossa": 1, "cabina_ocra": 1, "stiva_legno": 1,
    "ferro_nave": 0.5, "legno_nave": 1, "trave_relitto": 1, "legno_marcio": 0.8, "ferro_forgiato": 0.5, "ferro_arrugginito": 0.5, "larice_marea": 1, "quercia_catrame": 1, "scafo_miele": 1, "blocchi_al_sole": 1.5,
    "tela_ocra": 1.2, "larice_palo": 1, "ferro_cancello": 0.5, "scafo_seduta": 1,
    "roccia_viva": 1.8, "muschio_fitto": 1.5, "fango": 1.5, "bronzo_verde": 0.5, "piombo": 0.5,
})
# il colore dei vertici arriva lineare al gioco: qui si scrive come lo si vede
RIPETE = np.array([4.0, 3.48])  # metri coperti da una ripetizione di ardesia_lontana: 12 file da 29 cm
CURVA = {"legno": 1.6, "ferro": 2.2, "corda": 1.45, "pesce": 2.2}


class Cantiere:
    """Raccoglie i pezzi per materiale; `finisci` li trasforma in una maglia sola."""

    def __init__(self, seme=1):
        self.caso = np.random.default_rng(seme)
        self.parti = {m: [] for m in LATI}
        self.facce = 0

    def a_caso(self, a, b):
        return float(self.caso.uniform(a, b))

    def aggiungi(self, materiale, punti, facce, uv, colore, liscio=True):
        """facce: indici a 4; uv: una coppia per ogni angolo di ogni faccia; colore: uno o uno per punto."""
        punti = np.asarray(punti, float)
        colore = np.broadcast_to(np.asarray(colore, float), (len(punti), 3))
        self.parti[materiale].append((punti, np.asarray(facce, int), np.asarray(uv, float) / LATI[materiale], colore, liscio))
        self.facce += len(facce)

    def finisci(self, nome, spigolo=38):
        punti, facce, uv, colori, mat, liscio, base = [], [], [], [], [], [], 0
        materiali = [m for m in LATI if self.parti[m]]
        for i, m in enumerate(materiali):
            for p, f, u, c, l in self.parti[m]:
                punti.append(p), facce.extend((f + base).tolist()), uv.append(u.reshape(-1, 2)), colori.append(np.clip(c, 0, 1.3) ** CURVA.get(m, 1.0))
                mat.append(np.full(len(f), i)), liscio.append(np.full(len(f), l))
                base += len(p)
        punti, uv, colori = (np.concatenate(v) for v in (punti, uv, colori))
        maglia = bpy.data.meshes.new(nome)
        maglia.from_pydata(punti.tolist(), [], facce)
        for m in materiali:
            maglia.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        maglia.polygons.foreach_set("material_index", np.concatenate(mat))
        maglia.polygons.foreach_set("use_smooth", np.concatenate(liscio))
        maglia.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
        tinta = maglia.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        tinta.data.foreach_set("color", np.c_[np.clip(colori, 0, 1), np.ones(len(colori))].ravel())
        oggetto = bpy.data.objects.new(nome, maglia)
        bpy.context.collection.objects.link(oggetto)
        with bpy.context.temp_override(object=oggetto, active_object=oggetto, selected_objects=[oggetto], selected_editable_objects=[oggetto]):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(spigolo))
        return oggetto


# ---------------------------------------------------------------- rumore semplice, senza dipendenze

def onda(p, seme, scala):
    """Rumore liscio e veloce fra circa -1 e 1: somma di onde storte. p: (n, 3) in metri."""
    k = np.random.default_rng(seme)
    s = np.zeros(len(p))
    for _ in range(5):
        v = k.normal(size=3)
        s += np.sin(p @ (v / np.linalg.norm(v)) * (2 * math.pi / scala) * k.uniform(0.7, 1.5) + k.uniform(0, 6.3))
    return s / 2.6


_RETI = {}


def _rete(n):
    """Cubo a griglia con i punti saldati: coordinate intere, facce e faccia di appartenenza."""
    if n in _RETI:
        return _RETI[n]
    indice, facce, lato = {}, [], []

    def punto(q):
        return indice.setdefault(tuple(q), len(indice))

    for asse in range(3):
        u, v = (asse + 1) % 3, (asse + 2) % 3
        for verso in (0, 1):
            for i in range(n[u]):
                for j in range(n[v]):
                    q = []
                    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        c = [0, 0, 0]
                        c[asse], c[u], c[v] = verso * n[asse], i + a, j + b
                        q.append(punto(c))
                    facce.append(q if verso else q[::-1])
                    lato.append((asse, verso))
    _RETI[n] = (np.array(list(indice)), np.array(facce), np.array(lato))
    return _RETI[n]


def blocco(can, materiale, misure, posa, tondo=0.02, passo=0.16, ruvido=0.006, grosso=0.012, colore=(1, 1, 1),
           senza=(), fibra=None, liscio=True, dentro=0.0, muschio=0.0):
    """Un blocco smussato e irregolare. `posa` porta i punti locali (0..misure) nel mondo.

    `senza`: facce che nessuno vede, come (asse, verso). `fibra`: asse lungo cui corre la vena del legno.
    `dentro`: quanto si scurisce il colore dove il blocco tocca la giunta. `muschio`: quanto verde ci cresce.
    """
    m = np.asarray(misure, float)
    r = np.minimum(tondo, m * 0.3)
    n = tuple(max(1, int(round((m[i] - 2 * r[i]) / passo))) + 2 for i in range(3))
    griglia, facce, lato = _rete(n)
    tacche = [np.r_[0, np.linspace(r[i], m[i] - r[i], n[i] - 1), m[i]] for i in range(3)]
    p = np.stack([tacche[i][griglia[:, i]] for i in range(3)], 1)
    piano = p.copy()
    cuore = np.clip(p, r, m - r)
    d = (p - cuore) / r
    lungo = np.linalg.norm(d, axis=1, keepdims=True)
    fuori = d / np.maximum(lungo, 1e-9)
    p = cuore + fuori * r
    seme = int(can.caso.integers(1 << 30))
    if grosso:
        p = p + fuori * (onda(p, seme, 0.42)[:, None] * grosso)
    if ruvido:
        p = p + fuori * (onda(p, seme + 1, 0.13)[:, None] * ruvido)
    tieni = np.ones(len(facce), bool)
    for asse, verso in senza:
        tieni &= ~((lato[:, 0] == asse) & (lato[:, 1] == verso))
    facce, lato = facce[tieni], lato[tieni]
    q = piano[facce]
    uv = np.zeros((len(facce), 4, 2))
    for asse in range(3):
        chi = lato[:, 0] == asse
        a, b = [i for i in range(3) if i != asse]
        if fibra is not None and asse != fibra:
            b = fibra
            a = 3 - asse - fibra
        uv[chi, :, 0], uv[chi, :, 1] = q[chi][:, :, a], q[chi][:, :, b]
    if fibra is None:  # ogni pietra girata a modo suo: la grana non corre tutta dalla stessa parte
        uv = (uv[:, :, ::-1] if can.caso.random() < 0.5 else uv) * can.caso.choice((-1, 1), 2)
        if materiale == "lastra":  # ogni lastra ha il suo verso e la sua scala di grana
            t = can.caso.uniform(0, 2 * math.pi)
            uv = uv @ np.array([(math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))]) * can.a_caso(0.75, 1.3)
    uv += can.caso.random(2) * LATI[materiale]
    c = np.asarray(colore, float)[None] * np.ones((len(p), 1))
    if dentro:
        bordo = (np.minimum(piano, m - piano) < r * 0.5).sum(1) >= 2
        c = c * np.where(bordo, 1 - dentro, 1)[:, None]
        if muschio:
            verde = np.where(bordo, 1.0, 0.45) * np.clip(onda(p, seme + 2, 0.5) * 0.6 + muschio * 2.2 - 0.25, 0, 0.9)
            c = c * (1 - verde[:, None]) + MUSCHIO * verde[:, None]
    mondo = posa(p) if callable(posa) else p + np.asarray(posa, float)
    can.aggiungi(materiale, mondo, facce, uv, c, liscio)


def murato(can, materiale, misure, posa, *modi, oltre, **altri):
    """Un `blocco` murato: i fianchi più in dentro di `oltre` stanno dietro la malta, e non si fanno."""
    fondo = []

    def segna(p):
        fondo.append(p[:, 1].copy())
        return posa(p)
    blocco(can, materiale, misure, segna, *modi, **altri)
    p, f, uv, tinta, liscio = can.parti[materiale][-1]
    d = p[f]
    piena = np.linalg.norm(np.cross(d[:, 2] - d[:, 0], d[:, -1] - d[:, 1]), axis=1) > 2e-6  # dove il taglio la schiaccia non resta niente
    vista = piena & (fondo[-1][f].min(1) < oltre)
    usati, f2 = np.unique(f[vista], return_inverse=True)
    can.parti[materiale][-1] = (p[usati], f2.reshape(-1, f.shape[1]), uv[vista], tinta[usati], liscio)


# ---------------------------------------------------------------- pietra

CALDE = np.array([(1.00, 0.96, 0.90), (0.93, 0.91, 0.88), (1.06, 0.98, 0.88), (0.86, 0.85, 0.84), (1.0, 0.92, 0.84), (0.95, 0.96, 0.94)])


MUSCHIO = np.array([0.40, 0.45, 0.20])


def tinta_pietra(can, chiara=1.0, freddo=0.0):
    c = CALDE[can.caso.integers(len(CALDE))] * can.a_caso(0.80, 1.06) * chiara
    return c * (1 - freddo) + np.array([0.80, 0.84, 0.82]) * c.mean() * freddo


def corsi(can, alto, da=0.22, a=0.36):
    """Altezze di corsi irregolari che sommano ad `alto`."""
    h = []
    while sum(h) < alto:
        h.append(can.a_caso(da, a))
    return np.cumsum(np.r_[0, np.array(h) * alto / sum(h)])


def muro(can, largo, alto, posa, spesso=0.18, pezzo=(0.28, 0.62), corso=(0.22, 0.36), giunta=0.012, sporge=0.018,
         fondo=None, chiara=1.0, passo=0.16, sporco=0.35, tono=None, tondo=0.03, storto=0.012, muschio=None, malta_fitta=False):
    """Muro di pietre squadrate a corsi irregolari, davanti a un piano di malta.

    Locale: x lungo il muro, y dentro il muro (0 = faccia), z in alto. `fondo(x)`: sotto quella quota il muro non c'è,
    così le pietre si tagliano sopra gli archi. `sporco`: quanto si scurisce il primo mezzo metro.
    `malta_fitta`: la malta ha un punto ogni palmo, per le stanze dove la luce calcolata sta sui punti.
    `tono(z)`: tinta in più secondo l'altezza. `storto`: quanto le pietre escono di squadra. `muschio(z)`: da 0 a 1.
    """
    fondo = fondo or (lambda x: np.zeros_like(x))
    tagli = corsi(can, alto, *corso)
    for z0, z1 in zip(tagli[:-1], tagli[1:]):
        x = -can.a_caso(0, pezzo[0])
        while x < largo - 1e-6:
            w = can.a_caso(*pezzo)
            a, b = max(x, 0.0), min(x + w, largo)
            if largo - b < pezzo[0] * 0.6:
                b = largo
            x = b if b == largo else x + w
            if b - a < 0.05:
                continue
            sotto = np.maximum(z0, fondo(np.linspace(a, b, 9)))
            if sotto.min() > z1 - 0.07:
                continue
            libero = np.linspace(a, b, 9)[sotto < z1 - 0.035]  # la punta sottile resta malta
            a, b = (libero[0] if libero[0] > a else a), (libero[-1] if libero[-1] < b else b)
            if b - a < 0.06:
                continue
            fuori = can.a_caso(-0.3, 1.0) * sporge
            h = z1 - z0 - giunta

            def porta(p, a=a, z0=z0, z1=z1, fuori=fuori, h=h):
                gx = a + giunta / 2 + p[:, 0]
                giu = np.maximum(z0, fondo(gx)) + giunta / 2
                return posa(np.stack([gx, p[:, 1] - fuori, giu + p[:, 2] / h * np.maximum(z1 - giunta / 2 - giu, 0.01)], 1))

            c = tinta_pietra(can, chiara) * (1 - sporco * max(0.0, 1 - (z0 + z1) / 2 / 0.6)) * (tono((z0 + z1) / 2) if tono else 1)
            verde = muschio((z0 + z1) / 2) * can.a_caso(0, 1) if muschio else 0
            blocco(can, "pietra", (b - a - giunta, spesso, h), porta, tondo * can.a_caso(0.7, 1.5), passo, 0.005, storto, c,
                   senza=((1, 1),), dentro=0.35, muschio=verde)
        xs = np.linspace(0, largo, max(2, int(largo / 0.12)) if malta_fitta or fondo(np.array([0.0, largo / 2, largo])).any() else 2)
        giu = np.minimum(np.maximum(z0, fondo(xs)), z1)
        q = np.stack([np.r_[xs, xs], np.full(len(xs) * 2, 0.035), np.r_[giu, np.full(len(xs), z1)]], 1)
        n = len(xs)
        f = np.array([[k, k + 1, n + k + 1, n + k] for k in range(n - 1)])
        malta = np.array([0.50, 0.46, 0.41]) * chiara * (tono((z0 + z1) / 2) if tono else 1)
        can.aggiungi("pietra", posa(q), f, q[f][:, :, [0, 2]], malta, False)


def cuscino(can, dove, raggio, lungo_y=1.0, alto=0.22):
    """Un cuscinetto di muschio: cupola bassa e irregolare."""
    n, m = 9, 3
    p, f = [(0, 0, raggio * alto)], []
    for i in range(1, m + 1):
        t = i / m
        for j in range(n):
            a = 2 * math.pi * j / n
            r = raggio * t * can.a_caso(0.75, 1.2)
            p.append((math.cos(a) * r * (0.55 if lungo_y > 1 else 1), math.sin(a) * r * lungo_y, raggio * alto * (1 - t * t) * can.a_caso(0.8, 1.15) - 0.002 * i))
    for j in range(n):
        k = (j + 1) % n
        f.append([0, 1 + j, 1 + k, 1 + k])
        for i in range(m - 1):
            f.append([1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + k, 1 + i * n + k])
    p = np.array(p)
    c = MUSCHIO * can.a_caso(0.75, 1.25) * (1, can.a_caso(0.9, 1.05), 0.9)
    for tre in (True, False):  # gli spicchi al centro sono triangoli
        g = [q[:3] if tre else q for q in f if (q[2] == q[3]) == tre]
        can.aggiungi("pietra", p + dove, g, (p[np.array(g)][:, :, :2] + can.caso.random(2)) * 2, c)


def curva_arco(luce, freccia):
    """Raggio e altezza del centro (sotto l'imposta) di un arco ribassato."""
    r = (luce * luce / 4 + freccia * freccia) / (2 * freccia)
    return r, r - freccia


def arco(can, luce, imposta, freccia, profondo, posa, conci=11, alto=0.40, giunta=0.012, sporge=0.03, chiara=1.04, muschio=0.0):
    """Conci di un arco ribassato. Locale: x dalla mezzeria, y dentro il muro, z dal pavimento."""
    r, sotto = curva_arco(luce, freccia)
    mezzo = math.asin(luce / 2 / r)
    tagli = np.linspace(-mezzo, mezzo, conci + 1)
    tagli[1:-1] += can.caso.uniform(-0.12, 0.12, conci - 1) * (2 * mezzo / conci)
    for a0, a1 in zip(tagli[:-1], tagli[1:]):
        largo = (a1 - a0) * (r + alto / 2)
        h = alto * can.a_caso(0.95, 1.08)

        def porta(p, a0=a0, largo=largo):
            raggio = r + p[:, 2]
            a = a0 + (giunta / 2 + p[:, 0]) / (r + alto / 2)
            return posa(np.stack([np.sin(a) * raggio, p[:, 1] - sporge, imposta - sotto + np.cos(a) * raggio], 1))

        blocco(can, "pietra", (largo - giunta, profondo + sporge, h), porta, 0.03, 0.15, 0.005, 0.012,
               tinta_pietra(can, chiara), dentro=0.35, muschio=muschio * can.a_caso(0, 1))


def piano_fitto(can, materiale, x0, x1, y0, y1, z, colore, passo=0.3):
    """Il fondo dei giunti: a scacchi, perché la luce calcolata sta sui punti e quattro angoli soli la porterebbero dal mare fin nell'ombra."""
    n, m = (max(1, math.ceil((b - a) / passo)) for a, b in ((x0, x1), (y0, y1)))
    X, Y = np.meshgrid(np.linspace(x0, x1, n + 1), np.linspace(y0, y1, m + 1), indexing="ij")
    p = np.stack([X, Y, 0 * X + z], -1).reshape(-1, 3)
    f = np.array([[i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1] for i in range(n) for j in range(m)])
    can.aggiungi(materiale, p, f, p[f][:, :, :2], colore, False)


def lastricato(can, x0, x1, y0, y1, z, riga=(0.42, 0.72), pezzo=(0.5, 1.15), spesso=0.12, chiara=0.92, sporco=None, muschio=None, passo=0.2):
    """Lastre irregolari a filari. La faccia di sopra sta a `z` o poco sotto: Wren non inciampa."""
    filari = corsi(can, y1 - y0, *riga) + y0
    piano_fitto(can, "giunta", x0, x1, y0, y1, z - 0.012, (0.92, 0.90, 0.86))
    for a, b in zip(filari[:-1], filari[1:]):
        x = x0 - can.a_caso(0, 0.4)
        while x < x1 - 0.02:
            w = can.a_caso(*pezzo)
            s, d = max(x, x0), min(x + w, x1)
            if x1 - (x + w) < 0.25:
                d = x1
            if d - s > 0.12:
                giu = can.a_caso(0.0, 0.003)
                c = tinta_pietra(can, chiara, can.a_caso(0, 0.7)) * can.a_caso(0.70, 1.14)
                if sporco:
                    c = c * sporco((s + d) / 2, (a + b) / 2)
                storto = can.caso.uniform(-0.012, 0.012, 4)

                def porta(p, s=s, d=d, a=a, b=b, giu=giu, storto=storto):
                    u, v = p[:, 0] / (d - s), p[:, 1] / (b - a)
                    x_ = p[:, 0] + s + 0.012 + storto[0] * v + storto[1] * (1 - v)
                    y_ = p[:, 1] + a + 0.012 + storto[2] * u + storto[3] * (1 - u)
                    return np.stack([x_, y_, z - giu - spesso + np.minimum(p[:, 2], spesso)], 1)

                blocco(can, "lastra", (d - s - 0.024, b - a - 0.024, spesso), porta, can.a_caso(0.022, 0.045), passo, 0.002, 0.004, c,
                       senza=((2, 0),), dentro=0.36, muschio=muschio((s + d) / 2, (a + b) / 2) * can.a_caso(0, 1) if muschio else 0)
                if muschio and can.caso.random() < muschio((s + d) / 2, (a + b) / 2) * 0.7:
                    cuscino(can, (s + can.a_caso(-0.01, 0.01), can.a_caso(a, b), z - 0.012), can.a_caso(0.05, 0.13), lungo_y=can.a_caso(1.2, 2.6))
            x = d if d == x1 else x + w


# ---------------------------------------------------------------- legno, tetto, aperture

BRUNO = np.array([0.52, 0.39, 0.28])
GRIGIO = np.array([0.62, 0.55, 0.47])
VERDE = np.array([0.42, 0.56, 0.44])


def trave(can, da, a, largo, alto, colore=BRUNO, su=(0, 0, 1), tondo=0.014, passo=0.35, storta=0.006, senza=()):
    """Trave squadrata dal punto `da` al punto `a` (l'asse passa per il centro)."""
    da, a = np.asarray(da, float), np.asarray(a, float)
    lungo = np.linalg.norm(a - da)
    x = (a - da) / lungo
    y = np.cross(su, x)
    if np.linalg.norm(y) < 1e-3:
        y = np.cross((1, 0, 0), x)
    y /= np.linalg.norm(y)
    base = np.stack([x, y, np.cross(x, y)])
    c = np.asarray(colore) * can.a_caso(0.82, 1.14)
    blocco(can, "legno", (lungo, largo, alto), lambda p: (p - (0, largo / 2, alto / 2)) @ base + da,
           tondo, passo, 0.0015, storta, c, fibra=0, senza=senza)


def falda_lontana(can, punti, posa=lambda p: p):
    """Una falda vista da lontano: un piano solo, con le ardesie cotte in `ardesia_lontana` (tetto_lontano.py).

    `punti`: gronda sinistra, gronda destra, colmo destro, colmo sinistro, già all'altezza delle ardesie.
    """
    p = np.asarray(punti, float)
    largo, alto = np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0])
    uv = np.array([[(0, 0), (largo, 0), (largo, alto), (0, alto)]]) / RIPETE
    can.aggiungi("ardesia_lontana", posa(p), [[0, 1, 2, 3]], uv, (1, 1, 1), False)


def cesta_lontana(can, posa, raggio=0.27, alta=0.42, colore=(0.70, 0.60, 0.45), fine=1):
    """La stessa cesta da lontano, con l'intreccio in una texture: i fili veri, più fini di un pixel, tremolerebbero."""
    c, spicchi, (stecche, file) = np.asarray(colore), 18, ((22, 15) if fine == 1 else (30, 22))
    a = np.linspace(0, 2 * math.pi, spicchi + 1)
    for dentro, da, al, chiaro in ((False, 0.80, 1.0, 1.0), (True, 0.78, 0.97, 0.55)):  # il fianco fuori e quello dentro
        p = np.concatenate([np.stack([np.cos(a) * raggio * q, np.sin(a) * raggio * q, np.full(spicchi + 1, z)], 1)
                            for q, z in ((da, 0.02), (al, alta + 0.004))])
        f = np.array([[i, i + 1, spicchi + 2 + i, spicchi + 1 + i] for i in range(spicchi)])
        uv = np.array([[(i, 0), (i + 1, 0), (i + 1, 1), (i, 1)] for i in range(spicchi)], float) * (stecche / 8 / spicchi, file / 8)
        can.aggiungi("vimini", posa(p), f[:, ::-1] if dentro else f, uv[:, ::-1] if dentro else uv, c * chiaro)
    tornito(can, [(0.0, 0.03), (raggio * 0.8, 0.03)], posa, "corda", c * 0.4, spicchi)
    bordo = np.stack([np.cos(a) * raggio, np.sin(a) * raggio, np.full(spicchi + 1, alta + 0.012)], 1)
    filo(can, posa(bordo), 0.022, colore=c * 0.9, k=6)
    for lato in (0, math.pi):
        t = np.linspace(0, math.pi, 6)
        q = np.stack([np.full(6, raggio), 0.10 * np.cos(t), alta - 0.02 + 0.11 * np.sin(t)], 1)
        g = np.array([[math.cos(lato), math.sin(lato), 0], [-math.sin(lato), math.cos(lato), 0], [0, 0, 1]])
        filo(can, posa(q @ g), 0.014, colore=c * 1.15, k=4)


def stacca(can, materiale):
    """Toglie da `can` i pezzi di un materiale e li dà in un cantiere nuovo, per farne una maglia a parte."""
    altro = Cantiere(0)
    altro.parti[materiale], can.parti[materiale] = can.parti[materiale], []
    return altro


def falda(can, x0, x1, gronda, colmo, posa=lambda p: p, esposta=0.29, pezzo=(0.26, 0.52), spesso=0.022, sbalzo=0.05):
    """Ardesie vere su una falda che sale verso +y. `gronda` e `colmo`: punti (y, z). `posa` la gira."""
    g, k = np.asarray(gronda, float), np.asarray(colmo, float)
    lungo = np.linalg.norm(k - g)
    su = (k - g) / lungo
    fuori = np.array([-su[1], su[0]])
    file = int(math.ceil((lungo + sbalzo) / esposta))
    for i in range(file):
        s = -sbalzo + i * esposta
        x = x0 - can.a_caso(0, 0.3)
        while x < x1:
            w = can.a_caso(*pezzo)
            a, b = max(x, x0 + can.a_caso(-0.02, 0.02)), min(x + w, x1 + can.a_caso(-0.02, 0.02))
            x += w
            if b - a < 0.07:
                continue
            h = min(esposta * 1.9, lungo - s + 0.02)
            corto = can.a_caso(-0.012, 0.03)
            gira, alza = can.a_caso(-0.03, 0.03), can.a_caso(0.0, 0.010)
            grosso = spesso * can.a_caso(0.75, 1.35)

            def porta(p, a=a, s=s, corto=corto, gira=gira, alza=alza, h=h):
                v = s + corto + p[:, 1] + (p[:, 0] - 0.15) * gira
                n = p[:, 2] + 0.034 * (1 - p[:, 1] / h) + alza
                yz = g + v[:, None] * su + n[:, None] * fuori
                return posa(np.stack([a + p[:, 0], yz[:, 0], yz[:, 1]], 1))

            c = np.array([1, 1, 1.0]) * can.a_caso(0.66, 1.2) * np.array([can.a_caso(0.94, 1.08), 1, can.a_caso(0.92, 1.06)])
            if can.caso.random() < 0.10:
                c = c * (1.12, 1.03, 0.82)
            blocco(can, "ardesia", (b - a - 0.006, h, grosso), porta, 0.007, 0.26, 0.003, 0.003, c, senza=((2, 0), (1, 1)), dentro=0.15)


def assito(can, larghe, alto, posa, spesso=0.03, asse=(0.10, 0.16), colore=VERDE, giunta=0.004):
    """Assi verticali accostate. Locale: x largo, y spessore, z alto."""
    n = max(2, round(larghe / ((asse[0] + asse[1]) / 2)))
    w = can.caso.uniform(0.85, 1.15, n)
    tacche = np.r_[0, np.cumsum(w / w.sum())] * larghe
    for a, b in zip(tacche[:-1], tacche[1:]):
        c = np.asarray(colore) * can.a_caso(0.85, 1.12)
        blocco(can, "legno", (b - a - giunta, spesso, alto), lambda p, a=a: posa(p + (a, can.a_caso(-0.002, 0.002), 0)),
               0.005, 0.4, 0.001, 0.002, c, fibra=2)


def anello(can, centro, raggio, filo, posa, materiale="ferro", colore=(0.2, 0.19, 0.18), n=16, k=6, schiaccia=1.0):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    b = np.linspace(0, 2 * math.pi, k, endpoint=False)
    A, B = np.meshgrid(a, b, indexing="ij")
    r = raggio + filo * np.cos(B)
    p = np.stack([np.cos(A) * r, filo * np.sin(B), np.sin(A) * r * schiaccia], -1).reshape(-1, 3) + centro
    f = [[i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j] for i in range(n) for j in range(k)]
    uv = [[(i / n, j / k), (i / n, (j + 1) / k), ((i + 1) / n, (j + 1) / k), ((i + 1) / n, j / k)] for i in range(n) for j in range(k)]
    can.aggiungi(materiale, posa(p), f, np.array(uv) * (2 * math.pi * raggio, 2 * math.pi * filo), colore)


def filo(can, punti, raggio, materiale="corda", colore=(0.62, 0.50, 0.33), k=5):
    """Un cavo che passa per i punti."""
    p = np.asarray(punti, float)
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    rif = np.where(np.abs(t[:, 2:3]) > 0.9, (1.0, 0, 0), (0, 0, 1.0))
    u = np.cross(t, rif)
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(t, u)
    b = np.linspace(0, 2 * math.pi, k, endpoint=False)
    q = (p[:, None] + raggio * (np.cos(b)[None, :, None] * u[:, None] + np.sin(b)[None, :, None] * v[:, None])).reshape(-1, 3)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    f, uv = [], []
    giro = 2 * math.pi * float(np.max(raggio))  # `raggio` puo' cambiare lungo il cavo: (punti, 1, 1)
    for i in range(len(p) - 1):
        for j in range(k):
            f.append([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j])  # la faccia guarda fuori
            uv.append([(j / k * giro, s[i]), ((j + 1) / k * giro, s[i]), ((j + 1) / k * giro, s[i + 1]), (j / k * giro, s[i + 1])])
    can.aggiungi(materiale, q, f, uv, colore)


def tornito(can, profilo, posa, materiale="legno", colore=BRUNO, spicchi=24, tinte=None, fibra=True):
    """Solido di rotazione. `profilo`: punti (raggio, z)."""
    pr = np.asarray(profilo, float)
    a = np.linspace(0, 2 * math.pi, spicchi, endpoint=False)
    p = np.stack([np.cos(a)[None] * pr[:, :1], np.sin(a)[None] * pr[:, :1], np.repeat(pr[:, 1:], spicchi, 1)], -1).reshape(-1, 3)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]
    f, uv, r = [], [], pr[:, 0].max()
    for i in range(len(pr) - 1):
        for j in range(spicchi):
            f.append([i * spicchi + j, i * spicchi + (j + 1) % spicchi, (i + 1) * spicchi + (j + 1) % spicchi, (i + 1) * spicchi + j])
            x0, x1 = (j / spicchi * 2 * math.pi * r, (j + 1) / spicchi * 2 * math.pi * r)
            uv.append([(x0, s[i]), (x1, s[i]), (x1, s[i + 1]), (x0, s[i + 1])])
    c = np.asarray(colore, float) if tinte is None else np.repeat(np.asarray(tinte, float), spicchi, 0)
    can.aggiungi(materiale, posa(p), f, np.array(uv) + can.caso.random(2), c)


# ---------------------------------------------------------------- pareti d'intonaco

def intonacata(can, x0, x1, z0, z1, posa, buchi=(), cima=None, passo=0.25, tono=None, storta=0.012):
    """Parete intonacata con aperture. Locale: x, y dentro il muro, z. `cima(x)`: altezza massima (timpani)."""
    def tacche(a, b, extra):
        t = sorted({a, b, *[e for e in extra if a < e < b]})
        return np.concatenate([np.linspace(p, q, max(1, int(math.ceil((q - p) / passo))), endpoint=False) for p, q in zip(t, t[1:])] + [[b]])

    xs = tacche(x0, x1, [v for b in buchi for v in b[:2]] + ([(x0 + x1) / 2] if cima else []))
    zs = tacche(z0, z1, [v for b in buchi for v in b[2:]])
    X, Z = np.meshgrid(xs, zs, indexing="ij")
    if cima:
        alto = np.array([cima(x) for x in xs])[:, None]
        Z = z0 + (Z - z0) * (alto - z0) / (z1 - z0)
    p = np.stack([X, np.zeros_like(X), Z], -1).reshape(-1, 3)
    p[:, 1] = onda(p + x0 * 3.1, int(can.caso.integers(1 << 30)), 1.7) * storta
    facce = []
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(a < cx < b and c < cz < d for a, b, c, d in buchi):
                continue
            facce.append([i * len(zs) + j, (i + 1) * len(zs) + j, (i + 1) * len(zs) + j + 1, i * len(zs) + j + 1])
    facce = np.array(facce)
    scosta = can.caso.random(2) * 4
    c = np.array([tono(x, z) for x, _, z in p])[:, None] * np.ones((1, 3)) if tono else (1, 1, 1)
    can.aggiungi("intonaco", posa(p), facce, p[facce][:, :, [0, 2]] + scosta, c)


def finestra(can, larga, alta, posa, aperte=(1.0, 1.0)):
    """Telaio, buio dietro e due persiane verdi a doghe. Locale: x dalla mezzeria, y = 0 la faccia, z dal davanzale.

    `aperte`: quanto è aperta ogni anta, da 0 (chiusa) a 1 (ribattuta contro il muro).
    """
    m = larga / 2
    P = lambda *q: posa(np.array([q], float))[0]
    su = posa(np.array([(0, 0, 1.0)]))[0] - posa(np.zeros((1, 3)))[0]
    fuori = posa(np.array([(0, -1.0, 0)]))[0] - posa(np.zeros((1, 3)))[0]
    for s in (-1, 1):
        trave(can, P(s * (m + 0.03), 0.03, -0.05), P(s * (m + 0.03), 0.03, alta + 0.05), 0.09, 0.13, GRIGIO, su=fuori)
    trave(can, P(-m - 0.16, 0.0, -0.04), P(m + 0.16, 0.0, -0.04), 0.20, 0.08, GRIGIO, su=su)
    trave(can, P(-m - 0.12, 0.02, alta + 0.05), P(m + 0.12, 0.02, alta + 0.05), 0.14, 0.10, GRIGIO, su=su)
    q = np.array([(-m - 0.3, 0.22, -0.3), (m + 0.3, 0.22, -0.3), (m + 0.3, 0.22, alta + 0.3), (-m - 0.3, 0.22, alta + 0.3)], float)
    can.aggiungi("stanza_finta", posa(q), [[0, 1, 2, 3]], q[None][:, :, [0, 2]], (0.035, 0.03, 0.028), False)  # la profondita' la fa lo shader
    trave(can, P(0, 0.14, 0), P(0, 0.14, alta), 0.04, 0.04, GRIGIO, su=fuori)
    trave(can, P(-m, 0.14, alta * 0.52), P(m, 0.14, alta * 0.52), 0.04, 0.035, GRIGIO, su=su)
    for s, quanto in zip((-1, 1), aperte):
        ang = math.radians(172) * quanto
        co, se = math.cos(ang), math.sin(ang)

        def anta(p, s=s, co=co, se=se):
            # p: x dal cardine verso il centro da chiusa, y verso il muro, z
            x, y = p[:, 0], p[:, 1] - 0.05
            gx, gy = x * co + y * se * 1.0, -x * se + y * co
            return posa(np.stack([s * (m + 0.02) - s * gx, gy - 0.035, p[:, 2] - 0.01], 1))

        giro = anta if s < 0 else (lambda p, a=anta: a(p))
        n = len(can.parti["legno"]), len(can.parti["ferro"])
        assito(can, m + 0.01, alta + 0.02, giro)
        for h in (0.16, 0.80):
            blocco(can, "legno", (m - 0.03, 0.028, 0.085), lambda p, h=h: giro(p + (0.02, 0.028, h * alta - 0.04)),
                   0.005, 0.4, 0.001, 0.001, VERDE * can.a_caso(0.8, 0.95), fibra=0)
            blocco(can, "ferro", (m * 0.62, 0.012, 0.035), lambda p, h=h: giro(p + (0.0, -0.010, h * alta - 0.015)),
                   0.003, 0.4, 0, 0, (0.16, 0.15, 0.145))
        if s > 0:  # speculare: si rigirano le facce
            for m_, da in zip(("legno", "ferro"), n):
                for i in range(da, len(can.parti[m_])):
                    p, f, u, c, l = can.parti[m_][i]
                    can.parti[m_][i] = (p, f[:, ::-1], u[:, ::-1], c, l)


# ---------------------------------------------------------------- oggetti di mestiere

def botte(can, posa, raggio=0.30, alta=0.95, doghe=16, coperta=True):
    """Botte a doghe vere con cerchi di ferro. Locale: base al centro, z in alto."""
    pancia = lambda z: raggio * (0.86 + 0.14 * np.sin(np.pi * np.clip(z / alta, 0, 1)))
    for i in range(doghe):
        a0, largo = 2 * math.pi * i / doghe, 2 * math.pi / doghe

        def porta(p, a0=a0):
            r = pancia(p[:, 2]) - 0.028 + p[:, 1]
            a = a0 - p[:, 0] / raggio
            return posa(np.stack([np.cos(a) * r, np.sin(a) * r, p[:, 2]], 1))

        blocco(can, "legno", (largo * raggio - 0.003, 0.028, alta), porta, 0.005, 0.13, 0.0008, 0.0015,
               BRUNO * can.a_caso(0.78, 1.15) * (1.05, 1, 0.94), fibra=2)
    for z in (0.05, 0.22, 0.72, 0.90):
        h = z * alta
        tornito(can, [(pancia(h) + 0.001, h - 0.02), (pancia(h) + 0.006, h - 0.019), (pancia(h + 0.03) + 0.006, h + 0.019), (pancia(h + 0.03) + 0.001, h + 0.02)],
                posa, "ferro", np.array([0.23, 0.20, 0.18]) * can.a_caso(0.8, 1.2), 32)
    dentro = pancia(alta) - 0.026
    if coperta:
        n = 5
        for i in range(n):
            x0, x1 = -dentro + 2 * dentro * i / n, -dentro + 2 * dentro * (i + 1) / n

            def porta(p, x0=x0, x1=x1):
                x = np.clip(x0 + p[:, 0], -dentro, dentro)
                corda = np.sqrt(np.maximum(dentro ** 2 - x ** 2, 1e-5))
                return posa(np.stack([x, (p[:, 1] / (2 * dentro) * 2 - 1) * corda, alta - 0.05 + p[:, 2]], 1))

            blocco(can, "legno", (x1 - x0 - 0.003, 2 * dentro, 0.022), porta, 0.003, 0.045, 0, 0.001,
                   BRUNO * can.a_caso(0.85, 1.1), fibra=1, senza=((2, 0),))


def cesta(can, posa, raggio=0.27, alta=0.42, file=15, colore=(0.70, 0.60, 0.45), manici=True, fine=1):
    """Cesta di vimini intrecciata davvero, filo per filo. `fine` = 2 per le ceste che si guardano da vicino."""
    stecche, file = (22, file) if fine == 1 else (30, int(file * 1.5))
    r = lambda z: raggio * (0.80 + 0.20 * z / alta)
    c = np.asarray(colore)
    for i in range(stecche):
        a = 2 * math.pi * i / stecche
        z = np.linspace(0.0, alta + 0.01, 4)
        filo(can, posa(np.stack([np.cos(a) * r(z), np.sin(a) * r(z), z], 1)), 0.006, colore=c * can.a_caso(0.8, 1.0), k=4)
    passi = stecche * (2 if fine == 1 else 3)
    for f in range(file):
        a = np.linspace(0, 2 * math.pi, passi + 1)
        z = np.full(passi + 1, (f + 0.5) / file * alta)
        q = r(z) + 0.009 * np.cos(a * stecche / 2 + math.pi * f)
        filo(can, posa(np.stack([np.cos(a) * q, np.sin(a) * q, z], 1)), alta / file * 0.55, colore=c * can.a_caso(0.78, 1.14), k=4 if fine == 1 else 5)
    a = np.linspace(0, 2 * math.pi, 65)
    for giro in (0, math.pi):
        q = r(alta) + 0.012 * np.cos(a * 9 + giro)
        filo(can, posa(np.stack([np.cos(a) * q, np.sin(a) * q, alta + 0.012 + 0.012 * np.sin(a * 9 + giro)], 1)), 0.013, colore=c * 0.95, k=5)
    tornito(can, [(0.0, 0.03), (r(0) - 0.005, 0.03)], posa, "corda", c * 0.45, 16)
    if manici:
        for lato in (0, math.pi):
            t = np.linspace(0, math.pi, 9)
            larg = 0.10 * np.cos(t)
            q = np.stack([np.full(9, r(alta)), larg, alta - 0.02 + 0.11 * np.sin(t)], 1)
            g = np.array([[math.cos(lato), math.sin(lato), 0], [-math.sin(lato), math.cos(lato), 0], [0, 0, 1]])
            filo(can, posa(q @ g), 0.012, colore=c * 0.9)


def ciotola(can, posa, raggio=0.13, alta=0.08, colore=(0.60, 0.45, 0.31), pieno=None):
    tornito(can, [(raggio * 0.45, 0), (raggio * 0.55, 0.004), (raggio * 0.85, alta * 0.5), (raggio, alta), (raggio * 0.93, alta),
                  (raggio * 0.78, alta * 0.5), (raggio * 0.4, alta * 0.2), (0.0, alta * 0.2)], posa, "legno", np.asarray(colore) * can.a_caso(0.85, 1.1), 20)
    if pieno is not None:
        tornito(can, [(raggio * 0.90, alta * 0.78), (raggio * 0.5, alta * 1.0), (0.0, alta * 1.15)], posa, "pietra", pieno, 16)


def banco(can, posa, lungo, largo=0.8, alto=0.9):
    """Banco da lavoro pesante: piano di quattro assi, gambe squadrate, traverse. Locale: x lungo, y largo."""
    n, x = 4, can.a_caso
    for i in range(n):
        w = largo / n
        blocco(can, "legno", (lungo + x(-0.02, 0.02), w - 0.006, 0.07), lambda p, i=i, w=w: posa(p + (0, i * w, alto - 0.07)),
               0.010, 0.35, 0.0015, 0.004, BRUNO * x(0.95, 1.25), fibra=0)
    coppie = max(2, int(round(lungo / 1.6)) + 1)
    assi = np.linspace(0.22, lungo - 0.22, coppie)
    for u in assi:
        for v in (0.10, largo - 0.10):
            blocco(can, "legno", (0.12, 0.12, alto - 0.07), lambda p, u=u, v=v: posa(p + (u - 0.06, v - 0.06, 0)), 0.01, 0.3, 0.0015, 0.004,
                   BRUNO * x(0.75, 0.95), fibra=2)
        blocco(can, "legno", (0.10, largo - 0.06, 0.10), lambda p, u=u: posa(p + (u - 0.05, 0.03, alto - 0.17)), 0.01, 0.3, 0.001, 0.003, BRUNO * 0.8, fibra=1)
    blocco(can, "legno", (assi[-1] - assi[0], 0.08, 0.10), lambda p: posa(p + (assi[0], largo / 2 - 0.04, 0.18)), 0.01, 0.35, 0.001, 0.004, BRUNO * 0.85, fibra=0)


def pesce(can, posa, lungo=0.42, scaglie=False):
    """Merluzzo appoggiato sul fianco: dorso bruno a macchie, ventre chiaro, pinne, occhio e branchia. La testa sta in x = 0.

    `scaglie`: maglia fitta con le file di scaglie e la linea laterale, per i pesci che si guardano da vicino."""
    t = np.array([0, 0.03, 0.08, 0.14, 0.20, 0.23, 0.30, 0.38, 0.47, 0.57, 0.67, 0.77, 0.86, 0.92])
    r = np.array([0.018, 0.052, 0.082, 0.103, 0.116, 0.112, 0.120, 0.118, 0.106, 0.086, 0.062, 0.042, 0.028, 0.026])
    n = 14
    if scaglie:
        fitte = np.unique(np.r_[t, np.linspace(0.24, 0.92, 58)])
        t, r, n = fitte, np.interp(fitte, [0, 0.03, 0.08, 0.14, 0.20, 0.23, *t[6:]], [0.010, 0.034, 0.064, 0.090, 0.108, 0.111, *r[6:]]), 40
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    T, A = np.meshgrid(t, a, indexing="ij")
    R = np.repeat(r[:, None], n, 1)
    curva = 0.03 * np.sin(T * 3.0)
    X = T + (0.035 * np.exp(-((T - 0.23) / 0.05) ** 2) * (np.abs(np.sin(A)) - 0.5) if scaglie else 0)  # l'opercolo è un arco
    p = np.stack([X, np.cos(A) * R + curva, np.maximum(0.004, 0.55 * R + np.sin(A) * R * 0.55)], -1).reshape(-1, 3)
    dorso = np.clip(0.5 + 0.75 * np.cos(A), 0, 1).ravel()
    macchie = np.clip(onda(p * 1.0, int(can.caso.integers(1 << 30)), 0.10), 0, 1) * dorso
    c = np.array([0.70, 0.68, 0.61]) * (1 - dorso[:, None]) + np.array([0.40, 0.37, 0.27]) * dorso[:, None]
    c = c * (1 - (0.20 if scaglie else 0.45) * macchie[:, None])
    if scaglie:
        file, riga = np.meshgrid(np.arange(len(t)), np.arange(n), indexing="ij")
        orlo = np.where((T > 0.24) & (T < 0.90), 0.93 + 0.12 * ((file + riga) % 2), 1.0)
        orlo *= np.where((np.abs(A - 1.25) < 0.09) & (T > 0.25), 1.30, 1.0)  # la linea laterale, chiara sul merluzzo
        orlo *= 0.86 + 0.14 * np.clip((T - 0.14) / 0.10, 0, 1)  # il capo è appena più scuro
        c = c * orlo.ravel()[:, None]
    c[(np.abs(T.ravel() - 0.23) < 1e-6)] *= 0.45  # la fessura della branchia
    c[(T.ravel() == 0)] *= 0.45  # la bocca
    m = len(t)
    f = np.array([[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)])
    can.aggiungi("pesce", posa(p * lungo), f, p[f][:, :, :2], c)
    alto = 0.066
    occhio = -0.022 if scaglie else 0.0  # il muso sottile è più basso

    def pinna(punti, tinta):
        q = np.array(punti, float) * lungo
        k = [[0, i, i + 1, i + 1] for i in range(1, len(q) - 1)]
        k = [g[:3] for g in k]
        if scaglie:  # si vedono da tutte e due le parti
            k += [[i + len(q) for i in g[::-1]] for g in k]
            q = np.r_[q, q]
        can.aggiungi("pesce", posa(q), k, [[(0, 0)] * 3] * len(k), tinta, False)

    bruno = (0.36, 0.33, 0.25)
    for x0, x1, h in ((0.27, 0.42, 0.075), (0.45, 0.62, 0.060), (0.65, 0.78, 0.045)):  # tre dorsali
        y = lambda x: np.interp(x, t, r) + 0.03 * math.sin(x * 3) - 0.012
        pinna([(x0, y(x0), alto * 0.8), (x0 + (x1 - x0) * 0.3, y(x0) + h, 0.03), (x0 + (x1 - x0) * 0.7, y(x1) + h * 0.7, 0.025), (x1, y(x1), alto * 0.5)], bruno)
    for x0, x1, h in ((0.46, 0.62, 0.050), (0.65, 0.77, 0.040)):  # due anali
        y = lambda x: -np.interp(x, t, r) + 0.03 * math.sin(x * 3) + 0.012
        pinna([(x0, y(x0), alto * 0.6), (x1, y(x1), alto * 0.4), (x0 + (x1 - x0) * 0.6, y(x1) - h * 0.8, 0.02), (x0 + (x1 - x0) * 0.25, y(x0) - h, 0.02)], (0.48, 0.45, 0.36))
    pinna([(0.25, 0.0, 0.130), (0.30, 0.028, 0.128), (0.40, 0.030, 0.118), (0.38, -0.02, 0.120)], (0.42, 0.38, 0.28))
    pinna([(0.90, 0.030, 0.02), (1.03, 0.095, 0.014), (1.00, 0.012, 0.018), (1.03, -0.075, 0.014), (0.90, -0.018, 0.02)], bruno)
    for raggio, z, tinta in ((0.021, 0.118, (0.62, 0.56, 0.36)), (0.013, 0.121, (0.05, 0.05, 0.05))):
        q = [((0.115 if scaglie else 0.095) + math.cos(b) * raggio, 0.030 + math.sin(b) * raggio, z + occhio) for b in a]
        pinna(q, tinta)


def rete(can, posa, larga=2.4, alta=1.45, maglia=0.085, colore=(0.74, 0.58, 0.36)):
    """Rete raccolta su due pioli: ricade in un festone profondo e finisce in due ciuffi. Locale: x, y dentro il muro, z dal piolo."""
    c = np.asarray(colore)

    def sta(u, v):
        """u lungo la cima da un piolo all'altro, v dalla cima al lembo di sotto."""
        t = 2 * u - 1
        catena = 1 - t * t
        x = t * larga / 2 * (1 - 0.13 * v * catena)
        z = -catena * alta * (0.26 + 0.74 * v) - 0.10 * v * (1 - catena)
        y = -0.06 - (0.05 + 0.05 * np.sin(u * 23 + v * 3)) * catena * (0.3 + v) - 0.03 * np.sin(v * 9 + u * 4) * catena
        return np.stack([x, y, z], -1)

    nu, nv = int(larga * 1.35 / maglia), int(alta * 0.8 / maglia)
    for verso in (1, -1):
        for i in range(-nv, nu + nv + 1):
            v = np.linspace(0, 1, nv + 1)
            u = (i + verso * v * nv) / nu
            dentro = (u >= -1e-6) & (u <= 1 + 1e-6)
            if dentro.sum() > 1:
                filo(can, posa(sta(u[dentro], v[dentro])), 0.0055, colore=c * can.a_caso(0.75, 1.12), k=3)
    u = np.linspace(0, 1, 36)
    for v, grosso in ((0, 0.013), (1, 0.011)):
        filo(can, posa(sta(u, 0 * u + v)), grosso, colore=c * 0.85)
    for k in np.linspace(0.08, 0.92, 11):  # sugheri sulla cima
        q = sta(np.array([k]), np.array([0.0]))[0]
        tornito(can, [(0, -0.04), (0.028, -0.034), (0.036, 0), (0.028, 0.034), (0, 0.04)],
                lambda p, q=q: posa(p[:, [2, 1, 0]] * (1, -1, 1) + q + (0, -0.012, -0.01)), "legno", (0.78, 0.60, 0.42), 10)
    for lato in (-1, 1):  # il piolo, il giro di cima e il ciuffo di rete raccolta che pende
        q = np.array([lato * larga / 2, -0.06, 0.0])
        tornito(can, [(0.0, 0.17), (0.020, 0.17), (0.024, -0.08)], lambda p, q=q: posa(np.stack([p[:, 0], -p[:, 2], p[:, 1] - 0.012], 1) + q), "legno", BRUNO * 0.8, 9)
        for i in range(16):
            t = np.linspace(0, 1, 7)
            a, r = can.a_caso(0, 6.3), can.a_caso(0.02, 0.055)
            fine = can.a_caso(0.42, 0.62)
            gonfia = r * (0.45 + np.sin(t * math.pi * 0.85))
            filo(can, posa(np.stack([q[0] + np.cos(a + t) * gonfia, q[1] - 0.02 + np.sin(a + t) * gonfia * 0.7, -t * fine], 1)), 0.006,
                 colore=c * can.a_caso(0.7, 1.1), k=3)
        for h in (0.06, 0.20):
            anello(can, q + (0, -0.02, -h), 0.034, 0.010, lambda p, q=q, h=h: posa((p - q - (0, -0.02, -h))[:, [0, 2, 1]] + q + (0, -0.02, -h)), "corda", c * 0.7, 12, 5)


def scatola(can, x0, x1, y0, y1, z0, z1):
    """Scatola semplice che il giocatore non vede: getta l'ombra al posto di centinaia di pietre."""
    p = np.array([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], float)
    f = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    can.aggiungi("ombra", p, f, np.zeros((6, 4, 2)), (1, 1, 1), False)


# ---------------------------------------------------------------- i pochi danni del porto, ognuno con un motivo

import danni  # noqa: E402

Cantiere.finisci = danni.avvolgi_finisci(Cantiere.finisci, blocco)
blocco = danni.avvolgi(blocco)
