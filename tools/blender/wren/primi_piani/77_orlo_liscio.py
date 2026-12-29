"""Orlo del farsetto senza punte: python3 77_orlo_liscio.py wren_intero.glb uscita.glb
                                 python3 77_orlo_liscio.py mossa.blend uscita.blend

Con le cosce alte il giro interno dell'orlo spuntava a punte sul sedere. A riposo l'orlo era pulito: punti a pochi millimetri avevano pesi
diversi di un decimo, che a gamba piegata diventano quasi un centimetro. Qui i pesi dell'orlo si mediano su 3 cm di stoffa, uguali per i due strati
e per i LOD. Al centro le ossa erano cinque e Godot ne tiene quattro: li' il gluteo si divide fra bacino e coscia, sfumando, cosi' l'orlo non fa scalini.
Le braghe sotto l'orlo prendono gli stessi pesi: i due strati si muovono insieme e nessuno buca l'altro.
La cintura cucita sul farsetto segue solo il bacino: con un decimo di coscia, accovacciandosi scendeva e apriva una fessura nera sulla
schiena. Sotto la giacca la schiena del farsetto era quasi tutta del bacino e restava dritta: ora si curva con la spina, senno' buca il cuoio.
Dietro, il suo bordo tagliato a denti diventa una riga pulita e la cima delle braghe rientra, che spuntava sopra la cintura.
"""

import importlib
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PEZZI = [x + y for x in ("w_farsetto", "w_braghe", "w_farsetto_sotto", "w_pendente_1") for y in ("", "_l1", "_l2")]
LARGO = 0.03  # metri di stoffa su cui si media
QUOTE = (1.05, 1.08)  # sotto la prima l'orlo e' tutto mediato, sopra la seconda non cambia

CENTRO = 0.06  # metri dal mezzo in cui il gluteo torna un osso a se'
COPERTE = 1.10  # fin qui si leggono i pesi del farsetto per le braghe che copre
SOTTO = (0.93, 0.975)  # fra queste quote le braghe passano dai pesi loro a quelli dell'orlo
CINTURA = (1.010, 1.040)  # fra queste quote le cosce smettono di tirare la stoffa: sopra c'e' la cintura
DENTI = (1.040, 1.085, 1.066)  # il bordo dietro della cintura sta fra le prime due quote e va tutto alla terza
CIMA = (1.035, 1.050, 0.006)  # la cima delle braghe rientra di tanto
SPINA = {"DEF-hips": 1.033, "DEF-spine.001": 1.139, "DEF-spine.002": 1.2605, "DEF-spine.003": 1.4195}  # mezzo di ogni osso
SCHIENA = (1.08, 1.14, 1.28, 1.34)  # quote in cui il farsetto coperto comincia, e' tutto, e smette di seguire la spina


def liscia(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def quattro(n):
    """Quattro ossa al massimo, senza scalini: a tutte si toglie il peso della quinta."""
    n = np.maximum(n - np.sort(n, 1)[:, [-5]], 0)
    return n / n.sum(1, keepdims=True)


class Media:
    """Pesi medi dell'orlo, letti dal farsetto pieno, per angolo attorno alla vita e quota."""

    def __init__(self, pos, w, fino=QUOTE[1] + LARGO):
        qui = pos[:, 2] < fino
        self.centro = np.array([0.0, pos[qui, 1].mean()])
        self.q, self.w = self.piano(pos[qui]), w[qui]

    def piano(self, p):
        a = np.arctan2(*(p[:, :2] - self.centro).T)
        return np.column_stack([np.cos(a) * 0.16, np.sin(a) * 0.16, p[:, 2]])

    def vicini(self, pos, largo):
        k = np.exp(-0.5 * ((self.piano(pos)[:, None] - self.q[None]) ** 2).sum(2) / largo**2)
        return k @ self.w / k.sum(1, keepdims=True)

    def sotto(self, pos, w):
        """Le braghe coperte prendono i pesi che il farsetto ha gia' avuto in quel punto."""
        i = np.flatnonzero(pos[:, 2] > SOTTO[0])
        f = liscia((pos[i, 2] - SOTTO[0]) / (SOTTO[1] - SOTTO[0]))[:, None]
        esce = w.copy()
        esce[i] = quattro((1 - f) * w[i] + f * self.vicini(pos[i], LARGO / 2))
        return esce

    def __call__(self, pos, w, ossa):
        esce = w.copy()
        # la fibbia resta rigida
        fibbia = (np.abs(pos[:, 0]) < 0.05) & (pos[:, 1] < -0.1135) & (pos[:, 2] > 0.995)
        i = np.flatnonzero((pos[:, 2] < QUOTE[1]) & ~fibbia)
        f = 1 - liscia((pos[i, 2] - QUOTE[0]) / (QUOTE[1] - QUOTE[0]))[:, None]
        n = (1 - f) * w[i] + f * self.vicini(pos[i], LARGO)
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
        sale = liscia((pos[i, 2] - CINTURA[0]) / (CINTURA[1] - CINTURA[0])) * f[:, 0]
        for k, osso in enumerate(ossa):
            if osso.startswith(("DEF-glute", "DEF-thigh")):
                g = sale * n[:, k]
                n[:, k] -= g
                n[:, bacino] += g
        esce[i] = quattro(n)
        return esce


def schiena(pos, w, ossa):
    """Dietro e sui fianchi, il farsetto coperto si divide fra le ossa della spina secondo la quota."""
    a, b, c, d = SCHIENA
    f = liscia((pos[:, 2] - a) / (b - a)) * (1 - liscia((pos[:, 2] - c) / (d - c))) * liscia((pos[:, 1] + 0.03) / 0.06)
    x = np.interp(pos[:, 2], list(SPINA.values()), range(len(SPINA)))
    n = np.zeros_like(w)
    for i, o in enumerate(SPINA):
        n[:, ossa.index(o)] = np.maximum(0, 1 - np.abs(x - i))
    esce, qui = w.copy(), f > 0
    esce[qui] = quattro((1 - f[qui, None]) * w[qui] + f[qui, None] * n[qui])
    return esce


def pesi(nome, pos, w, ossa, media, nuovo):
    if "sotto" in nome:
        return schiena(pos, w, ossa)
    if "pendente" in nome:  # anche il passante va con la linguetta: quando la coscia la spinge in fuori non si strappa
        return np.eye(len(ossa))[np.full(len(w), ossa.index("DEF-pendente_1"))]
    return nuovo.sotto(pos, w) if "braghe" in nome else media(pos, w, ossa)


def ritocca(nome, pos, facce):
    """Posizioni nuove: riga pulita in cima alla cintura, braghe un poco piu' dentro."""
    esce = pos.copy()
    if "sotto" in nome or "pendente" in nome:
        return esce
    if "braghe" in nome:
        su = pos[:, 2] > CIMA[0]
        d = pos[su, :2] - [0.0, pos[su, 1].mean()]
        f = CIMA[2] * liscia((pos[su, 2] - CIMA[0]) / (CIMA[1] - CIMA[0]))
        esce[su, :2] -= d / np.linalg.norm(d, axis=1, keepdims=True) * f[:, None]
        return esce
    _, m = np.unique(np.round(pos, 5), axis=0, return_inverse=True)
    m, lati = m.ravel(), {}
    for x in facce:
        for a, b in zip(x, [*x[1:], x[0]], strict=True):
            lati[tuple(sorted((m[a], m[b])))] = lati.get(tuple(sorted((m[a], m[b]))), 0) + 1
    bordo = np.isin(m, [v for k, n in lati.items() if n == 1 for v in k])
    esce[bordo & (pos[:, 2] > DENTI[0]) & (pos[:, 2] < DENTI[1]) & (pos[:, 1] > -0.03), 2] = DENTI[2]
    return spiana(esce, m, np.array([(f[0], f[k], f[k + 1]) for f in facce for k in range(1, len(f) - 1)]))


def spiana(pos, m, tri):
    """Due pieghe dietro avevano una faccia rovesciata: a schiena curva si vedeva un puntino nero. I loro punti si mediano coi vicini."""
    esce = pos.copy()
    for _ in range(12):
        a, b, c = (esce[tri[:, k]] for k in range(3))
        n, centro = np.cross(b - a, c - a), (a + b + c) / 3
        qui = (centro[:, 1] > 0.05) & (centro[:, 2] > 0.99) & (centro[:, 2] < 1.06) & (np.abs(centro[:, 0]) < 0.12)
        storte = qui & ((n[:, :2] * centro[:, :2]).sum(1) < 0)
        if not storte.any():
            break
        for v in np.unique(m[tri[storte]]):
            vicini = np.unique(m[tri[(m[tri] == v).any(1)]])
            esce[m == v] = 0.4 * esce[m == v] + 0.6 * np.mean([esce[m == x][0] for x in vicini if x != v], 0)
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
    nuovo = Media(np.concatenate([x[3] for x in pieni]), np.concatenate([media(x[3], x[4], ossa) for x in pieni]), COPERTE)
    for nome, p, a, pos, w in pezzi:
        nuovi = pesi(nome, pos, w, ossa, media, nuovo)
        cambia = np.abs(nuovi - w).sum(1) > 1e-4
        q = ritocca(nome, pos, g.leggi(j, dati, p["indices"]).reshape(-1, 3).tolist())
        p["attributes"]["POSITION"] = g.aggiungi(j, dati, np.column_stack([q[:, 0], q[:, 2], -q[:, 1]]).astype(np.float32), "VEC3", 34962)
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
        if media is None:  # il farsetto pieno e' il primo dei pezzi
            media = Media(pos, w)
            nuovo = Media(pos, media(pos, w, ossa), COPERTE)
        nuovi = pesi(nome, pos, w, ossa, media, nuovo)
        inv = np.array(o.matrix_world.inverted())
        q = ritocca(nome, pos, [list(f.vertices) for f in o.data.polygons])
        for i in np.flatnonzero(np.abs(q - pos).max(1) > 1e-6):
            o.data.vertices[i].co = inv[:3, :3] @ q[i] + inv[:3, 3]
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
