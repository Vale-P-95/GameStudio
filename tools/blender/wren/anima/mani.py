"""Mani a riposo mentre Wren si muove: dove guarda il palmo, quanto pende il polso, come si raccolgono le dita.

Vale per tutte le animazioni a mani vuote. Il palmo si da' nel mondo, non come giro sull'avambraccio: la rotazione
dell'avambraccio dipende dal piano del gomito, che nel passo cambia di decine di gradi e portava i palmi all'indietro.
"""

import json
import math

import numpy as np
from mathutils import Matrix, Quaternion, Vector

GIUNTE = "/tmp/wren-corpo/giunte_mani.json"
# piega di ogni falange in gradi, indice > mignolo: a riposo la mano si chiude a cascata
RIPOSO = {"f_index": (0, 19, 8), "f_middle": (9, 27, 13), "f_ring": (20, 33, 16), "f_pinky": (28, 36, 19)}
ACCOSTA = {"f_index": 0.40, "f_middle": 0.85, "f_ring": 0.75, "f_pinky": 0.45}  # 1 = dita unite
PIU_CHIUSA = {"L": 1.06, "R": 0.94}  # le due mani non sono mai uguali
PUGNO = {"f_index": (68, 88, 48), "f_middle": (72, 92, 52), "f_ring": (75, 92, 52), "f_pinky": (76, 88, 50)}
POLLICE = {"accosta": 17.0, "piega": (9.0, 15.0)}  # accostato di piu' la mano sembra una paletta


def verso(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def cornice(asse, piano):
    y = verso(asse)
    x = verso(np.asarray(piano, float) - np.dot(piano, y) * y)
    return np.column_stack([x, y, np.cross(x, y)])


class Mani:
    def __init__(self):
        with open(GIUNTE) as f:
            self.j = {q: {k: np.array(v, float) for k, v in d.items()} for q, d in json.load(f).items()}
        self.asse, self.palmo = {}, {}
        for q, d in self.j.items():
            polso = d["polso"]
            self.asse[q] = verso(d["f_middle"][0] - polso)
            n = verso(np.cross(d["f_index"][0] - polso, d["f_pinky"][0] - polso))
            self.palmo[q] = n if n[1] > 0 else -n  # a riposo il palmo guarda indietro

    def orienta(self, q, avambraccio, palmo, pende=0.2):
        """Rotazione della mano nel mondo. avambraccio = direzione dell'osso; pende = quanto cede al peso."""
        h = verso(verso(avambraccio) * (1 - pende) + np.array([0, 0, -1.0]) * pende)
        return cornice(h, palmo) @ cornice(self.asse[q], self.palmo[q]).T

    def dita(self, ob, ruota, q, chiude=0.0, ritardo=0.0, vivo=(0, 0, 0, 0, 0)):
        """chiude 0 = riposo, 1 = pugno; ritardo in gradi apre (negativo) o chiude le dita insieme.

        vivo: gradi in piu' per indice, medio, anulare, mignolo e pollice: ognuno si muove per conto suo.
        """
        d = self.j[q]
        s = 1 if q == "L" else -1
        medio = verso(d["f_middle"][3] - d["f_middle"][0])
        for j, nome in enumerate(RIPOSO):
            p = d[nome]
            w = verso(p[3] - p[0])
            asse = verso(np.cross(w, self.palmo[q]))
            accosta = Vector(w).rotation_difference(Vector(medio))
            for i in range(3):
                g = RIPOSO[nome][i] * PIU_CHIUSA[q] * (1 - chiude) + PUGNO[nome][i] * chiude + ritardo * (0.5, 0.35, 0.15)[i]
                g += vivo[j] * (0.45, 0.4, 0.15)[i]
                ruota(ob, f"DEF-{nome}.0{i + 1}.{q}", Vector(asse), g)
            ruota(ob, f"DEF-{nome}.01.{q}", accosta.axis, math.degrees(accosta.angle) * ACCOSTA[nome])
        # il pollice si accosta al fianco dell'indice, davanti al palmo
        p = d["thumb"]
        w = verso(p[3] - p[0])
        meta = verso(d["f_index"][1] + 0.35 * 0.02 * self.palmo[q] - p[0])
        a = Vector(w).rotation_difference(Vector(meta))
        ruota(ob, f"DEF-thumb.01.{q}", a.axis, min(math.degrees(a.angle), POLLICE["accosta"] * (1 + chiude) + 0.6 * vivo[4]))
        asse = verso(np.cross(w, self.asse[q] * 0.3 + self.palmo[q] * 0.6 + np.array([s, 0, 0]) * 0.7))
        for i, g in zip((2, 3), POLLICE["piega"]):
            ruota(ob, f"DEF-thumb.0{i}.{q}", Vector(asse), g * (1 + 1.6 * chiude) + 0.4 * vivo[4])


def giro_su_osso(padre, figlio, asse):
    """Quanti gradi il figlio ruota attorno all'osso del padre."""
    q = Matrix(padre.T @ figlio).to_quaternion()
    a = Vector(verso(asse))
    return math.degrees(2 * math.atan2(Vector((q.x, q.y, q.z)).dot(a), q.w))


def ruota_su(rot, asse_mondo, gradi):
    return np.array(Quaternion(Vector(verso(asse_mondo)), math.radians(gradi)).to_matrix()) @ rot
