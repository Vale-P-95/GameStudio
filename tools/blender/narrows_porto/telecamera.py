"""Prove di telecamera dietro la spalla nel porto grigio: stesso percorso, inquadrature diverse.

    python telecamera.py CARTELLA_DI_USCITA

Scrive porto.json e un giro-NOME.json per ogni versione, che camminata.html disegna con
?giro=giro-NOME.json&wren=char_wren_v01.glb
"""
import json
import math
import sys

import camminata as C
import pianta as P

FPS, FOV = 30, 53.0
LARGO = math.tan(math.radians(FOV / 2)) * 16 / 9  # metà larghezza dell'immagine a 1 m di distanza

# nome: (metri dietro, posizione di Wren da 0 a 1 nella larghezza dell'immagine)
VERSIONI = {
    "vicina": (2.8, 0.40),
    "media": (3.6, 0.40),
    "lontana": (4.8, 0.40),
    "quasi-al-centro": (3.6, 0.46),
    "molto-a-sinistra": (3.6, 0.33),
    "proposta": (None, None),  # cambia da sola: vedi viva()
}

# tratti (x, y, metri al secondo da qui in poi); fra un tratto e l'altro c'è uno stacco
TRATTI = [
    ("Camminata", [(9.0, 7.8, 1.6), (15.4, 7.2, 3.4)]),
    ("Corsa", [(15.4, 7.2, 5.4), (23.0, 6.9, 4.4)]),
    ("Porta e scale", [(23.0, 6.9, 3.2), (25.5, 9.4, 3.0), (25.5, 23.0, 3.2)]),
    ("Strada delle case", [(25.5, 23.0, 3.4), (23.6, 24.3, 4.2), (13.4, 24.3, 1.8), (10.8, 23.0, 1.7), (9.6, 21.0, 0)]),
    ("Ponte di corda", [(3.6, 52.0, 2.6), (-13.5, 52.0, 0)]),
]


def viva(v, stretto):
    """Versione proposta: vicina quando si cammina, più lontana in corsa, più vicina nei passaggi stretti."""
    corsa = min(1.0, max(0.0, (v - 1.8) / 3.2))
    d = 3.2 + 1.2 * corsa
    return (min(d, 3.0) if stretto < 3.4 else d), 0.40 + 0.03 * corsa, FOV + 5 * corsa


def campiona(punti):
    """Posizioni nel tempo lungo una spezzata, con velocità che cambia in modo graduale."""
    lungo = [0.0]
    for a, b in zip(punti, punti[1:]):
        lungo.append(lungo[-1] + math.dist(a[:2], b[:2]))
    fuori, s, v = [], 0.0, punti[0][2]
    while s < lungo[-1]:
        k = max(i for i in range(len(punti) - 1) if lungo[i] <= s)
        u = (s - lungo[k]) / (lungo[k + 1] - lungo[k])
        fuori.append(tuple(punti[k][j] + (punti[k + 1][j] - punti[k][j]) * u for j in (0, 1)))
        v += (punti[k][2] - v) * 0.06
        s += max(0.4, v) / FPS
    return [p[0] for p in fuori], [p[1] for p in fuori]


def percorso(tratti, raggio, partenza):
    """Campiona i tratti continui e restituisce posizione, quota, direzione e velocità."""
    punti = [p for _, t in tratti for p in t[:-1]] + [tratti[-1][1][-1]]
    xs, ys = campiona(punti)
    if tratti[-1][1][-1][2] == 0:
        xs, ys = xs + [xs[-1]] * int(1.6 * FPS), ys + [ys[-1]] * int(1.6 * FPS)
    xs, ys = C.liscia(xs, 9), C.liscia(ys, 9)
    n = len(xs)
    zs = C.suolo(xs, ys, raggio, partenza)
    rotta, r = [], math.atan2(ys[8] - ys[0], xs[8] - xs[0])
    vel = []
    for i in range(n):
        a, b = max(0, i - 3), min(n - 1, i + 3)
        dx, dy = xs[b] - xs[a], ys[b] - ys[a]
        vel.append(math.hypot(dx, dy) / ((b - a) / FPS))
        if vel[-1] > 0.4:
            t = math.atan2(dy, dx)
            r += (t - r + math.pi) % (2 * math.pi) - math.pi
        rotta.append(r)
    return dict(x=xs, y=ys, piedi=C.liscia(zs, 4), quota=C.liscia(zs, 12), corpo=C.liscia(rotta, 5), vista=C.liscia(rotta, 20), vel=C.liscia(vel, 5))


def segui(p, versione, raggio):
    """Fotogrammi della telecamera dietro la spalla per una versione."""
    from mathutils import Vector

    n = len(p["x"])
    dietro, quota = VERSIONI[versione]
    assi, vuoti = [], []
    for i in range(n):
        d = Vector((math.cos(p["vista"][i]), math.sin(p["vista"][i]), 0))
        lato = Vector((d.y, -d.x, 0))
        perno = Vector((p["x"][i], p["y"][i], p["quota"][i] + 1.55))
        destra, sinistra = raggio(perno, lato, 6), raggio(perno, -lato, 6)
        assi.append((perno, d, lato, destra))
        vuoti.append(destra + sinistra)
    voluta = [viva(v, s) if dietro is None else (dietro, quota, FOV) for v, s in zip(p["vel"], C.liscia(vuoti, 4))]
    if dietro is None:
        voluta = list(zip(*[C.liscia(list(c), 16) for c in zip(*voluta)]))
    # spazio a destra: si restringe e si riapre piano, prima di arrivare al muro
    destre = [a[3] for a in assi]
    destre = C.liscia([min(destre[max(0, i - 20):i + 21]) for i in range(n)], 6)
    # quanto si può arretrare senza toccare muri, tenendo Wren nello stesso punto dell'immagine
    libera = []
    for (perno, d, lato, _), (dist, dove, _), destra in zip(assi, voluta, destre):
        spalla = min(dist * LARGO * (1 - 2 * dove), destra - 0.3)
        via = lato * spalla - d * dist + Vector((0, 0, 0.13 * dist))
        lungo = via.length
        s = min(raggio(perno + lato * a + Vector((0, 0, b)), via, lungo + 0.25) for a, b in ((0, 0), (0.18, 0), (-0.18, 0), (0, 0.18), (0, -0.18)))
        libera.append((min(1.0, max(0.25, (s - 0.25) / lungo)), via))
    stretta = [min(k for k, _ in libera[max(0, i - 20):i + 21]) for i in range(n)]
    stretta = [min(a, b[0]) for a, b in zip(C.liscia(stretta, 6), libera)]
    su = C.liscia([(p["quota"][min(n - 1, i + 14)] - p["quota"][max(0, i - 14)]) / max(0.4, 28 / FPS * p["vel"][i]) for i in range(n)], 12)
    foto, minimo, coperto = [], 9.0, 0
    for i in range(n):
        perno, d, _, _ = assi[i]
        c = perno + libera[i][1] * stretta[i]
        t = c + d * 6 + Vector((0, 0, -0.75 + 1.6 * su[i]))
        petto = Vector((p["x"][i], p["y"][i], p["quota"][i] + 1.2))
        coperto += raggio(c, petto - c, (petto - c).length) < (petto - c).length - 0.3
        minimo = min(minimo, (c - perno).length)
        foto.append([round(q, 3) for q in (p["x"][i], p["y"][i], p["piedi"][i], p["corpo"][i], *c, *t, voluta[i][2], p["vel"][i])])
    return foto, minimo, coperto


def main(uscita):
    scena, raggio = C.apri(uscita)
    C.maglie(scena, uscita + "/porto.json")
    giri = [percorso(TRATTI[:-1], raggio, P.BANCHINA), percorso(TRATTI[-1:], raggio, P.LOCANDA)]
    tappe, da = [], 0
    for g, tratti in zip(giri, (TRATTI[:-1], TRATTI[-1:])):
        for nome, t in tratti:
            tappe.append((nome, da + min(range(len(g["x"])), key=lambda k: math.dist((g["x"][k], g["y"][k]), t[0][:2]))))
        da += len(g["x"])
    for nome in VERSIONI:
        parti = [segui(g, nome, raggio) for g in giri]
        foto = [f for p in parti for f in p[0]]
        json.dump(dict(fps=FPS, tappe=tappe, foto=foto), open(f"{uscita}/giro-{nome}.json", "w"))
        print(f"{nome}: {len(foto) / FPS:.1f} s, distanza minima {min(p[1] for p in parti):.2f} m, Wren coperto in {sum(p[2] for p in parti)} fotogrammi")
    print("tappe", [(n, round(i / FPS, 2)) for n, i in tappe])


if __name__ == "__main__":
    main(sys.argv[1])
