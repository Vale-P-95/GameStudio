"""I riempimenti del porto: cio' che sta dietro e sotto le pietre gia' fatte, dove fra l'una e l'altra si vedeva il cielo.

    SENZA_DANNI=1 python3 riempimenti.py CARTELLA_GLB

Scrive riempimenti.glb. I modelli del porto sono fatti di facce: dove due pezzi non si toccano, o dove una pietra manca, dietro non
c'era niente. Qui c'e' quello che in un muro vero ci sarebbe: il letto di malta sotto i gradini, il cuore di sassi e calce, le scaglie
con cui chi fa un muro a secco chiude i vuoti, un tratto di muro dove il parapetto restava sospeso sulla rupe. Pietra, misure e tinte
sono quelle del muro che ripara. Tutto sta dentro il porto grigio: le collisioni non cambiano e nessun passaggio si stringe.

Un modello solo e piccolo, cosi' nessuno dei grandi si riesporta. Le misure vengono dai generatori; i vuoti dei muretti a secco si
cercano sul modello vero (orti.glb) con i raggi, e ognuno riceve la sua scaglia. Servono trimesh, embreex e scipy.
"""
import math
import os
import sys
from pathlib import Path

os.environ["SENZA_DANNI"] = "1"  # le rotture sono gia' nei modelli: qui si mette quello che ci sta dietro
import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI), str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import cengia  # noqa: E402
import danni  # noqa: E402
import orti  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta as P  # noqa: E402
import torre  # noqa: E402  (prima di scala_a_giro)
import scala_a_giro as sg  # noqa: E402
import vedetta as V  # noqa: E402

MODELLI = QUI.parents[3] / "assets/art/environments/narrows_porto"
MALTA = np.array([0.50, 0.46, 0.41])
G = P.GIRO


def verso(lato, da, fuori, base):
    return V.verso(lato, da, fuori, base)


def massa(c, x0, x1, y0, y1, z0, z1, tinta=MALTA, passo=0.14, storto=0.012):
    """Un corpo di calce e sassetti, chiuso da ogni parte: sta dietro le pietre e si vede solo nelle giunte."""
    pv.blocco(c, "pietra", (x1 - x0, y1 - y0, z1 - z0), (x0, y0, z0), 0.02, passo, 0.006, storto, tinta * c.a_caso(0.95, 1.05), dentro=0.1)


def scheggia(c, centro, misure, gira=0.0, pende=0.0, materiale="pietra", tinta=1.0, muschio=0.0, senza=()):
    """Un sasso del cuore del muro, girato come capita. `centro`: il suo mezzo."""
    m = np.asarray(misure, float)
    ca, sa, cb, sb = math.cos(gira), math.sin(gira), math.cos(pende), math.sin(pende)
    R = np.array([(ca, -sa, 0), (sa, ca, 0), (0, 0, 1)]) @ np.array([(1, 0, 0), (0, cb, -sb), (0, sb, cb)])
    pv.blocco(c, materiale, m, lambda p: (p - m / 2) @ R.T + np.asarray(centro, float), min(m) * 0.28, max(min(m) * 0.5, 0.05), 0.005, min(m) * 0.10,
              pv.tinta_pietra(c, tinta), dentro=0.2, muschio=muschio, senza=senza)


# ---------------------------------------------------------------- torre della luce

def scala_torre(c):
    """Il letto di ogni gradino: una pietra piatta nella malta, due dita piu' indietro dello spigolo. Chiude l'alzata dove il gradino sotto e' consumato."""
    for i in range(G.GRADINI):
        g0, z = G.DA + i * G.PASSO, G.quota(i)
        dentro, orlo = G.muro(z) - 0.05, G.resta(i) - 0.045
        g0, g1 = g0 + 0.05 + math.degrees(0.022 / dentro), g0 + G.PASSO + 0.5
        largo, lunga, alto = math.radians(g1 - g0) * (dentro + orlo) / 2, orlo - dentro, 0.15

        def porta(p, g0=g0, g1=g1, dentro=dentro, z=z, largo=largo):
            return sg.polo(g0 + p[:, 0] / largo * (g1 - g0), dentro + p[:, 1], z - sg.SPESSA - 0.125 + p[:, 2])
        pv.blocco(c, "pietra", (largo, lunga, alto), porta, 0.012, 0.16, 0.003, 0.004, sg.tono_chiaro(c, 0.62), dentro=0.15, muschio=0.10 * c.a_caso(0, 1),
                  senza=((1, 0), (2, 1), (0, 1)))
        sg.raddrizza(c)


def angolo_ripiano(c):
    """Lo spigolo del parapetto che il gelo ha rotto: resta rotto, ma dentro si vede il cuore del muro, e la pietra di testa posa su qualcosa."""
    x1, y0, q = P.RIPIANO[1], P.RIPIANO[2], P.RIPIANO[4]
    massa(c, x1 - 0.28, x1 - 0.05, y0 + 0.05, y0 + 0.30, q + 0.18, q + 0.56, MALTA * 1.05, 0.07, 0.03)
    massa(c, x1 - 0.26, x1 - 0.03, y0 + 0.22, y0 + 0.52, q + 0.50, q + 0.86, MALTA * 1.05, 0.07, 0.03)
    massa(c, x1 - 0.30, x1 - 0.16, y0 + 0.05, y0 + 0.24, q + 0.50, q + 0.76, MALTA * 1.05, 0.07, 0.03)
    for dx, dy, dz, m in ((0.12, 0.10, 0.36, (0.20, 0.17, 0.16)), (0.10, 0.27, 0.40, (0.17, 0.19, 0.18)), (0.27, 0.11, 0.40, (0.17, 0.18, 0.20)), (0.13, 0.15, 0.53, (0.19, 0.17, 0.14)),
                          (0.24, 0.12, 0.62, (0.18, 0.17, 0.17)), (0.11, 0.33, 0.60, (0.18, 0.21, 0.17)), (0.20, 0.24, 0.69, (0.19, 0.17, 0.15)), (0.13, 0.40, 0.76, (0.20, 0.20, 0.17)),
                          (0.31, 0.12, 0.80, (0.15, 0.18, 0.13))):
        scheggia(c, (x1 - dx, y0 + dy, q + dz), m, c.a_caso(-0.3, 0.3), c.a_caso(-0.12, 0.12), tinta=1.04, muschio=0.10)


# ---------------------------------------------------------------- loggia e porta

def archi_loggia(c):
    """Il cuore del muro sopra i quattro archi della loggia: fra il dorso dei conci e i corsi passava la luce."""
    import angolo_loggia as L
    r, sotto = pv.curva_arco(L.LARGA, L.ALTA - L.IMPOSTA)
    xs = np.unique(np.r_[np.linspace(0.06, L.X1 - L.X0 - 0.06, 190)])
    d = np.abs(xs[:, None] - (np.array(L.CENTRI) - L.X0)[None]).min(1)
    giu = np.maximum(np.sqrt(np.maximum((r + 0.10) ** 2 - d * d, 0)) - sotto, -0.02)  # dentro i conci, che la nascondono
    su = np.full_like(xs, L.TRAVE - L.IMPOSTA + 0.10)
    n = len(xs)
    for k in range(1, L.LUCI):  # sopra gli archi che portano le volte, dove la volta non arriva alla pietra
        x = L.X0 + k * (L.PILA + L.LARGA) + L.PILA / 2
        massa(c, x - 0.17, x + 0.17, L.Y0 + L.MURO - 0.1, L.Y1 - 0.5, L.Z + 2.90, L.Z + 3.12, 0.3, 0.5, 0.0)
    for y, gira in ((L.Y0 + 0.055, False), (L.Y0 + L.MURO - 0.055, True)):
        p = np.stack([np.r_[xs, xs] + L.X0, np.full(2 * n, y), np.r_[giu, su] + L.Z + L.IMPOSTA], 1)
        f = np.array([[k, k + 1, n + k + 1, n + k] for k in range(n - 1)])
        c.aggiungi("pietra", p, f[:, ::-1] if gira else f, p[f[:, ::-1] if gira else f][:, :, [0, 2]], MALTA * (0.38 if gira else 0.95), False)  # dentro e' buio: chiara sembrerebbe ancora luce


def sopra_la_porta(c):
    """Il letto della copertina sull'arco della porta: riempie fin sotto le lastre, da una faccia all'altra."""
    import porta_porto as D
    xs = np.r_[np.linspace(D.X0 + 0.02, D.MEZZO + D.APERTO, 40), D.X1 - 0.03]
    y0, y1 = D.FACCIA + 0.045, D.RETRO - 0.045
    a, b = D.cima(xs) - 0.16, D.cima(xs) + 0.05
    n = len(xs)
    p = np.concatenate([np.stack([xs, np.full(n, y), z], 1) for y, z in ((y0, a), (y0, b), (y1, b), (y1, a))])
    f = np.array([[s * n + k, s * n + k + 1, t * n + k + 1, t * n + k] for s, t in ((0, 1), (1, 2), (2, 3)) for k in range(n - 1)])
    lungo = np.stack([p[:, 0], p[:, 1] + p[:, 2]], 1)
    c.aggiungi("pietra", p, f, lungo[f], MALTA * 0.95, False)


# ---------------------------------------------------------------- rimessa

def spigolo_rimessa(c):
    """Il cuore del pilastro dietro lo spigolo scavato dal mare: sassi e calce, con la forma della rottura."""
    x, y, _, morsi, piano, _ = next(q for q in danni.ROTTURE if q[0] == 39.00)
    n, t = np.array((1, -1)) / math.sqrt(2), np.array((1, 1)) / math.sqrt(2)

    def fondo(z, s):
        """Quanto entra la rottura a quella quota, piu' un dito."""
        r = np.zeros_like(z)
        for quota, mezza, quanto in morsi:
            r = np.maximum(r, quanto * np.clip(1 - ((z - quota) / (mezza * 1.05)) ** 2, 0, 1) ** 0.6)
        return 0.045 + r * 1.02 + 0.020 * np.sin(z * 23 + s * 31) * np.sin(z * 11 - s * 17)
    zs, ss = np.linspace(piano - 0.05, 6.35, 70), np.linspace(-0.52, 0.52, 27)
    Z, S = (v.ravel() for v in np.meshgrid(zs, ss, indexing="ij"))
    e = fondo(Z, S)
    p = np.stack([x - n[0] * e + t[0] * S, y - n[1] * e + t[1] * S, Z], 1)
    p[:, 0], p[:, 1] = np.minimum(p[:, 0], x - 0.030), np.maximum(p[:, 1], y + 0.040)
    m = len(ss)
    f = np.array([[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(len(zs) - 1) for j in range(m - 1)])
    grana = 1 + 0.16 * pv.onda(p, 5, 0.22) + 0.08 * pv.onda(p, 6, 0.07)
    c.aggiungi("pietra", p, f, np.stack([S, Z], 1)[f], np.array((0.74, 0.67, 0.57)) * grana[:, None], True)
    messi = []
    for _ in range(900):
        z, s = c.a_caso(piano + 0.06, 5.90), c.a_caso(-0.30, 0.30)
        e = float(fondo(np.array([z]), np.array([s]))[0])
        grande = c.a_caso(0.09, 0.19)
        if e < 0.13 or abs(s) > e - 0.02 or any(math.hypot(z - b, s - a) < (grande + g) * 0.48 for a, b, g in messi):
            continue
        messi.append((s, z, grande))
        q = np.array([x, y]) - n * (e + grande * 0.10) + t * s
        scheggia(c, (q[0], q[1], z), (grande * 1.15, grande * 0.8, grande * c.a_caso(0.55, 0.85)), math.pi / 4 + c.a_caso(-0.5, 0.5), c.a_caso(-0.3, 0.3), tinta=c.a_caso(0.88, 1.05))
    # la testa del muro accanto: prima la copriva lo spigolo
    pv.muro(c, 0.44, 2.72, verso("ovest", 10.47, x + 0.035, piano - 0.02), pezzo=(0.20, 0.44), corso=(0.24, 0.38), passo=0.2, spesso=0.14, sporge=0.008, storto=0.010, sporco=0.2)


# ---------------------------------------------------------------- case della terrazza

def camino(c):
    """La canna del comignolo di Casa 2: dentro le pietre c'e' calce, e fra l'una e l'altra pure."""
    import case_terrazza as K
    (x, y), casa = K.CANNA, K.Casa("Casa 2")
    giu = casa.colmo - (abs(y - (casa.y0 + casa.y1) / 2) + 0.40) * casa.pendenza - 0.10
    massa(c, x - 0.415, x + 0.415, y - 0.355, y + 0.355, giu, casa.colmo + casa.scheda["comignolo"] - 0.02, MALTA * 1.02, 0.25, 0.004)


def fra_le_case(c):
    """Il muretto che chiude la fessura fra Casa 1 e Casa 2, mezzo metro indietro: fin li' ci si arriva con un braccio, non con le spalle."""
    x0, x1, y, z0, z1 = 12.96, 13.64, 26.25, P.TERRAZZA - 0.05, 16.1
    pv.muro(c, x1 - x0, z1 - z0, verso("sud", x0, y, z0), pezzo=(0.20, 0.46), corso=(0.16, 0.32), passo=0.2, spesso=0.14, chiara=0.92, sporge=0.014, storto=0.014,
            muschio=lambda z: 0.25 + 0.5 * math.exp(-z / 0.5))
    pv.blocco(c, "pietra", (x1 - x0, 0.42, 0.11), (x0, y - 0.05, z1 - 0.01), 0.03, 0.14, 0.005, 0.010, pv.tinta_pietra(c, 1.0), dentro=0.3, muschio=0.5)


# ---------------------------------------------------------------- veleria e scale alte

MURO = dict(pezzo=(0.36, 0.82), corso=(0.28, 0.40), passo=0.30, sporge=0.016, tondo=0.034, chiara=0.98, spesso=0.14, storto=0.014, sporco=0)  # come `riva.parapetto`


def sotto_la_veleria(c):
    """La fondazione del parapetto della veleria: partiva a mezz'aria. A ponente si posa sullo sperone di roccia, che resta intero
    fino a terra; a levante, dove la rupe rientra, scende lungo di lei."""
    verde = lambda z: 0.16
    x0, x1, sperone, y, giu, posa, su = 5.0, 13.95, 6.85, 33.0, 12.6, 16.35, P.VELERIA + 0.02
    pv.muro(c, x1 - sperone, su - giu, verso("sud", sperone, y - 0.012, giu), muschio=verde, **MURO)
    pv.muro(c, sperone - x0, su - posa, verso("sud", x0, y - 0.012, posa), muschio=verde, **MURO)
    pv.muro(c, 1.9, su - posa, verso("ovest", y + 1.9, x0 - 0.012, posa), muschio=verde, **MURO)


def angolo_scale(c):
    """Le lastre che mancavano nell'angolo del pianerottolo della veleria, fra il pilastro e la rupe."""
    import scala_porta as sp
    z = P.VELERIA + sp.SOPRA
    pv.lastricato(c, 29.44, 30.64, 36.64, 37.13, z, riga=(0.46, 0.50), pezzo=(0.42, 0.68), passo=0.16, muschio=lambda x, y: 0.10)
    for dove, m, g in (((30.28, 36.84, z + 0.05), (0.30, 0.24, 0.20), 0.4), ((30.36, 37.02, z + 0.03), (0.20, 0.17, 0.14), 1.2), ((30.08, 36.80, z + 0.03), (0.15, 0.13, 0.11), 2.0)):
        scheggia(c, dove, m, g, 0.1, tinta=0.95, muschio=0.35)


# ---------------------------------------------------------------- orti

def scaglie(c):
    """Le scaglie dei muretti a secco: dove fra i sassi si vede il buio largo piu' di tre dita, ce ne va una della misura del vuoto."""
    import trimesh
    from scipy import ndimage
    scena = trimesh.load(MODELLI / "orti.glb", process=False)
    passo = 0.01
    for i, (x0, x1, y0, y1, _, alto) in enumerate(orti.MURETTI):
        tri, buio = [], []
        for nodo in scena.graph.nodes_geometry:
            T, g = scena.graph[nodo]
            if not nodo.startswith(f"Muretto{i}") or nodo.startswith("Lontan"):
                continue
            m = scena.geometry[g]
            v = trimesh.transform_points(m.vertices, T)
            col = np.asarray(m.visual.vertex_attributes["color"] if hasattr(m.visual, "vertex_attributes") else m.vertex_attributes["color"], float)[:, :3]
            col = col / (65535.0 if col.max() > 300 else 255.0 if col.max() > 2 else 1.0)
            tri.append(v[m.faces])
            buio.append(col[m.faces].mean((1, 2)) < 0.13)
        tri, buio = np.concatenate(tri), np.concatenate(buio)
        raggio = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(tri.reshape(-1, 3), np.arange(len(tri) * 3).reshape(-1, 3), process=False))
        cx, cw = orti.CROLLI[i]
        xs, zs = np.arange(x0 + 0.06, x1 - 0.06, passo), np.arange(orti.Q + 0.04, alto - 0.02, passo)
        X, Z = np.meshgrid(xs, zs)
        for y, s in ((y0, -1), (y1, 1)):
            o = np.stack([X.ravel(), Z.ravel(), np.full(X.size, -(y + s * 0.4))], 1)
            k = raggio.intersects_first(o, np.tile((0.0, 0.0, s), (len(o), 1)))
            prof = np.where(k >= 0, np.abs(tri[k][:, :, 2].mean(1) + y), 9.0)
            nero = ((k >= 0) & buio[k] & (prof < 0.16)).reshape(X.shape)
            quante, soglia = 0, 0.028
            libero = np.pad(nero, 1)
            while quante < 400:
                d = ndimage.distance_transform_edt(libero)
                a, b = np.unravel_index(d.argmax(), d.shape)
                if d[a, b] * passo < soglia:
                    if soglia < 0.028:
                        break
                    soglia = 0.018  # sotto la breccia la copertina non fa ombra: li' si chiudono anche le fessure sottili
                    libero[:, 1:-1] &= np.abs(xs - cx) < cw * 0.7
                    continue
                r = int(d[a, b])
                fascia = libero[max(a - max(r // 2, 1), 0) : a + max(r // 2, 1) + 1].all(0)
                colonna = libero[:, max(b - max(r // 2, 1), 0) : b + max(r // 2, 1) + 1].all(1)
                u0, u1 = b, b
                while u0 > 0 and fascia[u0 - 1]: u0 -= 1
                while u1 < len(fascia) - 1 and fascia[u1 + 1]: u1 += 1
                w0, w1 = a, a
                while w0 > 0 and colonna[w0 - 1]: w0 -= 1
                while w1 < len(colonna) - 1 and colonna[w1 + 1]: w1 += 1
                larga, alta = (u1 - u0 + 1) * passo, (w1 - w0 + 1) * passo
                massimo = c.a_caso(0.16, 0.34)
                if larga > massimo:  # un vuoto lungo prende piu' sassi, uno accanto all'altro
                    u1 = u0 + int(massimo / passo)
                if alta > 0.15:
                    w1 = w0 + int(c.a_caso(0.10, 0.15) / passo)
                larga, alta = (u1 - u0 + 1) * passo, (w1 - w0 + 1) * passo
                px, pz = xs[0] + ((u0 + u1) / 2 - 1) * passo, zs[0] + ((w0 + w1) / 2 - 1) * passo
                fuori = y - s * c.a_caso(0.055, 0.075) + s * 0.055 * min(larga, 0.3) / 0.3
                scheggia(c, (px, fuori, pz), (larga * 1.04, 0.13, alta * 1.04), 0, c.a_caso(-0.06, 0.06), orti.campo(c.caso), 0.98, 0.25, ((1, 1 if s < 0 else 0),))
                libero[max(w0 - 1, 0) : w1 + 2, max(u0 - 1, 0) : u1 + 2] = False
                quante += 1
            print(f"muretto {i}, lato {s:+d}: {quante} scaglie")
        # la breccia in cima: il cuore di sassi che la copertina proteggeva
        x = cx - cw * 0.62
        while x < cx + cw * 0.60:
            w = c.a_caso(0.13, 0.24)
            for y in np.arange(y0 + 0.07, y1 - 0.02, 0.15):
                giu = 0.05 * math.exp(-(((x + w / 2 - cx) / (cw * 0.32)) ** 2))
                h = c.a_caso(0.10, 0.15)
                scheggia(c, (x + w / 2, min(y + c.a_caso(0, 0.05), y1 - 0.09), alto - 0.115 - giu - h * 0.28 + c.a_caso(-0.015, 0.02)), (w * 1.08, c.a_caso(0.15, 0.20), h), c.a_caso(-0.4, 0.4), c.a_caso(-0.2, 0.2),
                         orti.campo(c.caso), 1.02, 0.15)
            x += w


# ---------------------------------------------------------------- vedetta

def muro_vedetta(c):
    """Il muro a ponente della scala della vedetta, dove esce oltre la capanna: sotto i gradini si passava con lo sguardo."""
    lungo, alto = V.PIEDE - V.Y1 + 0.10, V.SOFFITTO - V.Q + V.SOTTO

    def cima(px):
        return np.minimum(px / V.PEDATA * V.SALITA - 0.17, V.SOFFITTO - V.Q) + V.SOTTO
    V.muratura(c, lungo, alto, verso("ovest", V.PIEDE, V.X1 + 0.035, V.Q - V.SOTTO), cima=cima, muschio=lambda z: 0.12 + 0.5 * math.exp(-z / 0.35))


# ---------------------------------------------------------------- bocca della cantina

def bocca_cantina():
    """La roccia attorno alla bocca della cantina: la soglia fra la cengia e la sala, le due spalle e l'architrave. Prima c'erano falde
    della rupe disegnata per il porto senza cantina, tagliate e sospese (le toglie cantina_rupe.py), e sotto si vedeva il mare.
    Stessi strati della cengia, nello stesso posto del mondo; dove si passa la roccia si ritira e non sporge dal grigio."""
    bm = cengia.bmesh.new()
    for q in ((0.85, 5.05, 48.95, 52.4, -3.2, 0.485), (1.15, 2.72, 52.02, 54.12, -3.2, 5.75), (4.83, 5.7, 48.75, 50.38, 0.2, 5.75), (1.15, 5.7, 49.05, 50.3, 5.28, 6.3),
              (1.15, 2.72, 50.0, 54.12, 5.28, 6.3)):
        cengia.cubo(bm, *q)
    me = cengia.pelle(bm, 0.085)
    p, n = cengia.st.leggi(me)
    x, z, y = p[:, 0], p[:, 1], -p[:, 2]
    forma, fuori, _ = cengia.st.rilievo(p, n, cengia.rumore, cengia.frattale)
    lato = cengia.sfuma(1 - np.abs(n[:, 1]), 0.35, 0.8)
    piatta = n * (1, 0, 1)
    piatta /= np.maximum(np.linalg.norm(piatta, axis=1), 0.2)[:, None]
    mare = cengia.sfuma(-n[:, 0], 0.15, 0.7) * (x < 3)  # solo verso l'acqua puo' sporgere, e non si ritira oltre l'orlo della grotta (x 1,3)
    spinta = np.clip(0.6 * fuori + 0.35 * forma + 0.18 * mare, -0.22 + 0.10 * mare, mare * (0.16 + 0.30 * cengia.sfuma(z, 0.9, 1.8)))
    q = p + piatta * (spinta * lato)[:, None]
    sotto = n[:, 1] < -0.5
    q[:, 1] += np.where(sotto, 0.10 * np.abs(cengia.rumore(p, 0.9, 35)), 0)
    me.vertices.foreach_set("co", cengia.blender(q).ravel())
    cengia.st.togli(me, lambda c: c[:, 1] < -2.9)
    me = cengia.st.riduci(me, 9000)
    p, n = cengia.st.leggi(me)
    cengia.colora(me, p, cengia.crepe(p, n), 0.95)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(38))
    me.uv_layers.new(name="UVMap")
    me.materials.clear()
    me.materials.append(bpy.data.materials.new("rupe"))
    o = bpy.data.objects.new("RiempieCantina", me)
    bpy.context.scene.collection.objects.link(o)
    print(o.name, sum(len(f.vertices) - 2 for f in me.polygons), "triangoli ['rupe']")


LAVORI = {"RiempieTorre": lambda c: (scala_torre(c), angolo_ripiano(c)), "RiempieArchi": lambda c: (archi_loggia(c), sopra_la_porta(c)), "RiempieRimessa": spigolo_rimessa,
          "RiempieCase": lambda c: (camino(c), fra_le_case(c)), "RiempieVeleria": sotto_la_veleria, "RiempieScale": angolo_scale, "RiempieOrti": scaglie, "RiempieVedetta": muro_vedetta}


def costruisci(uscita):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, (nome, fai) in enumerate(LAVORI.items()):
        c = pv.Cantiere(4100 + i)
        fai(c)
        o = c.finisci(nome)
        print(nome, sum(len(p.vertices) - 2 for p in o.data.polygons), "triangoli", [m.name for m in o.data.materials])
    bocca_cantina()
    bpy.ops.export_scene.gltf(filepath=str(Path(uscita) / "riempimenti.glb"), **orti.FILE)


if __name__ == "__main__":
    costruisci(sys.argv[1])
