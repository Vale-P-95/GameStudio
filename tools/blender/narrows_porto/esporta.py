"""Porta il porto grigio in Godot: pezzi, collisioni, percorsi e luoghi in un solo file di dati.

    python esporta.py [FILE_DI_USCITA]

Legge le misure da pianta.py e scrive src/levels/narrows_porto/data/porto_grigio.json, che
narrows_porto.gd costruisce all'avvio. Le coordinate sono già quelle di Godot: x est, y in alto,
z verso il mare. Da rilanciare ogni volta che cambia pianta.py.
"""
import json
import math
import sys
import tempfile
from pathlib import Path

import pianta as P

USCITA = Path(__file__).parents[3] / "src/levels/narrows_porto/data/porto_grigio.json"
CONCAVI = ("arco", "Torus")
# Wren scavalca da sola ciò che è alto fino a 1,2 m (vault_max_height): un parapetto sul vuoto
# ferma invece chi ci corre contro, e si passa solo saltando apposta
PARAPETTO_FERMA = 1.3
MARE = -0.3

# dove finisce il modello: muri invisibili (x0, x1, y0, y1, z0, z1)
LIMITI = {"Fine dell'uscita a piedi": (48.0, 48.5, 52.4, 56.0, P.LOCANDA, P.LOCANDA + 6)}

# nome: (x, y, quota, direzione dello sguardo)
LUOGHI = {
    "Spiaggia": (27.75, -7.0, 0.0, (0, 1)),
    "Banchina": (25.5, 7.0, P.BANCHINA, (-1, 0.1)),
    "Loggia del pesce": (14.8, 8.4, P.BANCHINA, (0, 1)),
    "Rimessa delle barche": (33.0, 8.6, P.BANCHINA, (0, 1)),
    "Torre": (2.6, 7.0, P.BANCHINA, (-0.6, -1)),
    "Piede dei pioli": (-0.2, 1.4, P.RIPIANO[4], (-1, -0.6)),
    "Galleria della torre": (-2.7, 4.0, P.TORRE_PIANO, (1, 0.3)),
    "Porta del porto": (25.5, 8.4, P.BANCHINA, (0, 1)),
    "Strada delle case": (24.2, 24.35, P.TERRAZZA, (-1, 0)),
    "Terrazza delle reti": (13.2, 21.5, P.TERRAZZA, (-0.3, -1)),
    "Casa": (17.3, 24.4, P.TERRAZZA, (0, 1)),
    "Salita alla veleria": (28.25, 24.6, P.TERRAZZA, (0, 1)),
    "Veleria": (28.25, 37.6, P.VELERIA, (-1, 0.4)),
    "Locanda": (18.0, 52.4, P.LOCANDA, (0, 1)),
    "Ponte di corda": (2.6, 52.0, P.LOCANDA, (-1, 0)),
    "Promontorio": (-16.4, 50.5, P.LOCANDA, (0.7, -1)),
}


def punto(x, y, z):
    """Da Blender (z in alto) a Godot (y in alto)."""
    return [round(x, 3), round(z, 3), round(-y, 3)]


def e_scatola(vertici):
    """Vero se gli otto vertici sono gli angoli di una scatola dritta."""
    return len(vertici) == 8 and all(len({v[i] for v in vertici}) == 2 for i in range(3))


def main(uscita):
    import bpy  # prima di bmesh, che arriva con lui
    import bmesh

    with tempfile.TemporaryDirectory() as t:
        P.costruisci(t, viste=False)
        percorsi = json.loads((Path(t) / "percorsi.json").read_text())
    pezzi = []
    for o in bpy.context.scene.objects:
        me = o.data
        nome = o.name.split(".")[0]
        # facce verso l'esterno: in Godot il rovescio non si vede e non regge
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.to_mesh(me)
        b.free()
        me.calc_loop_triangles()
        v = [punto(*(o.matrix_world @ a.co)) for a in me.vertices]
        p = dict(nome=nome, materiale=me.materials[0].name)
        if nome == "mare":
            continue  # lo disegna la scena: è acqua, non un pavimento
        if e_scatola(v):
            p["scatola"] = [min(a[i] for a in v) for i in range(3)] + [max(a[i] for a in v) for i in range(3)]
        else:
            p["vertici"] = [c for a in v for c in a]
            # Godot vuole le facce in senso orario
            p["facce"] = [i for f in me.loop_triangles for i in reversed(f.vertices)]
            p["concavo"] = nome in CONCAVI
        if nome.startswith("piano di "):
            del p["materiale"]  # regge il corpo e non si vede
        pezzi.append(p)
        if nome == "balaustra della torre":
            q = [c + (PARAPETTO_FERMA - 1.0 if i % 3 == 1 and c > P.TORRE_PIANO + 0.5 else 1.0 if i % 3 == 1 else 0) for i, c in enumerate(p["vertici"])]
            pezzi.append(dict(nome="ferma al parapetto", vertici=[round(c, 3) for c in q], facce=p["facce"], concavo=False))
        if nome in ("parapetto", "parapetto del ripiano"):
            s = p["scatola"]
            pezzi.append(dict(nome="ferma al parapetto", scatola=s[:1] + [s[4]] + s[2:4]
                              + [round(s[4] - 1.0 + PARAPETTO_FERMA, 3)] + s[5:]))
    for nome, (x, y, z, verso, largo, n, alto, pedata) in P.SCALE.items():
        # Wren sale su un piano liscio che tocca gli spigoli, i piedi trovano i gradini veri: contro
        # ogni alzata il corpo si fermerebbe e la salita sarebbe a scatti
        ux, uy = {"y": (0, 1), "x": (1, 0), "-x": (-1, 0)}[verso]
        m, lungo = largo / 2, (n - 1) * pedata
        v = [punto(x + ux * a - uy * b, y + uy * a + ux * b, q) for b in (-m, m)
             for a, q in ((-pedata, z), (lungo, z + alto), (lungo, z - 0.6), (-pedata, z - 0.6))]
        pezzi.append(dict(nome="piano di " + nome, vertici=[c for p in v for c in p], concavo=False,
                          facce=[0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]))
    for p in pezzi:
        if p["nome"] in P.SCALE or p["nome"] == "Scala a giro":
            p["gradino"] = True
    for nome, (x0, x1, y0, y1, z0, z1) in LIMITI.items():
        pezzi.append(dict(nome=nome, scatola=punto(x0, y1, z0) + punto(x1, y0, z1)))
    dati = dict(
        generato_da="tools/blender/narrows_porto/esporta.py",
        mare=MARE,
        pezzi=pezzi,
        percorsi={n: dict(principale=pr, punti=[punto(*p, q) for p in punti], arrivo=percorsi[n]["profilo"][-1][1])
                  for n, (pr, q, punti) in P.PERCORSI.items()},
        luoghi={n: dict(punto=punto(x, y, z), gradi=round(math.degrees(math.atan2(-dx, dy)), 1))
                for n, (x, y, z, (dx, dy)) in LUOGHI.items()},
    )
    # le salite che cambiano quota lungo la via: ogni punto ha la sua
    dati["salite"] = {"Scala a giro della torre": [punto(*q) for q in [(0.6, 4.0, 4.5), (-1.05, 4.0, 5.6), *P.GIRO.cammino()]]}
    dati["scale_a_pioli"] = [dict(nome=n, piede=punto(*piede), cima=punto(*cima), verso=[round(v[0], 4), round(-v[1], 4)], uscita=punto(*uscita))
                             for n, (piede, cima, v, uscita) in P.SCALE_A_PIOLI.items()]
    righe = json.dumps(dati, ensure_ascii=False).replace('{"nome"', '\n{"nome"')
    Path(uscita).write_text(righe + "\n")
    print(f"{len(pezzi)} pezzi, {Path(uscita).stat().st_size / 1000:.0f} kB in {uscita}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else USCITA)
