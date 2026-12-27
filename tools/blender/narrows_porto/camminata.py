"""Camminata nel porto grigio a telecamera di gioco: traccia, controlli e modello per il filmato.

    python camminata.py CARTELLA_DI_USCITA

Scrive camminata.json (posizioni di Wren e telecamera a 25 fotogrammi al secondo, tappe,
punti di vista proposti) e porto.json (maglie), che camminata.html disegna.
"""
import json
import math
import sys

import pianta as P

FPS, PASSO = 25, 0.05
DIETRO, DI_LATO, ALTA = 3.75, 0.4, 2.05  # telecamera di gioco proposta

# (x, y, metri al secondo da qui in poi); quota letta dal modello
STRADA = [(27.75, -7, 3.6), (27.75, 6.0, 3.6), (25.0, 7.6, 4.0), (16.2, 7.4, 3.6), (14.8, 9.0, 2.6), (14.8, 12.4, 2.6),
          (18.2, 12.4, 2.6), (18.2, 8.6, 3.4), (20.5, 7.2, 3.8), (24.6, 7.4, 3.4), (25.5, 9.5, 3.4), (25.5, 23.0, 3.4), (24.2, 24.35, 3.8),
          (13.0, 24.35, 3.8), (10.6, 22.8, 3.4), (12.6, 21.0, 3.6), (21.4, 21.0, 3.6), (22.9, 22.8, 3.6), (24.8, 24.3, 3.6), (27.2, 24.35, 3.4),
          (28.25, 25.6, 3.4), (28.25, 52.0, 3.6), (26.4, 54.0, 3.8), (18.0, 53.2, 3.8), (9.8, 52.4, 3.8), (1.5, 52.0, 3.0),
          (-17.6, 52.0, 3.0), (-18.6, 50.4, 2.6), (-16.4, 48.0, 2.0)]
LUOGHI = [("Spiaggia", 27.75, -7), ("Banchina", 25.5, 7.0), ("Loggia del pesce", 14.8, 10.0), ("Porta del porto", 25.5, 9.2),
          ("Strada delle case", 24.2, 24.35), ("Terrazza delle reti", 11.5, 22.0), ("Salita alla veleria", 28.25, 26.0),
          ("Veleria", 28.25, 37.2), ("Locanda", 27.4, 53.4), ("Ponte di corda", 1.5, 52.0), ("Promontorio", -16.4, 52.0)]


def liscia(v, s):
    """Media gaussiana di una lista, con sigma in campioni e bordi ripetuti."""
    k = int(3 * s)
    pesi = [math.exp(-0.5 * (i / s) ** 2) for i in range(-k, k + 1)]
    n = len(v)
    return [sum(p * v[min(n - 1, max(0, i + j - k))] for j, p in enumerate(pesi)) / sum(pesi) for i in range(n)]


def apri(uscita):
    """Costruisce il porto e restituisce la scena e il raggio che misura le distanze libere."""
    import bpy
    from mathutils import Vector

    P.costruisci(uscita, viste=False)
    scena = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()

    def raggio(o, verso, lungo):
        ok, p, *_ = scena.ray_cast(dg, Vector(o), Vector(verso).normalized(), distance=lungo)
        return (p - Vector(o)).length if ok else lungo
    return scena, raggio


def suolo(xs, ys, raggio, z=0.0):
    """Quota sotto i piedi in ogni punto, partendo da z."""
    zs = []
    for x, y in zip(xs, ys):
        # più raggi: fra due assi del ponte uno solo cadrebbe nel vuoto
        z = z + 1.2 - min(raggio((x + a, y + b, z + 1.2), (0, 0, -1), 6) for a, b in ((0, 0), (0.09, 0), (-0.09, 0), (0, 0.09), (0, -0.09)))
        zs.append(z)
    return zs


def maglie(scena, percorso):
    """Scrive i triangoli del porto divisi per materiale, come li legge camminata.html."""
    colori = {}
    for o in scena.objects:
        if o.type != "MESH":
            continue
        me = o.data
        me.calc_loop_triangles()
        out = colori.setdefault(me.materials[0].name, [])
        for tr in me.loop_triangles:
            for k in tr.vertices:
                out += [round(q, 3) for q in o.matrix_world @ me.vertices[k].co]
    json.dump(colori, open(percorso, "w"))


def main(uscita):
    scena, raggio = apri(uscita)
    from mathutils import Vector  # esiste solo dopo aver caricato bpy

    # strada campionata nel tempo, con curve morbide
    xs, ys = [], []
    for (ax, ay, v), (bx, by, _) in zip(STRADA, STRADA[1:]):
        n = max(1, round(math.dist((ax, ay), (bx, by)) / v * FPS))
        xs += [ax + (bx - ax) * i / n for i in range(n)]
        ys += [ay + (by - ay) * i / n for i in range(n)]
    xs += [STRADA[-1][0]] * (5 * FPS)
    ys += [STRADA[-1][1]] * (5 * FPS)
    xs, ys = liscia(xs, 6), liscia(ys, 6)
    n = len(xs)
    zs = suolo(xs, ys, raggio)
    piedi = liscia(zs, 3)
    quota = liscia(zs, 9)

    # direzione: del corpo e, più lenta, della telecamera; in fondo ci si volta verso il porto
    rotta, r = [], math.pi / 2
    for i in range(n):
        a, b = max(0, i - 3), min(n - 1, i + 3)
        dx, dy = xs[b] - xs[a], ys[b] - ys[a]
        if math.hypot(dx, dy) > 0.12:
            t = math.atan2(dy, dx)
            r += (t - r + math.pi) % (2 * math.pi) - math.pi
        rotta.append(r)
    fine = n - 5 * FPS
    verso = math.atan2(6 - ys[-1], 5 - xs[-1])
    verso = rotta[-1] + (verso - rotta[-1] + math.pi) % (2 * math.pi) - math.pi
    rotta = [q if i < fine else verso for i, q in enumerate(rotta)]
    corpo, camera = liscia(rotta, 4), liscia(rotta, 15)

    libera, pos = [], []
    for i in range(n):
        d, lato = Vector((math.cos(camera[i]), math.sin(camera[i]), 0)), Vector((math.sin(camera[i]), -math.cos(camera[i]), 0))
        perno = Vector((xs[i], ys[i], quota[i] + 1.6))
        spalla = min(DI_LATO, raggio(perno, lato, 1.0) - 0.25)
        perno += lato * spalla
        meta = perno - d * DIETRO + Vector((0, 0, ALTA - 1.6))
        dritto = meta - perno
        s = min(raggio(perno + lato * a + Vector((0, 0, b)), dritto, dritto.length) for a, b in ((0, 0), (0.2, 0), (-0.2, 0), (0, 0.2), (0, -0.2)))
        libera.append(max(0.6, min(1.0, (s - 0.2) / dritto.length + (0.0 if s < dritto.length else 1))) * dritto.length)
        pos.append((perno, dritto.normalized()))
    stretta = [min(libera[max(0, i - 8):i + 9]) for i in range(n)]
    stretta = [min(a, b) for a, b in zip(liscia(stretta, 5), libera)]
    pendenza = liscia([(quota[min(n - 1, i + 12)] - quota[max(0, i - 12)]) / max(0.3, 24 / FPS * 3.4) for i in range(n)], 10)

    foto, coperta, serie, peggio = [], 0, 0, 0
    for i in range(n):
        perno, v = pos[i]
        c = perno + v * stretta[i]
        d = Vector((math.cos(camera[i]), math.sin(camera[i]), 0))
        giu = -0.12 if i >= fine else 0.0
        t = c + d * 6 + Vector((0, 0, -0.45 + 6 * (0.3 * pendenza[i] + giu)))
        petto = Vector((xs[i], ys[i], quota[i] + 1.2))
        w = petto - c
        nascosta = raggio(c, w, w.length) < w.length - 0.3
        serie = serie + 1 if nascosta else 0
        coperta += nascosta
        if nascosta and serie == 1:
            print('coperto da', round(i / FPS, 2), 's, in', round(xs[i], 1), round(ys[i], 1))
        peggio = max(peggio, serie)
        foto.append([round(q, 3) for q in (xs[i], ys[i], piedi[i], corpo[i], *c, *t)])
    tappe, da = [], 0
    for nome, x, y in LUOGHI:
        i = min(range(da, n), key=lambda k: math.hypot(xs[k] - x, ys[k] - y) + (0.02 * (k - da)))
        tappe.append((nome, i))
        da = i

    maglie(scena, uscita + "/porto.json")
    json.dump(dict(fps=FPS, tappe=tappe, foto=foto), open(uscita + "/camminata.json", "w"))
    vicina = sum(a < 2.0 for a in stretta) / n
    print(f"{n / FPS:.0f} s; Wren coperto in {coperta} fotogrammi, al massimo {peggio / FPS:.2f} s di fila; "
          f"telecamera sotto i 2 m per il {vicina:.0%} del tempo, minimo {min(stretta):.2f} m")
    print("tappe", tappe)


if __name__ == "__main__":
    main(sys.argv[1])
