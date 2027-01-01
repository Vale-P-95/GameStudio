"""Mano sinistra che tiene il fodero mentre Wren si muove basso: il fodero resta appeso com'e' nel gioco, la mano ci arriva.

Il fodero e' fermo rispetto al bacino, quindi lo e' anche la mano. Misure e presa sono quelle dell'estrazione (`estrae.py`).
"""

import json
import os

import numpy as np

import estrae as E
from mani import cornice, ruota_su, verso

QUI = os.path.dirname(os.path.abspath(__file__))
SCHEDA = os.path.join(QUI, "schede/spada_fodero.json")
MOSSE = os.path.join(QUI, "../../../../assets/art/3d/characters/wren/definitivo/wren_mosse.json")
GOMITO = (0.75, 0.62, -0.1)  # negli assi del petto: in fuori e indietro


class Fodero:
    def __init__(self, ob):
        with open(SCHEDA) as f:
            self.s = json.load(f)
        self.att = E.Attrezzi(ob, MOSSE, self.s)
        self.rot, self.bocca = self.att.fodero(0.0, self.s)
        self.giro = None

    def metti(self, P, posa, giro, mis):
        """Riscrive il braccio sinistro di una posa (rotazioni, posti, bacino) con la mano sul fodero."""
        P.d, P.p, P.scosta = dict(posa[0]), dict(posa[1]), posa[2]
        bacino, petto = P.d["DEF-hips"], P.d["DEF-spine.003"]
        fr, fp = bacino @ self.rot, P.posto("DEF-hips") + bacino @ (self.bocca - self.att.bacino)
        su = -fr[:, 2]
        mano = cornice(su, ruota_su(np.eye(3), su, giro) @ fr[:, 0]) @ self.att.sin.T
        polso = fp + fr @ np.array([0, 0, E.PRESA_FODERO]) * self.att.k - mano @ self.att.sin_centro
        E.braccio(P, "L", petto, polso, mano, petto @ verso(np.array(GOMITO)), mis)
        return dict(P.d), dict(P.p), P.scosta

    def tieni(self, P, pose):
        """Tutte le pose; il giro della mano attorno al fodero si sceglie una volta, dove il polso piega meno."""
        if self.giro is None:
            def costo(giro):
                peggio = 0.0
                for posa in pose[:: max(1, len(pose) // 12)]:
                    m = {}
                    self.metti(P, posa, giro, m)
                    peggio = max(peggio, m["polso L"][0] + 5 * m["manca mm L"][0] + 0.3 * max(0, abs(m["giro L"][0]) - 60))
                return peggio

            self.giro = min(np.arange(-180, 180, 10.0), key=costo)
        mis = {}
        fuori = [self.metti(P, x, self.giro, mis) for x in pose]
        print("mano sul fodero, giro", self.giro, {k: [round(min(v)), round(max(v))] for k, v in mis.items()})
        return fuori


def dita(ob, quanto):
    """Dita della sinistra dalla mano a riposo (0) alla presa (1), un valore per fotogramma."""
    E.stringi(ob, len(quanto), {"L": quanto, "R": np.zeros(len(quanto))})


def distanza(ob, fodero):
    """Millimetri fra il palmo e l'asse del fodero nel fotogramma mostrato: prova che la mano ci sta davvero."""
    h = ob.pose.bones["DEF-hips"]
    m = np.array(h.matrix.to_3x3() @ h.bone.matrix_local.to_3x3().inverted())
    fp = np.array(h.head) + m @ (fodero.bocca - fodero.att.bacino)
    asse = m @ fodero.rot[:, 2]
    b = ob.pose.bones["DEF-hand.L"]
    r = np.array((b.matrix.to_3x3() @ b.bone.matrix_local.to_3x3().inverted()).normalized())
    centro = np.array(b.head) + r @ fodero.att.sin_centro
    v = centro - fp
    return 1000 * float(np.linalg.norm(v - np.dot(v, asse) * asse))
