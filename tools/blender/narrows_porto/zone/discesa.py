"""La discesa agli scogli: tre rampe di gradini, i muri che le reggono, i due ripiani e la rupe in cui sono intagliate.

    python3 discesa.py CARTELLA_GLB CARTELLA_TRES

Scrive discesa.glb e discesa_piante.tres. Le misure sono quelle dei pezzi grigi di `zone.relitto()`, che restano a fermare Wren.

Chi la usa: chi va alla secca a raccogliere cozze, legname e quello che il mare lascia della nave. Chi la regge: la roccia, tagliata a
terrazze; di muratura e' solo il parapetto, che nasce dalla roccia e segue i gradini. Piu' si scende, piu' il mare l'ha rovinata:
la rampa alta e' di lastre di scisto, posate da chi teneva la vedetta; quella di mezzo e' scavata nella rupe, consumata nel mezzo; quella
bassa e' di arenaria mangiata dal sale, con le alghe sui primi gradini e qualche pietra rimessa. La fune corre negli anelli dalla parte
della rupe, dove si tiene la mano; in basso il ferro e' marcito e la fune non c'e' piu'. L'acqua dei ripiani esce dai beccucci, sul vuoto.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import cengia  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import rupe_strati as st  # noqa: E402
import vedetta  # noqa: E402
from corderia import CENERE, corda, costruisci, giri  # noqa: E402
from gru_ruota import FERRO  # noqa: E402
from innesta import fetta, leggi  # noqa: E402
from orti import sasso  # noqa: E402
from rupe_strati import frattale, rumore, sfuma  # noqa: E402

pv.LATI.setdefault("rupe", 2.0)
EST, OVEST, PEDATA, GRADINI = -36.0, -48.04, 0.28, 44
SECCA, BASSO, ALTO, CIMA = 0.5, 8.0, 15.5, 23.0
ALZATA = 7.5 / GRADINI
PENDIO = ALZATA / PEDATA
FONDO = -6.0
MODELLI = [QUI.parents[3] / f"assets/art/environments/narrows_porto/{n}.glb" for n in ("discesa", "discesa_terra", "vedetta_terra")]
_SODO = None
RUPE_IN_CIMA = 22.4
# nome: bordo sud, bordo nord, quota ai piedi, verso della salita (1 = a levante)
RAMPE = {"alta": (47.3, 49.7, ALTO, 1), "media": (44.4, 46.8, BASSO, -1), "bassa": (41.5, 43.9, SECCA, 1)}
PONENTE, LEVANTE = (-50.84, OVEST + 0.02, 44.4, 49.7), (EST - 0.02, -33.2, 41.5, 46.8)
ROTTI = {("alta", 5): 0.20, ("media", 3): 0.26, ("bassa", 6): 0.30, ("bassa", 2): 0.16}  # dove il parapetto ha perso la copertina
RIFATTI = {("alta", 2), ("media", 6), ("bassa", 4)}  # la copertina nuova, di un'altra pietra


def lungo(rampa, x):
    """Metri percorsi dal piede della rampa."""
    return (np.asarray(x, float) - OVEST) if RAMPE[rampa][3] > 0 else (EST - np.asarray(x, float))


def filo(rampa, x):
    """La linea degli spigoli interni dei gradini."""
    return RAMPE[rampa][2] + np.clip(lungo(rampa, x), 0, EST - OVEST) * PENDIO


def salmastro(p):
    """In basso l'acqua arriva a ogni mareggiata: pietra scura e verde. Piu' su asciuga."""
    spruzzo = p[:, 2] + 0.5 * pv.onda(p, 61, 0.7)
    alga = (1 - sfuma(spruzzo, 0.7, 1.9))[:, None]
    bagna = (1 - sfuma(spruzzo, 1.2, 4.2))[:, None]
    return (1 - 0.30 * bagna) * (1 - alga * (0.42, 0.26, 0.55))


# ---------------------------------------------------------------- gradini

def gradini(c, rampa, materiali, pezzi, mossi=0.004, rotti=(), nuovi=(), consumo=(0.006, 0.018), tondo=0.016, verde=0.15):
    """Quarantaquattro gradini pieni, ognuno infilato sotto quello dopo. Il mezzo e' piu' basso, dove passano tutti."""
    y0, y1, base, verso = RAMPE[rampa]
    largo, fondo, spesso = y1 - y0 + 0.10, PEDATA + 0.07, 0.34
    for k in range(1, GRADINI + 1):
        n = pezzi if isinstance(pezzi, int) else int(c.caso.integers(pezzi[0], pezzi[1] + 1))
        tagli = np.r_[0, np.sort(np.linspace(0, largo, n + 1)[1:-1] + c.caso.uniform(-0.22, 0.22, n - 1)), largo] if n > 1 else np.array([0, largo])
        for j, (a, b) in enumerate(zip(tagli[:-1], tagli[1:])):
            giu, gira = c.a_caso(-mossi, mossi * 0.5), c.a_caso(-0.012, 0.012) if n > 1 else 0.0
            angolo = (k, j) in rotti
            seme = int(c.caso.integers(1 << 30))

            def porta(p, a=a, b=b, giu=giu, gira=gira, angolo=angolo, seme=seme, k=k):
                v, u = a + p[:, 1] + 0.004, (k - 1) * PEDATA - 0.030 + p[:, 0]
                u = u + gira * (p[:, 1] - (b - a) / 2)
                sopra = np.clip((p[:, 2] - spesso + 0.10) / 0.10, 0, 1)
                orlo = np.clip(1 - p[:, 0] / 0.18, 0, 1)
                uso = np.exp(-((v - largo / 2) / 0.62) ** 2)
                z = base + k * ALZATA - spesso + p[:, 2] + 0.014 + giu * sopra - sopra * uso * (consumo[0] + consumo[1] * orlo)
                u = u + sopra * orlo * uso * consumo[1] * 0.7
                if angolo:  # lo spigolo che e' saltato via
                    d = np.sqrt((p[:, 0] / 0.13) ** 2 + ((p[:, 1] - (b - a) * 0.93) / 0.24) ** 2 + ((p[:, 2] - spesso) / 0.11) ** 2)
                    via = np.exp(-d ** 2) * (1 + 0.4 * rumore(p, 9.0, seme % 97))
                    u, z = u + 0.09 * via, z - 0.085 * via
                x = OVEST + u if verso > 0 else EST - u
                y = y0 - 0.05 + v if verso > 0 else y1 + 0.05 - v
                return np.stack([x, y, z], 1)

            m = nuovi[(k, j)] if (k, j) in nuovi else materiali[int(c.caso.integers(len(materiali)))]
            tinta = np.array([0.88, 0.85, 0.79]) * c.a_caso(0.90, 1.05) if m == "rupe" else pv.tinta_pietra(c, c.a_caso(0.86, 1.04))
            pv.blocco(c, m, (fondo, b - a - 0.008, spesso), porta, tondo * c.a_caso(0.8, 1.3), 0.09, 0.0025, 0.007, tinta, senza=((2, 0), (0, 1)), dentro=0.25,
                      muschio=verde * c.a_caso(0, 1))
        if not orti.LONTANO and c.caso.random() < verde * 1.6:  # il muschio sta negli angoli, dove non si passa
            lato = c.caso.random() < 0.5
            u = k * PEDATA - 0.05
            pv.cuscino(c, (OVEST + u if verso > 0 else EST - u, (y0 + 0.07) if lato else (y1 - 0.06), base + k * ALZATA + 0.004), c.a_caso(0.035, 0.075), lungo_y=c.a_caso(1.0, 2.0))


def smorza(c):
    """L'arenaria di qui e' piu' grigia di quella della vedetta: il sale e il vento le hanno tolto il giallo."""
    c.parti["arenaria"] = [(p, f, uv, np.asarray(col) * (0.86, 0.90, 1.02), l) for p, f, uv, col, l in c.parti["arenaria"]]


def rampa_alta(c):
    """Lastre di scisto con qualche pezzo di pietra di campo."""
    gradini(c, "alta", ("scisto",) * 3 + ("lastra",) * 3 + ("pietra_licheni",), (2, 3), 0.005, {(7, 1), (19, 0), (33, 1)}, {(12, 0): "arenaria", (28, 1): "arenaria"}, (0.004, 0.012), verde=0.22)


def rampa_media(c):
    """Intagliata nella rupe: nessuna giunta, spigoli tondi, una conca in mezzo a ogni pedata. Due gradini franati sono stati rifatti."""
    gradini(c, "media", ("rupe",), 1, 0.002, {(9, 0), (22, 0), (37, 0)}, {(16, 0): "arenaria", (17, 0): "arenaria"}, (0.010, 0.026), 0.030, 0.12)


def rampa_bassa(c):
    """Arenaria mangiata dal sale; i primi gradini sono verdi, qualcuno e' stato rimesso in scisto."""
    gradini(c, "bassa", ("arenaria",) * 7 + ("scisto",), (2, 3), 0.006, {(5, 0), (8, 1), (13, 0), (14, 1), (26, 0)}, {(4, 1): "pietra_licheni", (21, 0): "scisto"}, (0.007, 0.022), 0.028, 0.10)
    smorza(c)
    orti.tingi(c, salmastro)


# ---------------------------------------------------------------- parapetti

def scelta(rampa):
    """Di che cosa e' fatto il muro: la pietra viene da quello che c'e' li' attorno."""
    pesi = {"alta": (0.24, 0.86), "media": (0.16, 0.90), "bassa": (0.12, 0.58)}[rampa]  # scisto, pietra di licheni, il resto arenaria
    return lambda caso: (lambda k: "scisto" if k < pesi[0] else "pietra_licheni" if k < pesi[1] else "arenaria")(caso.random())


def parapetto(c, rampa):
    """Otto pezzi a gradoni. Sotto spunta dalla roccia, la testa di ogni gradone e' di pietre passanti."""
    y0, _, base, verso = RAMPE[rampa]
    mezzo, passo = y0 - 0.25, (EST - OVEST) / 8
    come = dict(pezzo=(0.22, 0.72), corso=(0.14, 0.30), passo=0.30, spesso=0.15, sporge=0.020, sporco=0.12, storto=0.020)
    tinta = salmastro if rampa == "bassa" else None
    for i in range(8):  # 0 in cima
        alta = base + 7.5 - 7.5 * i / 8
        da = EST - (i + 1) * passo if verso > 0 else OVEST + i * passo
        a_ = da + passo
        cima, manca = alta + 1.0 - 0.085, ROTTI.get((rampa, i), 0)
        sotto = alta - 0.94 - 0.28
        alto = cima - sotto
        seme = int(c.caso.integers(1 << 20))
        su = None
        if manca:
            su = lambda x, m=manca, s=seme: alto - m * sfuma(np.sin(x / passo * math.pi), 0.1, 0.8) * (0.75 + 0.25 * np.sin(x * 9 + s))
        muschio = lambda z: 0.10 + 0.30 * math.exp(-max(z - 0.4, 0) / 0.4)
        da_qui = {m: len(v) for m, v in c.parti.items()}
        kw = come | dict(cima=su, scelta=scelta(rampa), tinta=tinta, muschio=muschio)
        vedetta.muratura(c, passo, alto, vedetta.verso("sud", da, mezzo - 0.25, sotto), **kw)
        vedetta.muratura(c, passo, alto, vedetta.verso("nord", a_, mezzo + 0.25, sotto), **(kw | (dict(cima=(lambda x, f=su: f(passo - x))) if su else {})))
        for m, v in c.parti.items():  # le pietre che la roccia e i gradini nascondono del tutto
            v[da_qui.get(m, 0):] = [q for q in v[da_qui.get(m, 0):] if len(q[1]) > 40 and not q[4] or q[0][:, 2].max() > filo(rampa, q[0][:, 0].mean()) - 0.04]
        # la testa, dal lato basso
        x, s = (da, 1) if verso > 0 else (a_, -1)
        piede = sotto if i < 7 else base - 0.15
        for k, (a, b) in enumerate(zip(*(lambda t: (t[:-1], t[1:]))(pv.corsi(c, cima - piede, 0.17, 0.30)))):
            l = (0.44 if k % 2 else 0.27) * c.a_caso(0.88, 1.12)
            sasso(c, (x + s * (l / 2 - 0.022), mezzo + c.a_caso(-0.008, 0.008), piede + a), (l, 0.545, b - a - 0.010), c.a_caso(-0.012, 0.012), 0, "arenaria" if c.caso.random() < 0.75 else "scisto",
                  c.a_caso(0.84, 1.04), 0.13, 0.15)
        if manca:  # il cuore del muro: pietrisco e terra, dove la copertina e' caduta
            for _ in range(4 if orti.LONTANO else 20):
                t = c.a_caso(0.16, 0.84) * passo
                g = c.a_caso(0.09, 0.20)
                sasso(c, (da + t, mezzo + c.a_caso(-0.13, 0.13), sotto + float(su(np.array([t]))[0]) - 0.07), (g * 1.3, g, g * 0.75), c.a_caso(0, 6.28), c.a_caso(-0.3, 0.3), "pietra_licheni" if c.caso.random() < 0.6 else "scisto",
                      c.a_caso(0.70, 0.95), 0.32, 0.35)
        t = 0.0
        while t < passo - 0.01:  # le lastre in cima
            w = c.a_caso(0.38, 0.80)
            w = passo - t if passo - t - w < 0.26 else w
            if manca and 0.14 * passo < t + w / 2 < 0.86 * passo:
                t += w
                continue
            rifatta = (rampa, i) in RIFATTI
            sasso(c, (da + t + w / 2, mezzo + c.a_caso(-0.012, 0.012), cima - 0.004), (w - 0.012, 0.5 + c.a_caso(0.05, 0.10), 0.088), c.a_caso(-0.015, 0.015), c.a_caso(-0.020, 0.020),
                  "arenaria" if rifatta or rampa == "bassa" and c.caso.random() < 0.7 else "scisto", 1.08 if rifatta else c.a_caso(0.84, 1.03), 0.25, 0.10 if rifatta else 0.35)
            t += w
    smorza(c)
    if rampa == "bassa":
        orti.tingi(c, salmastro)


# ---------------------------------------------------------------- ripiani e fune

def lastrico(c, dove, z, tipi, chiara):
    a = pv.Cantiere(int(c.caso.integers(1 << 30)))
    x0, x1, y0, y1 = dove
    orlo = lambda x, y: 0.05 + 0.7 * math.exp(-min(x - x0, x1 - x, y - y0, y1 - y) / 0.22)
    pv.lastricato(a, x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z + 0.012, (0.46, 0.86), (0.55, 1.30), 0.10, chiara, muschio=orlo)
    for m, v in a.parti.items():
        for p, f, uv, col, l in v:
            n = tipi[int(a.caso.integers(len(tipi)))] if m == "lastra" else m
            c.parti[n].append((p, f, uv * pv.LATI[m] / pv.LATI[n], col, l))
    smorza(c)


def beccuccio(c, dove, verso):
    """Una pietra scavata a canale, che passa sotto il parapetto e porta l'acqua lontano dal muro."""
    x, y, z = dove
    for m, d in (((0.62, 0.30, 0.07), (0, 0, -0.10)), ((0.60, 0.085, 0.10), (0, -0.108, -0.045)), ((0.60, 0.085, 0.10), (0, 0.108, -0.045))):
        sasso(c, (x + verso * 0.16 + d[0], y + d[1], z + d[2]), m, c.a_caso(-0.02, 0.02), 0, "arenaria", 0.80, 0.18, 0.45)


def ripiano_ponente(c):
    lastrico(c, PONENTE, ALTO, ("scisto", "scisto", "scisto", "arenaria"), 0.92)
    beccuccio(c, (PONENTE[0], 46.9, ALTO - 0.10), -1)


def ripiano_levante(c):
    lastrico(c, LEVANTE, BASSO, ("arenaria", "arenaria", "scisto", "pietra_licheni"), 0.88)
    beccuccio(c, (LEVANTE[1], 44.3, BASSO - 0.10), 1)


def roccia_finita():
    """Gradini e rupe come stanno nel modello del gioco: e' li' che i ferri devono entrare."""
    global _SODO
    if _SODO is None:
        v, f = [], []
        for file in MODELLI:
            g, corpo = leggi(file)
            for nodo in g["nodes"]:
                if "mesh" not in nodo or nodo["name"].startswith(("Lontano", "Fune")):
                    continue
                for p in g["meshes"][nodo["mesh"]]["primitives"]:
                    q, k = (np.frombuffer(fetta(g, corpo, i)[0], t) for i, t in ((p["attributes"]["POSITION"], "<f4"), (p["indices"], "<u4" if g["accessors"][p["indices"]]["componentType"] == 5125 else "<u2")))
                    q = q.reshape(-1, 3)
                    f.append(k.reshape(-1, 3).astype(int) + sum(map(len, v)))
                    v.append(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1))
        _SODO = BVHTree.FromPolygons(np.concatenate(v).tolist(), np.concatenate(f).tolist())
    return _SODO


def ferro_della_fune(c, anello, colore):
    """Chi regge l'anello. Con la parete a portata, un arpione che ci entra di 12 cm, con la malta attorno; dove la roccia e' piu'
    bassa o piu' indietro, un piantone di ferro quadro impiombato nel gradino, con l'occhio in cima."""
    x, y, z = anello
    lati = 4 if orti.LONTANO else 7
    _, _, _, quanto = roccia_finita().ray_cast(Vector((x, y, z + 0.045)), Vector((0, 1, 0)), 0.42)
    if quanto is not None:
        fondo = y + quanto
        pv.filo(c, [(x, fondo + 0.12, z + 0.045), (x, fondo - 0.02, z + 0.045), (x, y - 0.012, z + 0.050)], 0.013, "ferro", colore, lati)
        if not orti.LONTANO:
            sasso(c, (x, fondo + 0.012, z + 0.045), (0.085, 0.05, 0.075), c.a_caso(0, 0.6), 0, "arenaria", 1.02, 0.45)
        return
    py = y + 0.075
    terra = roccia_finita().ray_cast(Vector((x, py, z + 0.3)), Vector((0, 0, -1)), 3.0)[0]
    assert terra is not None, f"sotto l'anello {x:.2f} non c'e' niente"
    blocco = (x - 0.014, py - 0.014, terra.z - 0.12), (0.028, 0.028, z + 0.055 - terra.z + 0.12)
    pv.blocco(c, "ferro", blocco[1], lambda p: p + np.array(blocco[0]), 0.004, 0.5, 0.0, 0.001, np.asarray(colore) * 1.1)
    pv.filo(c, [(x, py, z + 0.045), (x, y + 0.03, z + 0.048), (x, y - 0.012, z + 0.050)], 0.012, "ferro", colore, lati)
    sasso(c, (x, py, terra.z + 0.004), (0.11, 0.10, 0.034), c.a_caso(0, 0.6), 0, "scisto", 0.55, 0.5)  # il piombo colato nel foro


def fune(c, rampa, quanti, fino, salta=()):
    """Anelli di ferro murati nella roccia, uno ogni due metri scarsi; la fune ci passa dentro e fa pancia. `fino`: l'ultimo che la porta."""
    y0, y1, base, verso = RAMPE[rampa]
    y = y1 - 0.13
    punti = []
    for i in range(quanti):
        u = 0.5 + (EST - OVEST - 1.0) * (1 - i / (quanti - 1))
        x, z = (OVEST + u if verso > 0 else EST - u), base + u * PENDIO + 0.98
        punti.append((x, y, z))
        if i in salta:
            continue
        ruggine = FERRO * (1, 0.72, 0.52) * 1.5 if rampa == "bassa" else FERRO
        ferro_della_fune(c, (x, y, z), ruggine)
        a = np.linspace(0, 2 * math.pi, 9 if orti.LONTANO else 22)
        pende = 0.0 if i <= fino else 0.022
        pv.filo(c, np.stack([np.full(len(a), x), y + np.sin(a) * 0.040, z - pende + np.cos(a) * 0.046], 1), 0.0075, "ferro", ruggine, 4 if orti.LONTANO else 6)
    for a, b in zip(punti[:fino], punti[1:fino + 1]):
        a, b = np.array(a), np.array(b)
        t = np.linspace(0, 1, 5 if orti.LONTANO else 10)[:, None]
        corda(c, a + (b - a) * t - np.array([0, 0, 1]) * (0.030 + 4 * 0.10 * c.a_caso(0.7, 1.2) * t * (1 - t)), 0.0155, CENERE * 1.05)
    for k in (0, fino):  # i due capi sono annodati al loro anello
        x, y, z = punti[k]
        giri(c, (x + 0.07 * verso * (1 if k == 0 else -1), y, z - 0.045), (1, 0, 0.0), 0.017, 0.009, 4, CENERE)
    if fino < quanti - 1:  # qui e' stata tagliata: il pezzo che resta pende
        x, y, z = punti[fino]
        t = np.linspace(0, 1, 5 if orti.LONTANO else 14)
        corda(c, np.stack([x - verso * (0.03 + 0.05 * np.sin(t * 3)), y - 0.01 + 0.02 * np.sin(t * 5), z - 0.05 - 0.62 * t], 1), 0.0150, CENERE * 0.85)


# ---------------------------------------------------------------- la rupe

def cuneo(bm, y0, y1, punti):
    """Un prisma lungo y col profilo (x, z)."""
    a, b = ([bm.verts.new((x, y, z)) for x, z in punti] for y in (y0, y1))
    n = len(punti)
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(n):
        bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))


def rupe():
    """Un solo pezzo di roccia tagliato a terrazze. Dove si cammina resta al filo del grigio, verso il mare si gonfia e si spezza."""
    bm = bmesh.new()
    for nome, (y0, y1, base, verso) in RAMPE.items():
        z0, z1 = (base, base + 7.5) if verso > 0 else (base + 7.5, base)
        cuneo(bm, y0 - 0.46, y1 + 0.3, [(OVEST, FONDO), (EST, FONDO), (EST, z1 - 0.22), (OVEST, z0 - 0.22)])
        cuneo(bm, y0 - 0.46, y0 - 0.02, [(OVEST, FONDO), (EST, FONDO), (EST, z1 + 0.10), (OVEST, z0 + 0.10)])
    cengia.cubo(bm, PONENTE[0] + 0.03, OVEST + 0.3, 44.13, 50.2, FONDO, ALTO - 0.05)
    cengia.cubo(bm, EST - 0.3, LEVANTE[1] - 0.03, 41.23, 47.4, FONDO, BASSO - 0.05)
    cengia.cubo(bm, EST - 0.3, -27.9, 47.23, 51.0, FONDO, CIMA - 0.12)
    v = [(OVEST - 3, 49.75), (EST, 49.75), (EST, 50.6), (-30, 50.6), (-32, 55), (-45, 54)]
    giu, su = ([bm.verts.new((x, y, z)) for x, y in v] for z in (FONDO, RUPE_IN_CIMA))
    bm.faces.new(giu)
    bm.faces.new(su)
    for i in range(6):
        bm.faces.new((giu[i], giu[(i + 1) % 6], su[(i + 1) % 6], su[i]))
    me = cengia.pelle(bm, 0.12)
    p, n = st.leggi(me)
    x, z, y = p[:, 0], p[:, 1], -p[:, 2]
    # di quanto puo' uscire e rientrare in ogni punto
    dentro, esce = np.full(len(p), -0.80), 0.25 + 0.75 * sfuma(16.0 - z, 0, 9)
    corsia = (x > OVEST - 0.3) & (x < EST + 0.3)
    for nome, (y0, y1, base, verso) in RAMPE.items():
        q = filo(nome, x)
        fuori = (np.abs(y - (y0 - 0.46)) < 0.25) & corsia  # la faccia sotto il parapetto, verso sud
        attacco = 1 - sfuma(q - z, 0.5, 2.2)  # il muro ci poggia sopra: qui la roccia lo segue
        sotto_i_piedi = SECCA if nome == "bassa" else filo({"alta": "media", "media": "bassa"}[nome], x)  # chi cammina accanto non deve sbatterci
        dentro = np.where(fuori, np.maximum(dentro, -0.95 + 0.96 * attacco), dentro)
        esce = np.where(fuori, np.minimum(esce, 0.10 + 0.45 * (1 - attacco) * sfuma(z - sotto_i_piedi, 2.0, 3.6)), esce)
        parete = (np.abs(y - (y1 + 0.02)) < 0.30) & corsia & (z > q - 0.4)  # la parete accanto a chi scende
        vicino = 1 - sfuma(z - q, 1.9, 3.4)
        esce = np.where(parete, np.minimum(esce, 0.05 + 0.20 * (1 - vicino)), esce)
        dentro = np.where(parete, np.maximum(dentro, -0.50), dentro)
    for (x0, x1, y0, y1), q in ((PONENTE, ALTO), (LEVANTE, BASSO)):
        qui = (x > x0 - 0.3) & (x < x1 + 0.3) & (y > y0 - 0.5) & (y < y1 + 0.3)
        orlo = qui & (z < q + 0.2)
        k = 1 - sfuma(q - z, 0.6, 2.6)
        dentro, esce = np.where(orlo, np.maximum(dentro, -0.45 + 0.44 * k), dentro), np.where(orlo, np.minimum(esce, 0.05 + 1.0 * (1 - k)), esce)
        parete = qui & (z >= q - 0.1)
        dentro, esce = np.where(parete, np.maximum(dentro, -0.22), dentro), np.where(parete, np.minimum(esce, 0.05 + 0.2 * sfuma(z - q, 1.9, 3.4)), esce)
    secca = (np.abs(y - 41.04) < 0.3) & (z > 0) & (z < 3.0)
    esce = np.where(secca, np.minimum(esce, 0.08), esce)

    forma, fuori, _ = st.rilievo(p, n, rumore, frattale)
    lato = sfuma(1 - np.abs(n[:, 1]), 0.3, 0.8)
    piatta = n * (1, 0, 1)
    piatta /= np.maximum(np.linalg.norm(piatta, axis=1), 0.2)[:, None]
    gonfia = 0.55 * rumore(p, 0.16, 71) + 0.30 * sfuma(13 - z, 0, 14)  # verso il mare il piede si allarga
    conto = 0.6 * fuori + 0.5 * forma + np.where(esce > 0.4, gonfia, 0.25 * rumore(p, 0.35, 76))
    spinta = dentro + (esce - dentro) * (0.5 + 0.5 * np.tanh((conto - 0.02) / 0.36))  # schiacciato, mai tagliato: un taglio netto farebbe pareti lisce
    q = p + piatta * (spinta * lato)[:, None]
    piano = sfuma(n[:, 1], 0.4, 0.8)
    cresta = z > RUPE_IN_CIMA - 0.4
    ciglio = np.minimum.reduce([55 - y - (x + 45) * -0.077, 49.75 + 5.2 - y, (x + 51) * 0.8]) + 0.45 * rumore(p, 0.7, 77)
    q[:, 1] += piano * np.where(cresta & (y > 49.8), 0.07 * rumore(p, 0.8, 72) + 0.03 * rumore(p, 2.6, 73) - 0.05, 0.035 * rumore(p, 2.2, 74))
    angolo = np.exp(-(((x + 51) / 1.6) ** 2 + ((y - 49.7) / 0.8) ** 2))  # lo spigolo di ponente, il piu' esposto, e' gia' venuto giu'
    q[:, 1] -= sfuma(z, 19.5, RUPE_IN_CIMA) * (0.80 * (1 - sfuma(ciglio, 0.0, 1.4)) * (y > 49.8) + 1.3 * angolo)
    me.vertices.foreach_set("co", cengia.blender(q).ravel())

    def via(g):
        gx, gz, gy = g[:, 0], g[:, 1], -g[:, 2]
        no = gz < FONDO + 0.5
        for nome, (y0, y1, base, verso) in RAMPE.items():
            no |= (gy > y0 + 0.25) & (gy < y1 - 0.25) & (gx > OVEST + 0.3) & (gx < EST - 0.3) & (np.abs(gz - filo(nome, gx)) < 0.5)
        return no | (gx > -32.4) & (gy > 48.3)

    st.togli(me, via)
    for prefisso, quanti in (("", 70000), ("Lontano_", 8000)):
        m = st.riduci(me, quanti)
        p, n = st.leggi(m)
        cengia.colora(m, p, cengia.crepe(p, n))
        strato = m.color_attributes["Color"]
        col = np.empty(len(p) * 4, np.float32)
        strato.data.foreach_get("color", col)
        col = col.reshape(-1, 4)
        blender = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
        cola = np.zeros(len(p))
        for x, y, z in ((PONENTE[0], 46.9, ALTO), (LEVANTE[1], 44.3, BASSO)):  # la riga scura sotto i beccucci
            d = (blender[:, 1] - y + 0.25 * rumore(p, 0.4, 75)) / (0.22 + 0.10 * np.clip(z - p[:, 1], 0, 9))
            cola = np.maximum(cola, np.exp(-d ** 2) * (p[:, 1] < z - 0.1) * (np.abs(p[:, 0] - x) < 1.3) * np.exp(-np.clip(z - p[:, 1], 0, 20) / 7))
        col[:, :3] *= (1 - cola[:, None] * (0.50, 0.42, 0.55)) * salmastro(blender)
        strato.data.foreach_set("color", col.ravel())
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
        m.set_sharp_from_angle(angle=math.radians(38))
        if not m.uv_layers:
            m.uv_layers.new(name="UVMap")
        m.materials.clear()
        m.materials.append(bpy.data.materials.get("rupe") or bpy.data.materials.new("rupe"))
        o = bpy.data.objects.new(prefisso + "Rupe", m)
        bpy.context.scene.collection.objects.link(o)
        print(o.name, sum(len(f.vertices) - 2 for f in m.polygons), [round(v, 1) for v in o.dimensions])
    return bpy.data.objects["Rupe"]


# ---------------------------------------------------------------- piante

def terra(roccia, percorso):
    """La cotica in cima al contrafforte: segue la roccia, si assottiglia e finisce sfrangiata prima del ciglio."""
    m = roccia.data
    albero = BVHTree.FromPolygons([v.co[:] for v in m.vertices], [tuple(f.vertices) for f in m.polygons])
    X, Y = np.meshgrid(np.arange(-51.2, -29.6, 0.16), np.arange(49.7, 55.4, 0.16), indexing="ij")
    p = np.stack([X.ravel(), Y.ravel()], 1)
    z, buono = np.full(len(p), RUPE_IN_CIMA), np.zeros(len(p), bool)
    for i, (x, y) in enumerate(p):
        colpo = albero.ray_cast(Vector((x, y, 40)), Vector((0, 0, -1)))[0]
        if colpo is not None and 21.9 < colpo.z < 22.9:
            z[i], buono[i] = colpo.z, True
    n, k = X.shape
    b = buono.reshape(n, k)
    margine = np.zeros(b.shape)  # quanti passi dal ciglio
    resta = b.copy()
    for _ in range(9):
        margine += resta
        r = np.pad(resta, 1, constant_values=False)
        resta = resta & r[:-2, 1:-1] & r[2:, 1:-1] & r[1:-1, 2:] & (r[1:-1, :-2] | (np.arange(k) == 0))
    dentro = margine.ravel() * 0.16 + 0.45 * frattale(p, 0.7, 92, 3) - 0.55
    dentro = np.where(p[:, 0] > -36.4, np.minimum(dentro, (p[:, 0] + 0) * -1 - 33.2), dentro)
    z = z + np.clip(dentro, -0.5, 0.28) * 0.20
    verde = np.clip(0.50 + 0.55 * frattale(p, 0.25, 93, 3), 0, 1)
    nudo = np.clip(0.75 - dentro * 1.6, 0, 1) * 0.6
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij"))
    f = np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1], 1)
    f = f[(buono & (dentro > -0.35))[f].all(1)]
    usati, g = np.unique(f, return_inverse=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    orti.maglia("prato_contrafforte", np.c_[p, z][usati], g.reshape(f.shape), "prato", np.c_[nudo, verde, np.zeros(len(p)), np.ones(len(p))][usati])
    bpy.ops.export_scene.gltf(filepath=str(percorso), **orti.FILE)


def semina(roccia, cartella):
    """In cima al contrafforte prato basso, erica e ginestrone piegati dal vento; sulle pareti qualche ciuffo nelle sporgenze, mai vicino al mare."""
    m = roccia.data
    albero = BVHTree.FromPolygons([v.co[:] for v in m.vertices], [tuple(f.vertices) for f in m.polygons])
    caso, erba = np.random.default_rng(377), orti.Posa()
    for x, y in zip(caso.uniform(-51, -32, 5200), caso.uniform(49.9, 55, 5200)):
        colpo, normale, _, _ = albero.ray_cast(Vector((x, y, 40)), Vector((0, 0, -1)))
        if colpo is None or colpo.z < 21.7 or colpo.z > 22.8 or normale.z < 0.8:
            continue
        chiazza = float(frattale(np.array([[x, y]]), 0.45, 91, 3)[0])
        if chiazza > -0.12 and caso.random() < 0.55:
            erba.metti("festuca_" + "abc"[int(caso.integers(3))], x, y, colpo.z - 0.03, caso.uniform(0, 6.28), caso.uniform(0.5, 1.0))
        elif caso.random() < 0.022 and y > 50.7:
            che = ("erica_a", "erica_b", "erica_c", "ginestrone_a", "ginestrone_b")[int(caso.integers(5))]
            erba.metti(che, x, y, colpo.z - 0.05, caso.uniform(0, 6.28), caso.uniform(0.5, 0.85))
    centri = np.array([f.center[:] + f.normal[:] + (f.area,) for f in m.polygons])
    sporge = np.flatnonzero((centri[:, 5] > 0.62) & (centri[:, 2] > 5.5) & (centri[:, 2] < 21.5))
    messi = []
    for i in caso.permutation(sporge):
        x, y, z = centri[i, :3]
        if any((x > OVEST - 0.1) & (x < EST + 0.1) & (y > y0 - 0.55) & (y < y1 + 0.05) & (abs(z - filo(k, x)) < 1.4) for k, (y0, y1, _, _) in RAMPE.items()):
            continue
        if any((a < x < b) and (c < y < d) and abs(z - q) < 1.3 for (a, b, c, d), q in ((PONENTE, ALTO), (LEVANTE, BASSO))):
            continue
        if any((x - a) ** 2 + (y - b) ** 2 + (z - c) ** 2 < 1.1 for a, b, c in messi):
            continue
        messi.append((x, y, z))
        che = ("festuca_a", "festuca_b", "festuca_c", "erica_a", "erica_c")[int(caso.integers(5))]
        erba.metti(che, x, y, z - 0.03, caso.uniform(0, 6.28), caso.uniform(0.35, 0.65))
        if len(messi) > 90:
            break
    print("ciuffi in parete", len(messi))
    erba.salva(cartella / "discesa_piante.tres")


if __name__ == "__main__":
    modelli, pose = Path(sys.argv[1]), Path(sys.argv[2])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lavori = {"RampaAlta": rampa_alta, "RampaMedia": rampa_media, "RampaBassa": rampa_bassa}
    lavori |= {f"Muro{k.capitalize()}": (lambda c, k=k: parapetto(c, k)) for k in RAMPE}
    lavori |= {"Ponente": ripiano_ponente, "Levante": ripiano_levante,
               "FuneAlta": lambda c: fune(c, "alta", 8, 7), "FuneMedia": lambda c: fune(c, "media", 8, 7), "FuneBassa": lambda c: fune(c, "bassa", 8, 3, (5,))}
    costruisci(lavori, 3100)
    roccia = rupe()
    bpy.ops.export_scene.gltf(filepath=str(modelli / "discesa.glb"), **orti.FILE)
    semina(roccia, pose)
    terra(roccia, modelli / "discesa_terra.glb")
