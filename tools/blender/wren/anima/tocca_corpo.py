"""Mani e avambracci che entrano nel corpo e nei vestiti: li misura sulla maglia vera e dice di quanto scostare il braccio.

Dal mezzo del busto (o della coscia) si tira un raggio verso l'esterno che passa per il punto della mano: se oltre il
punto c'e' ancora vestito, il punto e' dentro, e la distanza e' quanto manca per uscire.
Uso: python3 tocca_corpo.py uscita.blend [passo]   stampa i fotogrammi oltre 5 mm e il peggiore, per lato.
"""

import sys

import bpy  # isort: skip  (va prima di mathutils: bpy da Python carica i moduli di Blender)
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LIVELLO = "_l1"
BRACCIO = ("w_giacca", "w_bracciale", "wren_mano_dx", "wren_mano_sx")
BUSTO = ("w_giacca", "w_farsetto", "w_farsetto_sotto", "w_braghe", "w_borsa")
ASSI = (  # mezzo del corpo: osso di partenza, osso d'arrivo, pezzi che lo rivestono, distanza massima di uscita
    ("DEF-hips", "DEF-neck", BUSTO, 0.25),
    ("DEF-neck", "DEF-head", ("wren_testa", "wren_collo"), 0.15),
    ("DEF-thigh.L", "DEF-shin.L", ("w_braghe",), 0.1),
    ("DEF-thigh.R", "DEF-shin.R", ("w_braghe",), 0.1),
)
BASSO = ("forearm", "hand", "f_", "thumb", "palm")
ALTO = ("upper_arm", "elbow", "deltoid", "shoulder")


class Corpo:
    """Le maglie da misurare nella scena aperta, divise fra braccia e tronco secondo l'osso che pesa di piu'."""

    def __init__(self):
        nomi = {n for a in ASSI for n in a[2]} | set(BRACCIO)
        self.pezzi = {n: bpy.data.objects[n + LIVELLO] for n in nomi if n + LIVELLO in bpy.data.objects}
        self.ossa = next(o for o in bpy.data.objects if o.type == "ARMATURE").pose.bones
        self.facce, self.punti = {}, {"L": {}, "R": {}}
        for n, o in self.pezzi.items():
            gruppi = {g.index: g.name for g in o.vertex_groups}
            forte = [gruppi[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in o.data.vertices]
            braccio = [any(x in nome for x in BASSO + ALTO) for nome in forte]
            self.facce[n] = [tuple(p.vertices) for p in o.data.polygons if not any(braccio[v] for v in p.vertices)]
            if n in BRACCIO:
                for q in "LR":
                    giu = [i for i, x in enumerate(forte) if x.endswith("." + q) and any(y in x for y in BASSO)]
                    self.punti[q][n] = giu[::3]

    def peggiore(self, f):
        """Al fotogramma f, per lato: (quanto e' dentro, punto, direzione di uscita, pezzo, dove)."""
        bpy.context.scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        co = {}
        for n, o in self.pezzi.items():
            v = o.evaluated_get(dg).to_mesh().vertices
            x = np.empty(len(v) * 3)
            v.foreach_get("co", x)
            co[n] = x.reshape(-1, 3)
        alberi = {n: BVHTree.FromPolygons(co[n].tolist(), self.facce[n]) for n in self.facce if self.facce[n]}
        esito = {}
        for q in "LR":
            esito[q] = (0.0, None, None, "", "")
            for n, indici in self.punti[q].items():
                for i in indici:
                    p = Vector(co[n][i])
                    for da, a, vesti, massimo in ASSI:
                        base, asse = self.ossa[da].head, self.ossa[a].head - self.ossa[da].head
                        u = (p - base).dot(asse) / asse.length_squared
                        fuori = p - (base + u * asse)
                        if not 0 <= u <= (1.9 if da == "DEF-neck" else 1.0) or not 0.002 < fuori.length < 0.45:
                            continue
                        fuori.normalize()
                        for t in vesti:
                            h = alberi[t].ray_cast(p, fuori, massimo) if t in alberi else (None,)
                            if h[0] is not None and h[3] > esito[q][0]:
                                esito[q] = (h[3], p, fuori, n, t)
        return esito

    def spinte(self, n, ciclo, lascia=0.003):
        """Di quanto girare ogni braccio attorno alla spalla per uscire (vettore di rotazione per fotogramma)."""
        giri, peggio = {q: np.zeros((n, 3)) for q in "LR"}, 0.0
        for f in range(n):
            for q, (dentro, p, fuori, _, _) in self.peggiore(f).items():
                peggio = max(peggio, dentro)
                if dentro > lascia:
                    leva = p - self.ossa[f"DEF-upper_arm.{q}"].head
                    giri[q][f] = np.array(leva.cross(fuori)) / leva.length_squared * (dentro + 0.004)
        return {q: allarga(g, ciclo) for q, g in giri.items()}, peggio


def allarga(x, ciclo, largo=4, sigma=2.5):
    """Tiene la correzione anche nei fotogrammi vicini e la sfuma: il braccio si scosta in anticipo, senza scatti."""
    modo = "wrap" if ciclo else "edge"
    p = np.pad(x, ((largo, largo), (0, 0)), mode=modo)
    forza = np.linalg.norm(p, axis=1)
    y = np.array([p[k + np.argmax(forza[k:k + 2 * largo + 1])] for k in range(len(x))])
    r = 8
    w = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    p = np.pad(y, ((r, r), (0, 0)), mode=modo)
    return np.column_stack([np.convolve(p[:, i], w / w.sum(), "valid") for i in range(3)])


if __name__ == "__main__":
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
    passo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    corpo = Corpo()
    tutti = {f: corpo.peggiore(f) for f in range(0, bpy.context.scene.frame_end + 1, passo)}
    for q in "LR":
        dentro = {f: e[q] for f, e in tutti.items() if e[q][0] > 0.005}
        f = max(tutti, key=lambda x: tutti[x][q][0])
        e = tutti[f][q]
        print(f"{q}: {len(dentro)} fotogrammi su {len(tutti)} oltre 5 mm, peggio {1000 * e[0]:.0f} mm al {f} ({e[3]} in {e[4]})")
        print("   ", " ".join(f"{f}:{1000 * e[0]:.0f}" for f, e in dentro.items()))
