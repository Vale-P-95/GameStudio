"""La roccia della cava d'ardesia e della pineta: fronti tagliati, piano di lavoro, scivolo dei blocchi, scarti, strada, prati.

    python3 cava_rupe.py CARTELLA_GLB CARTELLA_TRES

Scrive cava_terra.glb (roccia, suolo, prati) e cava_piante.tres. Le forme sono quelle grigie di `cava()` in zone.py, che restano a
fermare Wren: dove si cammina la roccia si ritira e non sporge mai; dove non si arriva e' libera.

Come e' nata: qui si e' tagliato a mano, a strati. Le pareti della cava sono piane e a gradoni, coi tagli ritti dei cunei; quelle che
nessuno ha toccato, verso il mare e sopra la pineta, sono la stessa rupe a banchi del porto. La polvere chiara resta a terra e al piede
dei fronti; in cima, dove non si lavora da anni, tornano erba e licheni. Sullo scivolo due solchi lucidi: ci passano i pattini.

La rupe disegnata per il porto riempiva la cava: i suoi pezzi di levante si lasciano fuori dalla scena a zone e questa ne prende il posto.
"""
import json
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh: e' lui che lo porta con se'
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely import contains_xy, distance, points
from shapely.geometry import LineString, Polygon, box

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import cengia  # noqa: E402
import orti  # noqa: E402
import rupe_strati as st  # noqa: E402
from rupe_strati import frattale, rumore, sfuma  # noqa: E402

RADICE = QUI.parents[3]
DATI = json.loads((RADICE / "src/levels/narrows_porto/data/zone_grigio.json").read_text())
CAVA, GRADONE, STRADA, PINETA = 14.0, 19.0, 23.0, 24.0
ALTO, BASSO, MEZZA = np.array([55.0, 28.0]), np.array([41.6, 9.24]), 2.2  # lo scivolo, come in zone.py
LUNGO = float(np.hypot(*(ALTO - BASSO)))
U = (ALTO - BASSO) / LUNGO
L = np.array([-U[1], U[0]])
FONDO = box(54, 27, 81.5, 46)
CANALE = Polygon([BASSO + L * MEZZA, BASSO - L * MEZZA, ALTO + U * 3 - L * MEZZA, ALTO + U * 3 + L * MEZZA])
FRONTE = Polygon([BASSO + L * MEZZA, ALTO + U * 3 + L * MEZZA, ALTO + U * 3 + L * MEZZA * 2.8, BASSO + L * MEZZA * 2.8])
APERTO = Polygon([BASSO - L * MEZZA, ALTO - L * MEZZA, (57, 27), (70, 27), (70, 15.33), (60, 12), (60, 2), (40, 2), (40, 4.4), (BASSO - L * MEZZA)[:1].tolist() + [4.4]])
VIA = [((46, 54.2), (61.8, 54.2), (62, 51), (64, 50.6), (79.5, 50.6), (79.6, 47), (79.5, 28.8)), ((61.8, 54.2), (70, 58), (78, 60), (88.6, 60))]
SENTIERI = [LineString(v) for v in VIA]
SALITA = Polygon([(62.3, 45.5), (66.7, 45.5), (66.7, 46.6), (62.3, 46.6)])  # dai blocchi al gradone: qui l'orlo e' quello che si tocca
ROCCIA = ("rupe est bassa", "rupe est media", "rupe della cava", "fondo della cava", "scivolo dei blocchi", "pendio degli scarti", "muretto del piazzale", "ciglio degli scarti",
          "fronte tagliato", "cengia del fronte", "piazzola", "Strada della cava", "Testa della rampa", "Rampa alta", "Rampa bassa", "Salita alla pineta", "Pineta", "rupe del portone")
PASSO = 0.125
_caso = np.random.default_rng(23)
LIVELLI = st._confini(lambda i: _caso.uniform(0.55, 1.45), -12.0, 45.0)


def lungo_scivolo(x, y):
    """t da 0 in basso a 1 in cima, k da -1 a 1 fra i due orli."""
    dx, dy = x - BASSO[0], y - BASSO[1]
    return (dx * U[0] + dy * U[1]) / LUNGO, (dx * L[0] + dy * L[1]) / MEZZA


def volume():
    bm = bmesh.new()
    for p in DATI["pezzi"]:
        if p["nome"] not in ROCCIA:
            continue
        if "scatola" in p:
            a = p["scatola"]
            x0, x1, y0, y1, z0, z1 = a[0], a[3], -a[5], -a[2], a[1], a[4]
            if x1 > 40.2:
                cengia.cubo(bm, max(x0, 40.0), x1, y0, y1, max(z0, -1.5), z1)
            continue
        v = cengia.blender(np.array(p["vertici"]).reshape(-1, 3))
        if v[:, 0].max() < 40.2 and v[:, 1].min() > 11:
            continue
        vv = [bm.verts.new(q) for q in v]
        for f in np.array(p["facce"]).reshape(-1, 3):
            try:
                bm.faces.new([vv[i] for i in f])
            except ValueError:
                pass
    cengia.cubo(bm, 60.2, 94, 68, 71.5, 20, 34)  # la rupe sopra la pineta
    cengia.cubo(bm, 92.6, 95, 56.9, 63.1, 22, 33)  # oltre il portone la roccia chiude
    return cengia.pelle(bm, PASSO)


def taglio(p, n):
    """Il fronte lavorato: lastroni piani, uno piu' dentro e uno meno, divisi da tagli ritti. Restituisce quanto rientra (0-1) e quanto e' giunto."""
    q = p[:, 1] + 0.045 * p[:, 0] - 0.02 * p[:, 2] + 0.05 * rumore(p, 0.25, 201)
    b, db = st._strato(q, LIVELLI)
    lungo = np.where(np.abs(n[:, 2]) > np.abs(n[:, 0]), p[:, 0] - 0.35 * p[:, 2], p[:, 2] + 0.3 * p[:, 0]) + 0.10 * rumore(p, 0.5, 202)
    largo = 1.5 + 1.9 * st._sorte(b, b * 3 + 1)
    g = lungo / largo + st._sorte(b, b * 5 + 2) * 9
    c = np.floor(g)
    dc = (0.5 - np.abs(g - c - 0.5)) * largo
    s = st._sorte(b, c, b * 7)
    rientra = np.where(s > 0.86, 1.0, 0.62 * s) + 0.05 * frattale(p, 1.3, 203, 3)
    giunto = np.clip(np.exp(-((db / 0.05) ** 2)) + np.exp(-((dc / 0.05) ** 2)) * 0.8, 0, 1)
    return np.clip(rientra + 0.16 * giunto, 0, 1.15), giunto


def lavorata(x, y, z):
    """1 dove si e' cavato, 0 dove la rupe e' quella di sempre."""
    p = points(x, y)
    pozzo = np.minimum(distance(FONDO, p), np.minimum(distance(CANALE, p), distance(FRONTE, p)))
    v = 1 - sfuma(pozzo + 0.5 * rumore(np.c_[x, z, -y], 0.4, 210), 0.5, 1.4)
    rampe = (x > 59) & (x < 82.2) & (y > 45) & (y < 52.8)
    return np.maximum(v, rampe * 0.85) * (z < 23.2) * (z > 0.5)


def scolpisci(me):
    p, n = st.leggi(me)
    x, z, y = p[:, 0], p[:, 1], -p[:, 2]
    lav = lavorata(x, y, z)
    sp = points(x, y)
    lato = sfuma(1 - np.abs(n[:, 1]), 0.35, 0.8)
    piatta = n * (1, 0, 1)
    piatta /= np.maximum(np.linalg.norm(piatta, axis=1), 0.2)[:, None]
    # naturale: libera verso il mare e in alto, trattenuta vicino ai sentieri
    forma, fuori, _ = st.rilievo(p, n, rumore, frattale)
    conto = 0.6 * fuori + 0.5 * forma + 0.3 * rumore(p, 0.16, 71)
    mare = np.maximum(contains_xy(APERTO, x, y) * 1.0, sfuma(24.5 - y, 0, 3) * (x > 57)) * (z < 13.6)
    vicino = np.minimum.reduce([distance(s, sp) for s in SENTIERI])
    libero = np.maximum(mare, sfuma(vicino, 4.0, 7.5) * (z > 24.4))
    dentro, esce = -0.35 - 0.75 * libero, 0.02 + 0.85 * libero
    alta = (y > 66.5) & (z > 24.2) | (x > 89.4) & (z > 24.2)
    esce = np.where(alta, 0.08 + 0.7 * sfuma(z, 26, 28.5) * (np.abs(y - 60) > 3.4), esce)
    dentro = np.where(alta, -0.6, dentro)
    naturale = dentro + (esce - dentro) * (0.5 + 0.5 * np.tanh((conto - 0.02) / 0.36))
    # tagliata: solo indietro, poco dove si passa accanto e dove ci si appende, di piu' in alto
    rientra, giunto = taglio(p, n)
    piede = np.where(contains_xy(FONDO.buffer(1.2), x, y), CAVA, np.where(x < 56, np.clip(3.5 + 10.5 * lungo_scivolo(x, y)[0], 3.5, 14), GRADONE))
    quanto = 0.10 + 0.34 * sfuma(z - piede, 0.7, 2.6)
    quanto = np.where(distance(SALITA, sp) < 0.8, 0.05, quanto)
    orlo = (z > GRADONE - 0.6) & (z < GRADONE + 0.2) | (z > STRADA - 0.5)
    quanto = np.where(orlo, np.minimum(quanto, 0.22), quanto)
    tagliata = -0.01 - quanto * rientra
    spinta = naturale * (1 - lav) + tagliata * lav
    # il bordo dello scavo verso l'aria aperta e' rotto, non squadrato
    q = p + piatta * (spinta * lato)[:, None]
    piano = sfuma(n[:, 1], 0.35, 0.8)
    scarti = piano * mare
    q[:, 1] += scarti * (0.38 * rumore(p, 0.16, 81) + 0.22 * rumore(p, 0.5, 82) + 0.07 * rumore(p, 1.7, 83) - 0.12)
    q[:, 1] += piano * (1 - mare) * (0.05 * rumore(p, 0.7, 84) - 0.045) * (1 - lav * 0.5)
    ciglio = (y > 26.2) & (y < 27.4) & (x > 56.8) & (x < 70.3) & (z > CAVA + 0.4)  # il mucchio di scarti sull'orlo
    q[:, 1] += ciglio * piano * (0.22 * rumore(p, 0.9, 85) - 0.18)
    me.vertices.foreach_set("co", cengia.blender(q).ravel())
    cretta = me.attributes.new("giunto", "FLOAT", "POINT")
    cretta.data.foreach_set("value", (giunto * lav).astype(np.float32))


def nascosta(g):
    """Le facce che nessuno vede: sotto, dietro, dove c'e' il suolo rifatto a parte."""
    x, z, y = g[:, 0], g[:, 1], -g[:, 2]
    t, k = lungo_scivolo(x, y)
    no = (z < -1.0) | (x < 40.35) & (y > 4) | (x > 93.4) & (y > 26) | (y > 70.8)
    no |= contains_xy(FONDO, x, y) & (z < CAVA + 0.03)
    no |= (np.abs(k) < 0.985) & (t > -0.02) & (t < 1.14) & (z < 3.5 + 10.5 * np.clip(t, 0, 1) + 0.12)
    no |= (y > 53.5) & (z < 21.5)
    no |= (x > 82.5) & (y > 27) & (y < 52) & (z < 17)
    return no


def tinta(me):
    p, n = st.leggi(me)
    x, z, y = p[:, 0], p[:, 1], -p[:, 2]
    lav = lavorata(x, y, z)
    _, giunto = taglio(p, n)
    cengia.colora(me, p, cengia.crepe(p, n) * (1 - lav) + giunto * 0.22 * lav)
    strato = me.color_attributes["Color"]
    c = np.empty(len(p) * 4, np.float32)
    strato.data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    q = p[:, 1] + 0.045 * p[:, 0] - 0.02 * p[:, 2]
    b, _ = st._strato(q, LIVELLI)
    vena = 0.86 + 0.22 * st._sorte(b, b * 11 + 3)  # ogni banco ha il suo grigio
    ardesia = np.array([0.80, 0.90, 1.03]) * vena[:, None]
    piede = np.where(contains_xy(FONDO.buffer(1.2), x, y), CAVA, np.where(x < 56, np.clip(3.5 + 10.5 * lungo_scivolo(x, y)[0], 3.5, 14), GRADONE))
    polvere = np.exp(-np.clip(z - piede, 0, 30) / 0.35) * 0.55 + 0.35 * sfuma(n[:, 1], 0.5, 0.9)
    ruggine = sfuma(rumore(p * (1, 0.12, 1), 0.8, 220), 0.25, 0.75) * sfuma(z - piede, 0.5, 2.0) * 0.5  # l'acqua che cola dai prati
    m = ardesia * (1 - polvere[:, None]) + np.array([1.20, 1.17, 1.10]) * polvere[:, None]
    m = m * (1 - ruggine[:, None]) + m * np.array([1.12, 0.88, 0.62]) * ruggine[:, None]
    c[:, :3] = np.clip(c[:, :3] * (1 - lav[:, None]) + c[:, :3] * m * lav[:, None], 0, 1)
    strato.data.foreach_set("color", c.ravel())
    return lav


def pezzi_di_roccia(me):
    """Due materie, a tratti di quindici metri: il motore alleggerisce da solo quelli lontani."""
    st.togli(me, nascosta)
    m = st.riduci(me, 210000)
    tinta(m)
    p, _ = st.leggi(m)
    centri = np.array([p[list(q.vertices)].mean(0) for q in m.polygons])
    cavata = lavorata(centri[:, 0], -centri[:, 2], centri[:, 1]) > 0.5
    for nome, materia, quali in (("cava_fronte", "cava", cavata), ("cava_rupe", "rupe_fondo", ~cavata)):
        t = m.copy()
        chi = {tuple(np.round(c, 4)) for c in centri[~quali]}
        st.togli(t, lambda g, chi=chi: np.array([tuple(np.round(c, 4)) in chi for c in g]))
        for pezzo in st.spezza(t, nome, 15.0):
            pezzo.materials.append(bpy.data.materials.get(materia) or bpy.data.materials.new(materia))
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(pezzo.name, pezzo))
        print(nome, len(t.polygons), flush=True)


# ---------------------------------------------------------------- il piano di lavoro e lo scivolo

def lastre_naturali(p, seme):
    """Sfoglie d'ardesia che affiorano: gradini di uno o due centimetri dai bordi spezzati. Sempre sotto lo zero. Restituisce quota e quanto e' orlo."""
    q3 = np.c_[p, np.zeros(len(p))]
    storta = p + 0.55 * np.c_[rumore(q3, 0.7, seme), rumore(q3, 0.7, seme + 1)] + 0.10 * np.c_[rumore(q3, 3.1, seme + 2), rumore(q3, 3.1, seme + 3)]
    giu, orlo = np.zeros(len(p)), np.zeros(len(p))
    for i, (s, alto) in enumerate(((0.55, 0.020), (1.25, 0.011))):
        g = storta * (s, s * 1.5)
        c = np.floor(g)
        vicini = []
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                h = c + (a, b)
                centro = h + 0.15 + 0.7 * np.c_[st._sorte(h[:, 0], h[:, 1], h[:, 0] * 0 + seme + i), st._sorte(h[:, 1], h[:, 0], h[:, 0] * 0 + seme + 9 + i)]
                vicini.append((np.hypot(*(g - centro).T), st._sorte(h[:, 0] * 3, h[:, 1] * 5, h[:, 0] * 0 + seme + i)))
        d = np.array([v[0] for v in vicini])
        s_ = np.array([v[1] for v in vicini])
        ordine = np.argsort(d, 0)
        primo, secondo = np.take_along_axis(d, ordine[:1], 0)[0], np.take_along_axis(d, ordine[1:2], 0)[0]
        giu -= alto * np.take_along_axis(s_, ordine[:1], 0)[0] * 2
        orlo = np.maximum(orlo, np.exp(-(((secondo - primo) / 0.07) ** 2)) * (1 - 0.35 * i))
    return giu - 0.010 * orlo - 0.004 * np.abs(rumore(q3, 5.0, seme + 5)), orlo


def griglia(nome, X, Y, Z, colore, buona, quanti=None):
    n, m = X.shape
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"))
    f = np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], 1)
    f = f[buona.ravel()[f].all(1)]
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    if np.cross(b - a, c - a)[:, 2].mean() < 0:
        f = f[:, ::-1]
    usati, g = np.unique(f, return_inverse=True)
    o = orti.maglia(nome, v[usati], g.reshape(f.shape), "cava", np.c_[np.clip(colore, 0, 1), np.ones(len(v))][usati])
    if quanti:
        d = o.modifiers.new("d", "DECIMATE")
        d.ratio = min(1.0, quanti / (2 * len(f)))
        fatto = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        fatto.name = nome
        o = bpy.data.objects.new(nome, fatto)
        bpy.context.scene.collection.objects.link(o)
    o.data.set_sharp_from_angle(angle=math.radians(32))
    print(nome, len(o.data.polygons), flush=True)
    return o


def suolo():
    """Il piano di lavoro: roccia a lastre, polvere chiara dove si taglia, un canaletto lungo la parete che porta l'acqua verso il mare."""
    X, Y = np.meshgrid(np.arange(53.6, 81.95, 0.085), np.arange(26.6, 46.45, 0.085), indexing="ij")
    p = np.stack([X.ravel(), Y.ravel()], 1)
    q3 = np.c_[p, np.zeros(len(p))]
    giu, orlo = lastre_naturali(p, 300)
    usura = np.exp(-(distance(LineString([(79.5, 29), (74, 34.5), (64, 34.8), (57, 30.4)]), points(p)) / 1.3) ** 2)  # dove si trascina e si cammina
    giu = giu * (1 - 0.6 * usura)
    t, k = lungo_scivolo(p[:, 0], p[:, 1])
    fuori = (np.abs(k) > 0.98) | (t > 1.0)
    solchi = sum(np.exp(-(((k * MEZZA - s * 0.62) / 0.10) ** 2)) for s in (-1, 1)) * (t > 0.95) * (1 - sfuma(t, 1.05, 1.13))
    canale = np.exp(-(((p[:, 1] - 45.86 + 0.02 * rumore(q3, 0.5, 311)) / 0.085) ** 2)) * (p[:, 0] < 77.4) * (p[:, 0] > 54.1)
    canale = np.maximum(canale, np.exp(-(((p[:, 0] - 54.15) / 0.085) ** 2)) * (p[:, 1] > 32.5))
    z = CAVA + giu - 0.055 * canale - 0.022 * solchi
    chiaro = 0.74 + 0.12 * frattale(q3, 0.35, 320, 3)
    polvere = np.clip(0.35 + 0.55 * frattale(q3, 0.22, 321, 3) + 0.55 * usura, 0, 1)
    c = np.array([0.80, 0.88, 1.0]) * (1 - polvere[:, None]) + np.array([1.12, 1.09, 1.02]) * polvere[:, None]
    c = c * chiaro[:, None] * (1 - 0.40 * orlo[:, None]) * (1 - 0.35 * canale[:, None])
    c = c * (1 - 0.7 * solchi[:, None]) + np.array([0.80, 0.82, 0.86]) * 0.7 * solchi[:, None]
    griglia("cava_suolo", X, Y, z.reshape(X.shape), c, fuori.reshape(X.shape), 62000)


def scivolo():
    """La pietra lisciata dalle slitte: due solchi chiari e lucidi, in mezzo la fune, ai lati gradini per puntare i piedi."""
    T, K = np.meshgrid(np.arange(0, LUNGO + 0.26, 0.10), np.linspace(-1.0, 1.0, 89), indexing="ij")
    p = BASSO + T.ravel()[:, None] * U + K.ravel()[:, None] * MEZZA * L
    k = K.ravel() * MEZZA
    giu, orlo = lastre_naturali(p, 340)
    q3 = np.c_[p, np.zeros(len(p))]
    solco = sum(np.exp(-(((k - s * 0.62 - 0.012 * rumore(q3, 0.3, 350)) / 0.10) ** 2)) for s in (-1, 1))
    largo = np.exp(-((k / 1.25) ** 4))
    z = 3.5 + 10.5 * np.clip(T.ravel() / LUNGO, 0, 1) + giu * (1 - 0.75 * largo) - 0.030 * solco - 0.012 * largo
    tacca = (np.abs(k) > 1.45) & (np.abs(k) < 1.85) & (((T.ravel() + 0.13 * rumore(q3, 0.9, 351)) % 0.62) < 0.10)
    z -= 0.022 * tacca
    polvere = np.clip(0.25 + 0.5 * frattale(q3, 0.3, 352, 3), 0, 1) * (1 - largo * 0.5)
    c = np.array([0.80, 0.88, 1.0]) * (1 - polvere[:, None]) + np.array([1.12, 1.09, 1.02]) * polvere[:, None]
    c = c * (0.70 + 0.10 * frattale(q3, 0.5, 353, 3))[:, None] * (1 - 0.38 * orlo * (1 - 0.7 * largo))[:, None] * (1 - 0.35 * tacca)[:, None]
    c = c * (1 - solco[:, None]) + np.array([0.80, 0.82, 0.86]) * solco[:, None]
    forma = T.shape
    griglia("cava_scivolo", p[:, 0].reshape(forma), p[:, 1].reshape(forma), z.reshape(forma), c, np.ones(forma, bool), 26000)


# ---------------------------------------------------------------- prati e strade

def albero_di(prefissi):
    v, f = [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(prefissi):
            n = len(v)
            v += [q.co[:] for q in o.data.vertices]
            f += [tuple(i + n for i in q.vertices) for q in o.data.polygons]
    return BVHTree.FromPolygons(v, f)


def prati(roccia):
    """Una cotica che segue la roccia dove e' quasi piana: nuda dove si cammina, folta altrove, sfrangiata prima di ogni salto."""
    passo = 0.24
    X, Y = np.meshgrid(np.arange(40.4, 93.6, passo), np.arange(2.2, 68.2, passo), indexing="ij")
    p = np.stack([X.ravel(), Y.ravel()], 1)
    z, su = np.full(len(p), -99.0), np.zeros(len(p))
    for i, (x, y) in enumerate(p):
        colpo, normale, _, _ = roccia.ray_cast(Vector((x, y, 23.7 if x < 60 and y > 56 else 60)), Vector((0, 0, -1)))
        if colpo is not None:
            z[i], su[i] = colpo.z, normale.z
    x, y = p.T
    q3 = np.c_[p, np.zeros(len(p))]
    sp = points(p)
    t, k = lungo_scivolo(x, y)
    no = contains_xy(FONDO.buffer(0.15), x, y) & (z < CAVA + 1.4) | (np.abs(k) < 1.25) & (t < 1.2) & (z < 15) | (z < 1.0) | (su < 0.62) | (z > 28)
    no |= contains_xy(FRONTE, x, y) & (z < GRADONE - 1.0)
    no |= (x < 59.2) & (y > 19.3) & (y < 52.42) & (z > 18) & ~contains_xy(FONDO.buffer(1.4), x, y) & (x < 52.5)  # qui c'e' il prato degli orti
    n, m = X.shape
    Z = z.reshape(n, m)
    buono = ~no.reshape(n, m)
    salto = np.zeros((n, m), bool)
    for asse in (0, 1):
        d = np.abs(np.diff(Z, axis=asse)) > 0.34
        if asse == 0:
            salto[:-1] |= d
            salto[1:] |= d
        else:
            salto[:, :-1] |= d
            salto[:, 1:] |= d
    buono &= ~salto
    margine, resta = np.zeros((n, m)), buono.copy()
    for _ in range(7):
        margine += resta
        r = np.pad(resta, 1, constant_values=True)
        resta = resta & r[:-2, 1:-1] & r[2:, 1:-1] & r[1:-1, 2:] & r[1:-1, :-2]
    via = np.minimum.reduce([distance(s, sp) for s in SENTIERI])
    # le strade sono larghe e battute fino al muro; sulla roccia degli scarti la terra e' poca
    strada = 1 - sfuma(via + 0.5 * frattale(q3, 0.45, 401, 3), 0.8, 2.3)
    scarti = contains_xy(APERTO, x, y)
    povera = scarti * sfuma(0.25 + frattale(q3, 0.28, 402, 3), 0.0, 0.5)
    dentro = margine.ravel() * passo + 0.35 * frattale(q3, 0.7, 403, 3) - 0.30 - 0.75 * povera
    dentro = np.where(strada > 0.4, np.maximum(dentro, 0.12), dentro)
    alza = np.clip(dentro, -0.4, 0.3) * 0.13 + 0.004
    alza = np.where(strada > 0.3, np.minimum(alza, 0.025 + 0.012 * rumore(q3, 1.6, 404)), alza)
    solchi = strada * 0.018 * np.exp(-(((via - 0.55) / 0.16) ** 2))  # le ruote dei carri
    nudo = np.clip(strada * 1.05 + 0.65 * np.exp(-np.clip(dentro, 0, 9) / 0.16) + 0.25 * povera, 0, 1)
    aghi = (y > 53) & (x > 66)
    nudo = np.maximum(nudo, aghi * np.clip(0.55 + 0.4 * frattale(q3, 0.3, 405, 3), 0, 0.85))
    verde = np.clip(0.42 + 0.55 * frattale(q3, 0.25, 406, 3) - 0.25 * scarti, 0, 1)
    v = np.c_[p, z + alza - solchi]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"))
    f = np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], 1)
    f = f[(buono.ravel() & (dentro > -0.22))[f].all(1)]
    centro = v[f].mean(1)
    col = np.c_[nudo, verde, np.zeros(len(p)), np.ones(len(p))]
    for nome, chi in (("prato_cava_mare", centro[:, 1] < 26.5), ("prato_cava_gradone", (centro[:, 1] >= 26.5) & (centro[:, 1] < 52.4)), ("prato_cava_pineta", centro[:, 1] >= 52.4)):
        usati, g = np.unique(f[chi], return_inverse=True)
        orti.maglia(nome, v[usati], g.reshape(-1, 4), "prato", col[usati])
        print(nome, int(chi.sum()), flush=True)
    return dict(p=p, z=v[:, 2], buono=buono.ravel() & (dentro > 0.0), dentro=dentro, nudo=nudo, scarti=scarti, strada=strada, su=su)


def vicini_di_casa():
    """Il prato degli orti e la rupe accanto, senza la parte che copriva la cava."""
    via = FONDO.union(FRONTE).union(CANALE).buffer(0.45)
    for file, nome in (("narrows_porto/orti_terra.glb", "prato_orti"), ("narrows_riva/riva_porto.glb", "rupe_est_8")):
        prima = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(RADICE / "assets/art/environments" / file))
        bpy.context.view_layer.update()
        nuovi = [o for o in bpy.data.objects if o not in prima]
        o = next(q for q in nuovi if q.name == nome)
        o.data.transform(o.matrix_world)
        o.parent = None
        o.matrix_world.identity()
        quanti = len(o.data.polygons)

        def tolta(g, nome=nome):
            x, z, y = g[:, 0], g[:, 1], -g[:, 2]
            dentro = contains_xy(via, x, y)
            if nome == "prato_orti":
                return dentro | (x > 52.5) | contains_xy(APERTO, x, y)
            return dentro & (z > 12) | (y < 52) & (x > 52.3)
        st.togli(o.data, tolta)
        print(nome, quanti, "->", len(o.data.polygons), flush=True)
        for q in nuovi:
            if q is not o:
                bpy.data.objects.remove(q)
        base = o.data.materials[0].name.split(".")[0]
        if base != o.data.materials[0].name:
            o.data.materials[0] = bpy.data.materials[base]
        o.name = {"prato_orti": "prato_orti_cava", "rupe_est_8": "rupe_strada"}[nome]


def semina(t, cartella):
    caso, erba = np.random.default_rng(811), orti.Posa()
    p, z = t["p"], t["z"]
    chiazza = frattale(np.c_[p, np.zeros(len(p))], 0.45, 501, 3)
    for i in caso.permutation(np.flatnonzero(t["buono"] & (t["strada"] < 0.25))):
        x, y = p[i] + caso.uniform(-0.11, 0.11, 2)
        s = caso.random()
        pini = y > 52.8 and x > 66
        folta = (0.34 if chiazza[i] > -0.05 else 0.10) * (0.45 if t["scarti"][i] else 1.0) * (0.45 if pini else 1.0)
        if s < folta:
            erba.metti("festuca_" + "abc"[int(caso.integers(3))], x, y, z[i] - 0.03, caso.uniform(0, 6.28), caso.uniform(0.45, 0.95))
        elif s < folta + 0.011 and t["dentro"][i] > 0.35:
            erba.metti(("erica_a", "erica_b", "erica_c", "ginestrone_a", "ginestrone_b")[int(caso.integers(5))], x, y, z[i] - 0.05, caso.uniform(0, 6.28), caso.uniform(0.5, 0.9))
    erba.salva(Path(cartella) / "cava_piante.tres")


def main(modelli, pose):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = volume()
    print("pelle", len(me.polygons), flush=True)
    scolpisci(me)
    pezzi_di_roccia(me)
    roccia = albero_di(("cava_fronte", "cava_rupe"))
    suolo()
    scivolo()
    terra = prati(roccia)
    vicini_di_casa()
    for m in list(bpy.data.meshes):
        if not m.users:
            bpy.data.meshes.remove(m)
    bpy.ops.export_scene.gltf(filepath=str(Path(modelli) / "cava_terra.glb"), **orti.FILE)
    semina(terra, pose)


if __name__ == "__main__":
    main(*sys.argv[1:3])
