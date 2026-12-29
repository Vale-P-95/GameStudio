"""Le scale alte: dalla testa della scala della porta alle case, alla veleria e alla locanda, con i muri e i terrapieni.

    python3 scale_alte.py USCITA.glb

A che cosa serve: e' la sola strada fra il porto e la locanda. I gradini sono quelli della scala della porta
(`scala_porta.py`), consumati al centro. Il muro accanto alla casa 3 sale oltre la gronda: chi scende non mette piede
sul tetto. Lungo la veleria la scala e' una trincea, e in cima ha il suo parapetto.
Le misure vengono da `pianta.py`: se la pianta cambia, si rilancia.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

QUI = Path(__file__).parent
sys.path[:0] = [str(QUI.parent), str(QUI.parent.parent / "narrows_porto_verde")]
import gru_ruota as gr  # noqa: E402
import pezzi_veri as pv  # noqa: E402
import pianta as P  # noqa: E402
import scala_porta as sp  # noqa: E402

X0, X1 = 27.0, 29.5
VALLE, MONTE = 26.6, 30.0  # le facce di fuori dei due muri
RAMPE = [P.SCALE[n] for n in ("Case, prima rampa", "Case, seconda rampa", "Alta, prima rampa", "Alta, seconda rampa")]
PIANI = [(30.16, 31.66, 13.7), (36.7, 42.0, P.VELERIA), (46.48, 47.98, 20.0)]  # (y0, y1, quota) dei pianerottoli
GRONDA = 27.8  # da qui il muro a valle sale oltre la gronda della casa 3
# muri a valle e a monte: (y0, y1, cima); a valle fra 33 e 36,7 e oltre 49 tengono la terra dei piani di sopra
A_VALLE = [(25.4, GRONDA, 14.7), (GRONDA, 30.16, 16.4), (30.16, 33.4, 18.0), (33.4, 36.7, 18.0), (42.0, 46.48, 21.0), (46.48, 49.4, 24.0), (49.4, 52.46, 23.0)]
A_MONTE = [(25.4, 30.16, 14.7), (30.16, 36.7, 18.0), (42.0, 46.48, 21.0), (46.48, 52.46, 24.0)]
RIEMPIE = [(18.0, 18.85, 8.88, 29.0), (18.85, 19.4, 8.88, 30.0), (19.4, 20.52, 9.57, 30.0), (20.52, 21.64, 10.26, 30.0), (21.64, 22.62, 10.5, 30.0)]
MURI = dict(pezzo=(0.36, 0.98), corso=(0.28, 0.46), passo=0.5)


def prepara():
    """La scala della porta lavora con le sue misure: qui prende quelle delle scale alte."""
    sp.CENTRO, sp.X0, sp.X1 = (X0 + X1) / 2, X0, X1
    sp.RAMPE = [(P.SCALE["Case, prima rampa"][0], 0.0, P.TERRAZZA, "y", 2.5, 1, 0.0, 0.01), *RAMPE]


def gradini(c):
    sporco = lambda x, y: 1 - 0.2 * np.exp(-min(abs(x - X0), abs(x - X1)) / 0.25)
    verde = lambda x, y: 0.04 + 0.7 * (1 - float(sp.passaggio(x))) ** 2
    pv.lastricato(c, X0, X1, 23.0, RAMPE[0][1] + 0.02, P.TERRAZZA + sp.SOPRA, riga=(0.5, 0.7), pezzo=(0.6, 1.15), sporco=sporco, muschio=verde)
    pv.lastricato(c, 24.0, X0, 23.42, 25.7, P.TERRAZZA + sp.SOPRA, riga=(0.5, 0.72), pezzo=(0.6, 1.2), muschio=lambda x, y: 0.05)
    for _, y, z, _, _, n, alto, pedata in RAMPE:
        giunte = []
        for i in range(n):
            giunte = sp.alzata(c, y + i * pedata, z + alto * i / n, z + alto * (i + 1) / n, 0.42 if i == n - 1 else pedata, X0, X1, giunte)
            sp.ciuffi(c, y + i * pedata, z + alto * i / n, 0.45, X0, X1)
    for y0, y1, z in PIANI:
        x1 = 30.6 if y1 - y0 > 3 else X1  # davanti alla veleria il piano e' largo quanto il parapetto
        pv.lastricato(c, X0, x1, y0 + 0.41, y1 + 0.02, z + sp.SOPRA, riga=(0.5, 0.66), pezzo=(0.6, 1.15), sporco=sporco if x1 == X1 else None,
                      muschio=verde if x1 == X1 else (lambda x, y: 0.06))


def gradoni(c, dentro, fuori, verso, pezzi, sotto_fuori):
    """Un muro lungo la scala: faccia verso i gradini, faccia di fuori da `sotto_fuori(y)` in su, testate e copertina."""
    a, b = min(dentro, fuori), max(dentro, fuori)
    for k, (y0, y1, cima) in enumerate(pezzi):
        prima = pezzi[k - 1] if k and abs(pezzi[k - 1][1] - y0) < 0.01 else None
        base = float(sp.piede(y0)) - 0.3
        sp.parete(c, dentro, verso, y0, y1, base, cima, scala=True, **MURI)
        z = sotto_fuori(y0)
        if z is not None and cima - z > 0.05:
            sp.parete(c, fuori, -verso, y0, y1, z, cima, sotto=None, pezzo=(0.45, 1.0), corso=(0.32, 0.48), passo=0.6)
        if prima is None or prima[2] < cima - 0.05:
            sp.cantonali(c, a, b, y0, -1, prima[2] if prima else base + 0.2, cima)
        dopo = pezzi[k + 1] if k + 1 < len(pezzi) and abs(pezzi[k + 1][0] - y1) < 0.01 else None
        if dopo is None or dopo[2] < cima - 0.05:
            sp.cantonali(c, a, b, y1, 1, dopo[2] if dopo else float(sp.piede(y1)) - 0.05, cima)
        if cima != 23.0:  # li' il muro finisce al piano della locanda
            sp.copertina(c, a - 0.05, b + 0.05, y0 - (0.05 if prima is None or prima[2] < cima else 0), y1 + (0.05 if dopo is None else 0), cima)
        else:
            sp.copertina(c, a, b + 0.03, y0, y1, cima - 0.12)


def muri(c):
    gradoni(c, X0, VALLE, 1, A_VALLE, lambda y: P.TERRAZZA if y < 26 else 14.4 if y < 30 else 14.6 if y < 33 else P.VELERIA - 0.05 if y < 48 else P.VELERIA if y < 49 else None)
    gradoni(c, X1 - 0.02, MONTE, -1, A_MONTE, lambda y: P.TERRAZZA if y < 26 else None if y < 40 else 18.8)


def terrapieno(c):
    """I gradoni di terra fra la scala della porta e la rimessa: muretti a secco che la tengono, un filo di lastre in cima."""
    for k, (y0, y1, cima, x1) in enumerate(RIEMPIE):
        giu = RIEMPIE[k - 1][2] if k else 6.6
        if cima - giu > 0.05:
            pv.muro(c, x1 - 27.5, cima - giu + 0.2, lambda p: np.stack([27.5 + p[:, 0], y0 - 0.03 + p[:, 1], giu - 0.2 + p[:, 2]], 1),
                    pezzo=(0.25, 0.6), corso=(0.16, 0.28), sporge=0.03, storto=0.03, muschio=lambda z: 0.35)
        pv.muro(c, y1 - y0, cima - 6.6, lambda p: np.stack([x1 + 0.03 - p[:, 1], y0 + p[:, 0], 6.6 + p[:, 2]], 1),
                pezzo=(0.25, 0.6), corso=(0.16, 0.28), sporge=0.03, storto=0.03, muschio=lambda z: 0.35)
        pv.lastricato(c, 27.5, x1, y0, y1, cima + 0.01, riga=(0.22, 0.42), pezzo=(0.25, 0.6), chiara=0.7, muschio=lambda x, y: 0.75)


def cassa_da_ritoccare(can, materiale, *resto, **come):
    """Il blocco semplice delle versioni lontane, segnato come quelli veri: `parete` tinge e tiene solo i blocchi segnati."""
    gr.cassa(can, materiale, *resto, **come)
    can.parti[materiale][-1] = (*can.parti[materiale][-1][:4], True)


def costruisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prepara()
    lavori = {"ScaleAlteGradini": gradini, "ScaleAlteMuri": muri, "ScaleAlteTerra": terrapieno}
    conti, far = {}, {}
    for prefisso in ("", "Lontano_"):
        if prefisso:
            gr.alla_buona()
            pv.blocco = sp.blocco = cassa_da_ritoccare
        for i, (nome, fai) in enumerate(lavori.items()):
            c = pv.Cantiere(700 + i)
            fai(c)
            if prefisso:  # le facce delle casse restano piane
                c.parti = {m: [(*q[:4], False) for q in v] for m, v in c.parti.items()}
            o = c.finisci(prefisso + nome)
            if not prefisso:
                far[nome] = float(math.ceil(16 + max(o.dimensions) / 2))
            conti[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
    gr.alla_buona(vero=True)
    print(conti)
    print("far_from", json.dumps(far))


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
