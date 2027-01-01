"""Il mucchio d'alghe degli orti: il concime portato su dalla spiaggia, in tre livelli. Lo chiama ortaggi.py.

    python3 mucchio_alghe.py CARTELLA      rifa' il foglio delle laminarie (laminaria_colore, laminaria_normali)

Da foto vere (fonti in assets/art/environments/narrows_riva/README.md): la laminaria e' un gambo tondo che si apre in cinque o sei nastri
lunghi e lucidi, olivastri, ambra dove la luce li attraversa, con l'orlo arricciato e piu' chiaro; il fuco sta fra i nastri a ciuffi, con le
vescichette; quello vecchio, in basso, e' nero e opaco; le punte rimaste al sole sbiancano.
"""
import math
import sys

import numpy as np
from PIL import Image

LARGO, PROFONDO, ALTO = 0.86, 0.66, 0.36  # mezzi assi e altezza del cumulo (m): la parte alta sta nell'ingombro grigio
# le forcate: centro, larghezza e altezza di ognuna (m, e quota di ALTO)
FORCATE = ((0.14, 0.02, 0.36, 0.34, 0.86), (-0.44, 0.12, 0.28, 0.28, 0.80), (0.50, -0.20, 0.24, 0.24, 0.50), (-0.12, -0.34, 0.30, 0.20, 0.42), (0.34, 0.32, 0.26, 0.20, 0.40))
FOGLIO = (4096, 2048)  # le alghe della riva
FUCO = [((i % 4) * 640 + 5, (i // 4) * 1024 + 6, (i % 4) * 640 + 635, (i // 4) * 1024 + 1018) for i in range(8)]
VERDI, ROSSE = ((2620, 6, 2920, 1016), (2950, 6, 3320, 1016)), ((3350, 6, 4060, 650), (3370, 690, 4070, 1340), (3370, 1366, 4070, 2030))
LATO = 1024
NASTRI = [(4, 4, 204, 1020), (214, 4, 414, 1020), (424, 4, 624, 1020)]  # fresco, scuro, sbiancato; oltre 0,62 il materiale cambia alga


def quota(x, y):
    """Il cumulo: forcate buttate una accanto all'altra, basse e larghe, con una sella in mezzo; niente cupola."""
    a = math.atan2(y, x)
    bordo = 1 + 0.10 * math.sin(2 * a + 0.6) + 0.08 * math.sin(3 * a + 4.0) + 0.05 * math.sin(7 * a + 2.0)
    r = math.hypot(x / LARGO, y / PROFONDO) / bordo
    if r >= 1:
        return 0.0
    somma = sum(h * math.exp(-(((x - cx) / lx) ** 2 + ((y - cy) / ly) ** 2)) for cx, cy, lx, ly, h in FORCATE)
    gobbe = 0.03 * math.sin(x * 8 + 1) * math.cos(y * 10)
    return (ALTO * min(somma, 1.08) + gobbe) * min((1 - r) * 2.6, 1.0) ** 0.8


def mucchio(nome, seme):
    from mathutils import Vector
    from pianta_viva import SU, Pianta

    r, P = np.random.default_rng(seme), Pianta(nome, "laminaria", "alghe")

    def normale(x, y, e=0.04):
        return Vector((quota(x - e, y) - quota(x + e, y), quota(x, y - e) - quota(x, y + e), 2 * e)).normalized()

    def striscia(k, assi, largo, pezzo, foglio, quale, tono, bagnata, colonne=1, onda=0.0, fase=0.0, radice=0.5, rovescia=False):
        """Nastro lungo `assi`; l'orlo si arriccia di `onda` volte la larghezza, prima da una parte e poi dall'altra."""
        x0, y0, x1, y1 = pezzo
        m, base = len(assi) - 1, None
        for i, (p, n, l) in enumerate(assi):
            t = i / m
            for j in range(colonne + 1):
                s = j / colonne * 2 - 1
                su = onda * largo * abs(s) * math.sin(fase + i * 2.1 + (1.3 if s > 0 else 0)) + (0.05 * largo * (1 - s * s) if colonne > 1 else 0)
                q = p + l * (largo * 0.5 * s) + n * su
                u = x1 - (x1 - x0) * j / colonne if rovescia else x0 + (x1 - x0) * j / colonne
                a = P.vertice(k, q, (n + l * s * 0.35).normalized(), (u / foglio[0], 1 - (y0 + (y1 - y0) * t) / foglio[1]), (tono, radice + (1 - radice) * t, fase % 1.0, bagnata))
                base = a if base is None else base
        for i in range(m):
            for j in range(colonne):
                a = base + i * (colonne + 1) + j
                P.l[k][1].append((a, a + 1, a + colonne + 2, a + colonne + 1))
                P.l[k][5].append(quale)

    def percorso(x, y, verso, lungo, passi, sopra, piega, caso):
        """Scende lungo il cumulo e poi si stende per terra."""
        assi, p = [], Vector((x, y, 0))
        for i in range(passi + 1):
            n = normale(p.x, p.y)
            giu = Vector((n.x, n.y, 0))
            piano = Vector((math.cos(verso), math.sin(verso), 0)) + giu * 0.55
            d = (piano - n * piano.dot(n)).normalized()
            z = quota(p.x, p.y) + 0.012 + sopra * (1 - 0.6 * i / passi) + 0.016 * (1 + math.sin(i * 1.9 + x * 20))
            assi.append((Vector((p.x, p.y, z)), n, d.cross(n).normalized()))
            p = p + d * lungo / passi
            verso = math.atan2(d.y, d.x) + piega / passi + caso.normal(0, 0.11)
        return assi

    def a_caso(fuori):
        a, d = r.uniform(0, 6.283), fuori * math.sqrt(r.random())
        return math.cos(a) * d * LARGO, math.sin(a) * d * PROFONDO, a

    # il cuore: scuro e chiuso, cosi' fra un nastro e l'altro non si vede attraverso
    x0, y0, x1, y1 = NASTRI[1]
    for k, (giri, spicchi) in enumerate(((6, 18), (4, 12), (3, 9))):
        rete = []
        for i in range(giri + 1):
            for j in range(spicchi + 1):
                a, d = j / spicchi * 2 * math.pi, i / giri * 1.0
                x, y = math.cos(a) * d * LARGO, math.sin(a) * d * PROFONDO
                rete.append(P.vertice(k, (x, y, quota(x, y) - 0.02), tuple(normale(x, y)), ((x0 + 60 + 80 * (j % 2)) / LATO, 1 - (300 + 400 * d) / LATO), (0.45, 1.0, 0, 0.3)))
        for i in range(giri):
            for j in range(spicchi):
                a = i * (spicchi + 1) + j
                P.l[k][1].append((rete[a], rete[a + spicchi + 1], rete[a + spicchi + 2], rete[a + 1]))
                P.l[k][5].append(0)

    # il fuco: sotto il vecchio, nero e opaco; sopra il fresco
    for i in range(230):
        vecchio = i < 120
        x, y, a = a_caso(1.0 if vecchio else 0.9)
        lungo, s = r.uniform(0.24, 0.40), int(r.integers(1 << 30))
        pezzo, verso, tono = FUCO[int(r.integers(8))], a + r.normal(0, 0.9), r.uniform(0.9, 1.5) if vecchio else r.uniform(1.7, 2.9)
        bagnata = r.uniform(0.35, 0.6) if vecchio else r.uniform(0.75, 1.0)
        for k, passi in enumerate((4, 2, 1)):
            if k == 0 or (k == 1 and i % 2 == 0) or (k == 2 and i % 6 == 0):
                striscia(k, percorso(x, y, verso, lungo, passi, 0.0 if vecchio else 0.03, 0.4, np.random.default_rng(s)), lungo * (0.60, 0.72, 1.0)[k], pezzo, FOGLIO, 1, tono, bagnata, 1, 0.06, i * 0.37, 0.3, i % 2 == 0)

    # qualche brandello di lattuga di mare e di alga rossa: da lontano dicono subito che e' roba di mare
    for i in range(9):
        x, y, a = a_caso(0.95)
        verde = i < 5
        pezzo = VERDI[i % 2] if verde else ROSSE[i % 3]
        lungo, s = r.uniform(0.16, 0.30), int(r.integers(1 << 30))
        for k, passi in enumerate((4, 2, 1)):
            if k < 2 or i % 4 == 0:
                striscia(k, percorso(x, y, a + r.normal(0, 0.8), lungo, passi, 0.07, 0.3, np.random.default_rng(s)), lungo * (0.42 if verde else 0.85), pezzo, FOGLIO, 1, r.uniform(1.0, 1.5), 1.0, 2 if k == 0 else 1, 0.12, i * 0.7, 0.5)

    # le laminarie: un gambo e i suoi nastri a ventaglio, buttate una sull'altra
    for i in range(40):
        # una pianta su tre scavalca la cima, che altrimenti resta scoperta
        x, y, a = a_caso(0.45 if i % 3 == 0 else 0.70)
        verso = a + (math.pi if i % 3 == 0 else 0) + r.normal(0, 0.5 if i % 3 == 0 else 1.2)
        quale = 0 if r.random() < 0.68 else 1
        tono, bagnata, alta = r.uniform(0.62, 1.0), r.uniform(0.8, 1.0), 0.03 + 0.05 * i / 40
        for j in range(int(r.integers(4, 7))):
            apre = (j - 2.3) * 0.34 + r.normal(0, 0.08)
            lungo, largo, s = r.uniform(0.60, 1.25), r.uniform(0.075, 0.130), int(r.integers(1 << 30))
            pezzo = NASTRI[2] if r.random() < 0.004 else NASTRI[quale]
            for k, (passi, colonne) in enumerate(((10, 2), (5, 1), (3, 1))):
                if k == 0 or (k == 1 and j % 2 == 0) or (k == 2 and j == 0):
                    striscia(k, percorso(x, y, verso + apre * 0.8, lungo, passi, alta + 0.008 * j, apre * 0.5 + 0.5 * math.sin(i * 2.3), np.random.default_rng(s)), largo * (1, 1.5, 2.8)[k], pezzo, (LATO, LATO), 0, tono, bagnata, colonne, 0.20, s % 628 / 100, 0.42)
        if i % 5 > 2:
            continue
        # il gambo esce dal mucchio dalla parte opposta ai nastri
        indietro = Vector((-math.cos(verso), -math.sin(verso), 0))
        p0 = Vector((x, y, quota(x, y) + alta + 0.02))
        q = p0 + indietro * r.uniform(0.16, 0.30)
        q.z = max(quota(q.x, q.y) + r.uniform(0.03, 0.10), 0.02)
        gambo = [p0, (p0 + q) / 2 + SU * 0.025 + Vector((-indietro.y, indietro.x, 0)) * r.choice((-1, 1)) * r.uniform(0.04, 0.08), q]
        for k, lati in enumerate((6, 4)):
            prima = None
            for h, c in enumerate(gambo):
                d = (gambo[min(h + 1, 2)] - gambo[max(h - 1, 0)]).normalized()
                u = d.orthogonal().normalized()
                anello = []
                for w in range(lati + 1):
                    b = w / lati * 2 * math.pi
                    n = u * math.cos(b) + d.cross(u) * math.sin(b)
                    anello.append(P.vertice(k, c + n * (0.011 - 0.002 * h), n, ((NASTRI[1][0] + 70 + 60 * w / lati) / LATO, 1 - (200 + 200 * h) / LATO), (1.5, 1.0, 0, 0.9)))
                if prima:
                    for w in range(lati):
                        P.l[k][1].append((prima[w], prima[w + 1], anello[w + 1], anello[w]))
                        P.l[k][5].append(0)
                prima = anello
    # i gambi: corde tonde e lucide, arrotolate in cima e di lato, con il piede a dita che le teneva allo scoglio
    def gambo_lungo(x, y, verso, lungo, piega, grosso, alza):
        for k, (passi, lati) in enumerate(((16, 7), (8, 4), (4, 3))):
            p, v, punti = Vector((x, y, 0)), verso, []
            for h in range(passi + 1):
                t = h / passi
                punti.append(Vector((p.x, p.y, max(quota(p.x, p.y), 0) + grosso * 0.8 + 0.075 * min(quota(p.x, p.y) / 0.12, 1) + 0.012 + alza * math.sin(t * math.pi))))
                p = p + Vector((math.cos(v), math.sin(v), 0)) * lungo / passi
                v += piega / passi * (0.5 + t)
            prima = None
            for h, c in enumerate(punti):
                t, d = h / passi, (punti[min(h + 1, passi)] - punti[max(h - 1, 0)]).normalized()
                u = d.cross(SU).normalized()
                raggio = grosso * 1.35 * (1.15 - 0.5 * t) * (1, 1.15, 1.5)[k]
                anello = []
                for w in range(lati + 1):
                    b = w / lati * 2 * math.pi
                    n = u * math.cos(b) + d.cross(u) * math.sin(b)
                    anello.append(P.vertice(k, c + n * raggio, n, ((NASTRI[0][0] + 70 + 60 * w / lati) / LATO, 1 - (150 + 500 * t) / LATO), (1.0, 1.0, 0, 1.0)))
                if prima:
                    for w in range(lati):
                        P.l[k][1].append((prima[w], prima[w + 1], anello[w + 1], anello[w]))
                        P.l[k][5].append(0)
                prima = anello
            if k == 0:  # le dita del piede
                fuori = (punti[0] - punti[1]).normalized()
                for q in range(7):
                    b = q / 7 * 6.283
                    lato = (fuori.cross(SU).normalized() * math.cos(b) + SU * math.sin(b) * 0.7)
                    p0, p1, p2 = punti[0], punti[0] + fuori * 0.035 + lato * 0.03, punti[0] + fuori * 0.05 + lato * 0.055
                    for da, al in ((p0, p1), (p1, p2)):
                        w = (al - da).cross(SU).normalized() * grosso * 0.35
                        n = (lato + SU).normalized()
                        quattro = [P.vertice(0, c, n, ((NASTRI[1][0] + 100) / LATO, 0.6), (1.5, 1.0, 0, 0.6)) for c in (da - w, da + w, al + w, al - w)]
                        P.l[0][1].append(tuple(quattro))
                        P.l[0][5].append(0)

    for x, y, verso, lungo, piega, grosso, alza in (
        (-0.10, -0.20, 0.3, 1.25, 7.6, 0.015, 0.03), (0.30, 0.16, 2.6, 1.05, -6.8, 0.013, 0.05), (-0.46, 0.06, 4.4, 0.95, 5.6, 0.014, 0.03),
        (0.62, -0.24, 5.6, 0.90, 4.4, 0.013, 0.0), (-0.30, -0.52, 3.5, 0.95, -4.6, 0.014, 0.0), (-0.98, 0.22, 2.2, 0.80, 5.0, 0.013, 0.0), (0.12, 0.44, 0.6, 1.0, 5.2, 0.013, 0.02)):
        gambo_lungo(x, y, verso, lungo, piega, grosso, alza)

    # le alghe cadute portandole verso le aiuole (dalla parte di x negativo) e qualcuna attorno
    for i in range(12):
        if i < 9:
            x, y = -0.95 - 0.13 * i + r.normal(0, 0.08), 0.15 + r.normal(0, 0.28)
        else:
            a = r.uniform(-1.8, 1.8)
            x, y = math.cos(a) * 1.15, math.sin(a) * 0.95
        verso = r.uniform(0, 6.283)
        for j in range(int(r.integers(1, 4))):
            lungo, s = r.uniform(0.30, 0.70), int(r.integers(1 << 30))
            for k, (passi, colonne) in enumerate(((8, 2), (4, 1), (2, 1))):
                if k < 2 or j == 0:
                    striscia(k, percorso(x, y, verso + j * 0.45, lungo, passi, 0.004 * j, r.normal(0, 0.8) if k == 0 else 0.3, np.random.default_rng(s)), r.uniform(0.070, 0.115) * (1, 1.2, 1.8)[k], NASTRI[(i + j) % 2], (LATO, LATO), 0, r.uniform(0.6, 1.0), r.uniform(0.6, 0.95), colonne, 0.20, s % 628 / 100, 0.55)
    P.finisci()


# ---------------------------------------------------------------- il foglio


def _rumore(r, alto, largo, passo_y, passo_x):
    """Macchie morbide allungate, fra 0 e 1."""
    from scipy.ndimage import zoom

    g = r.random((alto // passo_y + 4, largo // passo_x + 4))
    z = zoom(g, (passo_y, passo_x), order=3)[passo_y:passo_y + alto, passo_x:passo_x + largo]
    return np.clip(z, 0, 1)


def foglio(cartella):
    from scipy.ndimage import distance_transform_edt, gaussian_filter

    r = np.random.default_rng(12)
    colore, alfa = np.zeros((LATO, LATO, 3)), np.zeros((LATO, LATO))
    alto_, velo = np.zeros((LATO, LATO)), np.zeros((LATO, LATO))
    # lineari: in mezzo, all'orlo, verso la punta
    tinte = (((0.085, 0.055, 0.013), (0.150, 0.100, 0.022), (0.135, 0.070, 0.016)), ((0.046, 0.027, 0.010), (0.090, 0.052, 0.015), (0.080, 0.036, 0.012)), ((0.25, 0.175, 0.080), (0.36, 0.27, 0.14), (0.20, 0.11, 0.045)))
    for (x0, y0, x1, y1), (mezzo, bordo, punta) in zip(NASTRI, tinte):
        h, w = y1 - y0, x1 - x0
        y, x = np.mgrid[0:h, 0:w]
        t, s = y / h, x / w * 2 - 1
        sfrangia = 0.10 * (_rumore(r, h, w, 24, w)[:, :1] - 0.5) + 0.05 * (_rumore(r, h, w, 7, w)[:, :1] - 0.5)
        semi = np.interp(t[:, 0], [0, 0.05, 0.2, 0.7, 0.93, 1.0], [0.34, 0.55, 0.84, 0.90, 0.80, 0.42])
        larga_s = semi + sfrangia[:, 0] * np.interp(t[:, 0], [0, 0.1, 1], [0.1, 0.8, 1.4])
        larga_d = semi + np.roll(sfrangia[:, 0], 211) * np.interp(t[:, 0], [0, 0.1, 1], [0.1, 0.8, 1.4])
        dentro = np.where(s < 0, -s < larga_s[:, None], s < larga_d[:, None])
        for _ in range(7):  # morsi e strappi verso la punta
            cy, cx, g = r.uniform(0.45, 0.97) * h, r.choice([0.12, 0.88]) * w + r.normal(0, 8), r.uniform(5, 15)
            dentro &= ((y - cy) / 1.7) ** 2 + (x - cx) ** 2 > g * g
        da_orlo = distance_transform_edt(np.pad(dentro, 1))[1:-1, 1:-1]
        orlo = np.exp(-da_orlo / 7.0)
        vene = _rumore(r, h, w, 128, 4) * 0.6 + _rumore(r, h, w, 64, 2) * 0.4
        bolle = gaussian_filter(_rumore(r, h, w, 40, 32), 2)
        macchie = _rumore(r, h, w, 64, 32)
        c = np.array(mezzo) * (1 - orlo[..., None]) + np.array(bordo) * orlo[..., None]
        k = (np.clip(t - 0.5, 0, 1) * 1.6 * macchie)[..., None]
        c = c * (1 - k) + np.array(punta) * k
        c *= (0.72 + 0.16 * vene + 0.30 * (macchie - 0.5) + 0.22 * (bolle - 0.5))[..., None]
        punti = gaussian_filter((r.random((h, w)) > 0.9996).astype(float), 1.1) * 7
        c *= 1.75  # i vertici tengono il tono solo fino a 1: il chiaro sta qui
        c += np.clip(punti, 0, 1)[..., None] * 0.12  # crosticine di briozoi e sale
        # fuori dalla sagoma continua il colore piu' vicino, cosi' il bordo non si sporca da lontano
        vicino = distance_transform_edt(~dentro, return_distances=False, return_indices=True)
        c = c[vicino[0], vicino[1]]
        colore[y0:y1, x0:x1], alfa[y0:y1, x0:x1] = c, dentro
        arriccia = np.sin(t * 30 + 2.5 * np.sign(s) + 3 * macchie) * np.clip(np.abs(s) - 0.55, 0, 1) * 3.2
        alto_[y0:y1, x0:x1] = bolle * 7.0 + vene * 0.04 + arriccia - 1.2 * orlo
        velo[y0:y1, x0:x1] = 0.35 + 0.6 * orlo
    alfa = gaussian_filter(alfa, 0.7)
    a = gaussian_filter(alto_, 1.0)
    nx, ny = -np.gradient(a, axis=1), np.gradient(a, axis=0)
    l = np.sqrt(nx ** 2 + ny ** 2 + 1)
    for nome, dati in (("laminaria_colore", np.dstack([np.clip(colore, 0, 1) ** (1 / 2.2), alfa])), ("laminaria_normali", np.dstack([nx / l / 2 + 0.5, ny / l / 2 + 0.5, velo]))):
        Image.fromarray((np.clip(dati, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f"{cartella}/{nome}.webp", quality=93, method=4, exact=True)
        print(nome, flush=True)


if __name__ == "__main__":
    foglio(sys.argv[1])
