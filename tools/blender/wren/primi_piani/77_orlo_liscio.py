"""Orlo del farsetto senza punte: python3 77_orlo_liscio.py wren_intero.glb uscita.glb
                                 python3 77_orlo_liscio.py mossa.blend uscita.blend

Con le cosce alte il giro interno dell'orlo spuntava a punte sul sedere. A riposo l'orlo era pulito: punti a pochi millimetri avevano pesi
diversi di un decimo, che a gamba piegata diventano quasi un centimetro. Qui i pesi dell'orlo si mediano su 3 cm di stoffa, uguali per i due strati
e per i LOD. Al centro le ossa erano cinque e Godot ne tiene quattro: li' il gluteo si divide fra bacino e coscia, sfumando, cosi' l'orlo non fa scalini.
Le braghe sotto l'orlo prendono gli stessi pesi: i due strati si muovono insieme e nessuno buca l'altro.
"""

import importlib
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PEZZI = [x + y for x in ("w_farsetto", "w_braghe") for y in ("", "_l1", "_l2")]
LARGO = 0.03  # metri di stoffa su cui si media
QUOTE = (1.00, 1.045)  # sotto la prima l'orlo e' tutto mediato, sopra la seconda non cambia

CENTRO = 0.06  # metri dal mezzo in cui il gluteo torna un osso a se'
SOTTO = (0.93, 0.975)  # fra queste quote le braghe passano dai pesi loro a quelli dell'orlo


def liscia(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


class Media:
    """Pesi medi dell'orlo, letti dal farsetto pieno, per angolo attorno alla vita e quota."""

    def __init__(self, pos, w):
        qui = pos[:, 2] < QUOTE[1] + LARGO
        self.centro = np.array([0.0, pos[qui, 1].mean()])
        self.q, self.w = self.piano(pos[qui]), w[qui]

    def piano(self, p):
        a = np.arctan2(*(p[:, :2] - self.centro).T)
        return np.column_stack([np.cos(a) * 0.16, np.sin(a) * 0.16, p[:, 2]])

    def __call__(self, pos, w, ossa, braghe=False):
        esce = w.copy()
        # la fibbia resta rigida
        fibbia = (np.abs(pos[:, 0]) < 0.05) & (pos[:, 1] < -0.1135) & (pos[:, 2] > 0.995)
        i = np.flatnonzero((pos[:, 2] < QUOTE[1]) & ((pos[:, 2] > SOTTO[0]) if braghe else ~fibbia))
        k = np.exp(-0.5 * ((self.piano(pos[i])[:, None] - self.q[None]) ** 2).sum(2) / LARGO**2)
        f = 1 - liscia((pos[i, 2] - QUOTE[0]) / (QUOTE[1] - QUOTE[0]))[:, None]
        if braghe:
            f *= liscia((pos[i, 2] - SOTTO[0]) / (SOTTO[1] - SOTTO[0]))[:, None]
        n = (1 - f) * w[i] + f * (k @ self.w / k.sum(1, keepdims=True))
        bacino, spina = ossa.index("DEF-hips"), ossa.index("DEF-spine.001")
        g = f[:, 0] * n[:, spina]
        n[:, spina] -= g
        n[:, bacino] += g
        for lato, verso in (("L", 1), ("R", -1)):
            gluteo, coscia = ossa.index(f"DEF-glute.{lato}"), ossa.index(f"DEF-thigh.tw1.{lato}")
            g = f[:, 0] * n[:, gluteo] * (1 - liscia(verso * pos[i, 0] / CENTRO))
            n[:, gluteo] -= g
            n[:, bacino] += g / 2
            n[:, coscia] += g / 2
        n = np.maximum(n - np.sort(n, 1)[:, [-5]], 0)
        esce[i] = n / n.sum(1, keepdims=True)
        return esce


def su_glb(entra, esce):
    g, vita = importlib.import_module("72_collo"), importlib.import_module("73_vita_braghe")
    j, dati = g.apri(entra)
    ossa = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]
    pezzi = []
    for m in j["meshes"]:
        nome = m["name"].removesuffix(".001")
        if nome not in PEZZI:
            continue
        for p in m["primitives"]:
            a = {k: g.leggi(j, dati, p["attributes"][k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")}
            w = np.zeros((len(a["JOINTS_0"]), len(ossa)))
            for k in range(4):
                w[np.arange(len(w)), a["JOINTS_0"][:, k]] += a["WEIGHTS_0"][:, k]
            x, y, z = a["POSITION"].T
            pezzi.append((nome, p, a, np.column_stack([x, -z, y]), w / w.sum(1, keepdims=True)))
    pieni = [x for x in pezzi if x[0] == "w_farsetto"]
    media = Media(np.concatenate([x[3] for x in pieni]), np.concatenate([x[4] for x in pieni]))
    for nome, p, a, pos, w in pezzi:
        nuovi = media(pos, w, ossa, "braghe" in nome)
        cambia = np.abs(nuovi - w).sum(1) > 1e-4
        i4, w4 = vita.quattro(nuovi)
        for k, v in (("JOINTS_0", i4), ("WEIGHTS_0", w4)):
            x = a[k].copy()
            x[cambia] = v[cambia]
            p["attributes"][k] = g.aggiungi(j, dati, x, "VEC4", 34962)
        print(f"{nome}: pesi nuovi su {cambia.sum()} punti di {len(w)}")
    g.salva(j, dati, esce)


def su_blend(entra, esce):
    bpy.ops.wm.open_mainfile(filepath=entra)
    ossa = [b.name for b in next(o for o in bpy.data.objects if o.type == "ARMATURE").data.bones]
    media = None
    for nome in PEZZI:
        o = bpy.data.objects.get(nome)
        if o is None:
            continue
        pos, w = np.array([o.matrix_world @ v.co for v in o.data.vertices]), np.zeros((len(o.data.vertices), len(ossa)))
        nomi = {x.index: ossa.index(x.name) for x in o.vertex_groups if x.name in ossa}
        for v in o.data.vertices:
            for x in v.groups:
                if x.group in nomi:
                    w[v.index, nomi[x.group]] = x.weight
        w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
        media = media or Media(pos, w)
        nuovi = media(pos, w, ossa, "braghe" in nome)
        cambia = np.flatnonzero(np.abs(nuovi - w).sum(1) > 1e-4)
        for i in cambia:
            for x in list(o.data.vertices[i].groups):
                o.vertex_groups[x.group].remove([int(i)])
            for k in np.flatnonzero(nuovi[i] > 0):
                (o.vertex_groups.get(ossa[k]) or o.vertex_groups.new(name=ossa[k])).add([int(i)], float(nuovi[i, k]), "REPLACE")
        print(f"{nome}: pesi nuovi su {len(cambia)} punti di {len(w)}")
    bpy.ops.wm.save_as_mainfile(filepath=esce, compress=True)


if __name__ == "__main__":
    (su_glb if sys.argv[1].endswith(".glb") else su_blend)(sys.argv[1], sys.argv[2])
