"""Semina silene marina, vulneraria, camomilla di mare, jasione e ombelico di Venere nel porto a zone, ognuna dove crescerebbe davvero.

    godot --headless --path . res://tools/godot/harbour_plants.tscn -- CARTELLA/piante.json      (le piante di adesso)
    godot --headless --path . res://tools/godot/ground_faces.tscn -- CARTELLA                    (tutto cio' che si vede)
    python3 semina_fiori.py CARTELLA [--prova]

A terra prendono il posto di festuca ed erica, non si aggiungono. Silene: poca terra, sull'orlo della rupe e attorno ai sassi, col
vento di mare. Vulneraria: erba bassa al sole, ai bordi dei sentieri. Camomilla: terra smossa, cioe' cava, orti e margini calpestati.
Jasione: erba rada e asciutta in cima alla cava, e la cima dei muretti. Ombelico: fughe in ombra e umide, con felce e muschio.
Si lancia una volta sola, dopo semina_scogliera.py: per rifarla si riprendono da git le liste di prima.
"""
import collections
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

from semina_comune import *

caso = np.random.default_rng(20270103)
# Le lanterne del porto (x, y, z, portata): una pianta mossa dal vento nel cubo attorno fa ridisegnare la loro ombra a ogni fotogramma
# (PR 1095). Da `FinishedCorner.lanterns()`; la fiamma in cima alla torre non fa ombra.
LANTERNE = np.array([(14.0, 4.1, -11.6, 8), (19.4, 4.1, -11.6, 8), (34.0, 4.1, -12.0, 8), (13.2, 5.8, -12.6, 7.5), (19.8, 5.8, -12.6, 7.5), (34.0, 6.2, -14.0, 7.5),
                     (23.1, 6.0, -9.6, 7.5), (28.1, 6.0, -9.5, 7.5), (19.9, 11.2, -32.9, 7), (30.1, 3.8, -17.3, 7), (20.3, 5.8, -13.0, 7), (24.0, 23.7, -59.5, 10),
                     (6.0, 3.4, -51.3, 11), (13.2, 3.6, -57.8, 11), (8.9, 3.4, -64.6, 11), (18.9, 3.4, -63.5, 11), (5.2, 10.9, -64.2, 11), (7.7, 18.2, -64.2, 11)])
CAVA = np.array([50, -56, 92, -20])  # x, z, x, z: lo scavo con il suo orlo
LARGA = 0.35  # la pianta piu' larga, dal gambo


def al_buio(p):
    """Vero per i punti fuori dal cubo di ogni lanterna."""
    return (np.abs(p[:, None] - LANTERNE[None, :, :3]).max(2) > LANTERNE[:, 3] + LARGA).all(1)


# Una sola forma per specie in ogni parte del porto (ponente, centro, levante): le due forme insieme nella stessa vista raddoppiavano le
# chiamate di disegno in piu'. La varieta' viene da giro, misura e pendenza.
FORME = {"silene": "aba", "vulneraria": "aba", "camomilla": "baa", "jasione": "aba", "ombelico": "aaa"}


def forma(che, p):
    return FORME[che][int(p[0] > 2) + int(p[0] > 50)]


terra, fughe = Posa(), Posa()
quante = collections.Counter()
piante = json.loads((CARTELLA / "piante.json").read_text())
NUOVE = {"silene", "vulneraria", "camomilla", "jasione", "ombelico"}
assert not any(p["kind"].split("_")[0] in NUOVE for p in piante), "queste piante ci sono gia': si riparte dalle liste di prima"
file, ciuffi, P, erica, t, n = leggi_ciuffi(piante)

# ------------------------------------------------------------------ com'e' il posto di ogni ciuffo
cade = [attorno(P, r, 12) for r in (0.5, 1.2, 2.2)]
orlo = np.mean([(c > 1.0).mean(1) for c, _ in cade[1:]], axis=0)
sasso = np.mean([(E_ROCCIA[QUALE[q]] & (q >= 0) & (c < 0.5)).mean(1) for c, q in cade], axis=0)
vento = aperto(P)
via = dal_percorso(P)
battuto = np.where(t >= 0, ROSSO[F[t]].mean(1), 0)
giri = [np.array([SOLE[0] * np.cos(a) - SOLE[2] * np.sin(a), y, SOLE[0] * np.sin(a) + SOLE[2] * np.cos(a)]) for a, y in ((-0.9, 0.45), (0, SOLE[1]), (0.9, 0.45))]
sole = np.mean([np.isinf(raggi(P + SU * 0.3, v / np.linalg.norm(v), 60)[0]) for v in giri], axis=0)
magra = np.clip(orlo * 1.6 + sasso * 2.2, 0, 1)
buono = (t >= 0) & PRATO[QUALE[t]] & (via > 0.2) & (battuto < 0.55) & (n[:, 1] > 0.75) & ((cade[0][0] > 0.45).mean(1) < 0.2) & al_buio(P)
fiori = cKDTree(np.array([p["at"] for p in piante if p["che"] in ("armeria", "finocchio")], float))
cespugli = cKDTree(np.array([p["at"] for p in piante if p["che"] == "ginestrone"], float))
buono &= (fiori.query(P)[0] > 0.35) & (cespugli.query(P)[0] > 0.75)
in_cava = (P[:, 0] > CAVA[0]) & (P[:, 2] > CAVA[1]) & (P[:, 0] < CAVA[2]) & (P[:, 2] < CAVA[3])
dall_orto = np.min([np.linalg.norm(P - q, axis=1) for q in orto], axis=0)
smossa = np.clip(1 - dall_orto / 5, 0, 1) + 0.7 * (in_cava & (P[:, 1] < 20)) + 0.8 * np.clip(battuto / 0.3, 0, 1) + 0.35 * np.clip(1 - via / 1.2, 0, 1)
visto = vicino(dal_percorso(P, -4, 8))
voti = {
    "silene": np.where(magra > 0.22, 0.75 * magra * (0.35 + 0.65 * vento) + 0.15 * (sasso > 0.1) + 0.18 * macchie(P, 6, 11) + 0.40 * visto, -9),
    "camomilla": np.where(smossa > 0.35, 0.45 * np.clip(smossa, 0, 1.3) + 0.16 * macchie(P, 7, 12) + 0.35 * visto, -9),
    "jasione": np.where((sole > 0.6) & (magra > 0.05) & (magra < 0.75), 0.30 * sole + 0.45 * (in_cava & (P[:, 1] > 20)) + 0.20 * macchie(P, 8, 13) + 0.35 * visto, -9),
    "vulneraria": np.where((sole > 0.6) & (magra < 0.45) & (smossa < 0.8), 0.35 * sole + 0.22 * macchie(P, 9, 14) + 0.50 * np.exp(-np.clip(via, 0, 99) / 3), -9),
}
#           macchie, larghe da, a, quanta erba resta, distanza minima fra due, passo fra i centri
MODI = {"silene": (34, 0.7, 1.3, 0.25, 0.42, 3.0), "camomilla": (26, 0.8, 1.6, 0.35, 0.34, 3.5), "jasione": (26, 1.0, 1.9, 0.50, 0.24, 3.0),
        "vulneraria": (30, 1.0, 1.9, 0.45, 0.32, 3.5)}
FIGLIE = {"silene": (0, 2), "camomilla": (1, 3), "jasione": (1, 4), "vulneraria": (1, 3)}  # quante altre piante accanto: da, a (esclusa)
albero, preso, centri = cKDTree(P), np.zeros(len(P), bool), []
ordini = {che: iter(np.argsort(-np.where(buono, v, -9))) for che, v in voti.items()}
fatte = collections.Counter()
for giro_ in range(40):  # una macchia per specie a turno: nessuna si prende tutti i posti migliori
    for che, (tante, da, a, resta, stacco, passo) in MODI.items():
        if fatte[che] >= tante:
            continue
        for k in ordini[che]:
            if not buono[k] or voti[che][k] < 0.35:
                break
            if preso[k] or any(np.linalg.norm(P[k] - c) < (passo if chi == che else 1.5) for chi, c in centri) or sum(np.linalg.norm(P[k] - c) < 9 for chi, c in centri if chi == che) >= 3:
                continue
            largo = caso.uniform(da, a)
            vicini = [q for q in albero.query_ball_point(P[k], largo) if buono[q] and not preso[q] and voti[che][q] > 0.1]
            if len(vicini) < 3:
                continue
            vicini.sort(key=lambda q: np.linalg.norm(P[q] - P[k]))
            centri.append((che, P[k]))
            fatte[che] += 1
            messi = []
            for q in vicini:
                fuori = np.linalg.norm(P[q] - P[k]) / largo
                if len(messi) > 2 and caso.random() < resta * (0.6 + 0.8 * fuori) or erica[q] and caso.random() < 0.6:
                    continue
                preso[q] = True
                if any(np.linalg.norm(P[q] - P[m]) < stacco for m in messi):
                    continue
                messi.append(q)
                # un ciuffo d'erba e' largo quanto due o tre di queste piante: accanto alla prima ne nascono altre piu' piccole
                posti = [P[q]]
                for _ in range(int(caso.integers(*FIGLIE[che]))):
                    a = caso.uniform(0, 6.283)
                    posti.append(P[q] + np.array([np.cos(a), 0, np.sin(a)]) * caso.uniform(0.26, 0.48))
                for j, s in enumerate(posti):
                    d, tt = raggi(s + SU * 0.5, -SU, 1)
                    if j and (tt[0] < 0 or not PRATO[QUALE[tt[0]]] or abs(d[0] - 0.5) > 0.25 or dal_percorso(s[None])[0] < 0.15 or not al_buio(s[None])[0]
                              or min(np.linalg.norm(s - x[1]) for x in terra.dove) < stacco * 0.7 or albero.query(s)[0] < 0.12 or fiori.query(s)[0] < 0.3):
                        continue
                    s = s + SU * (0.5 - d[0]) if tt[0] >= 0 else s
                    f = forma(che, s)
                    largo_ = (0.72 if j else 1.0) if f == "a" else (1.0 if j else 1.25)
                    terra.metti(f"{che}_{f}", appoggia(n[q], 0.6) @ gira(caso.uniform(0, 6.283)) * caso.uniform(0.85, 1.2) * (1.1 - 0.15 * fuori) * largo_, s - SU * 0.01)
                    quante[che, "prato"] += 1
            break
for q in np.flatnonzero(preso):
    file[ciuffi[q]["file"]][3].add(ciuffi[q]["index"])
print("macchie", dict(fatte), "tolte", int((preso & ~erica).sum()), "festuche e", int((preso & erica).sum()), "eriche", flush=True)

# ------------------------------------------------------------------ jasione in cima ai muretti
centro = V[F].mean(1)
muretto = np.array([any(c in x for c in ("Muretto", "MuroStrada", "ParapettoCava", "ParapettoZona")) and "Lontano" not in x and s["material"].startswith(("pietra", "scisto", "granito", "arenaria"))
                    for x, s in zip(NOME, ELENCO)])
ok = muretto[QUALE] & (np.abs(NORMALI[:, 1]) > 0.8) & (centro[:, 1] > 12)
if ok.any():
    scelti = caso.choice(np.flatnonzero(ok), 6000, p=AREE[ok] / AREE[ok].sum())
    p = centro[scelti]
    d, _ = raggi(p + SU * 1.2, -SU, 1.25)
    p, scelti = p[np.abs(d - 1.2) < 0.02], scelti[np.abs(d - 1.2) < 0.02]
    giu, _ = attorno(p, 0.55, 12)
    piano, _ = attorno(p, 0.07, 8)
    alto = np.where(giu > 0.25, giu, np.inf).min(1)  # dalla terra del lato piu' alto
    luce = np.isinf(raggi(p + SU * 0.2, SOLE, 60)[0])
    buoni = ((giu > 0.25).mean(1) > 0.35) & (alto < 1.5) & (np.abs(piano) < 0.05).all(1) & luce & al_buio(p)
    for a in zona["pareti"]:
        s = np.array(a["scatola"])
        buoni &= ~((p > s[:3] - 0.6) & (p < s[3:] + 0.6)).all(1)
    v = np.where(buoni, 0.5 * macchie(p, 4, 15) + 0.6 * vicino(dal_percorso(p, -3, 3)), -9)
    # solo nel giunto fra due lastre di copertina, dove si ferma la terra: mai in mezzo a una pietra liscia
    p, v = p[buoni], v[buoni]
    versi = [np.array([np.cos(a), 0, np.sin(a)]) for a in np.arange(12) * np.pi / 12]
    scarto = np.stack([np.abs(raggi(np.r_[p + w * 0.5, p - w * 0.5] + SU * 0.6, -SU, 20)[0].reshape(2, -1) - 0.6).max(0) for w in versi], 1)
    lungo = np.array(versi)[scarto.argmin(1)]  # il verso in cui il muretto continua
    passi = np.linspace(-0.45, 0.45, 61)
    quota = np.stack([0.6 - raggi(p + lungo * s + SU * 0.6, -SU, 20)[0] for s in passi], 1)
    buca = np.median(quota, 1)[:, None] - quota
    j = buca.argmax(1)
    fonda = buca[np.arange(len(p)), j]
    giunto = (scarto.min(1) < 0.06) & (fonda > 0.008) & (fonda < 0.09) & (j > 5) & (j < 55)
    p = p + lungo * passi[j][:, None] + SU * (np.median(quota, 1) - np.minimum(fonda, 0.02))[:, None]
    v = np.where(giunto, v, -9)
    posti = []
    for k in np.argsort(-v):
        if v[k] < 0.0 or len(posti) >= 60:
            break
        if any(np.linalg.norm(p[q] - p[k]) < 0.14 for q in posti) or sum(np.linalg.norm(p[q] - p[k]) < 1.5 for q in posti) >= 5:
            continue
        posti.append(k)
        f = forma("jasione", p[k])
        terra.metti(f"jasione_{f}", gira(caso.uniform(0, 6.283)) * caso.uniform(0.7, 1.0) * (0.7 if f == "a" else 1.0), p[k])
        quante["jasione", "muretto"] += 1
    print("giunti buoni in cima ai muretti", int(giunto.sum()), "su", len(p))

# ------------------------------------------------------------------ ombelico nelle fughe in ombra
radice, m, lato, luce, al_sole, v3, a_terra, e_fuga, libera = cerca_fughe(caso)
radice = np.nan_to_num(radice, nan=1e6, posinf=1e6, neginf=-1e6)  # dove il muro finisce non c'e' fuga
umido = np.clip(1 - luce * 1.5, 0, 1) * 0.6 + np.where(a_terra < 0.7, 0.35, 0) + 0.15
compagne = cKDTree(np.array([p["at"] for p in piante if p["che"] in ("felce", "muschio")], float)).query(radice)[0]
ogni = cKDTree(np.array([p["at"] for p in piante], float)).query(radice)[0]
_, davanti = raggi(radice + m * 0.3, -m, 0.8)
murato = (davanti >= 0) & ~np.array(["rupe" in s["material"] for s in ELENCO])[QUALE[davanti]]  # fra pietre squadrate: sulla rupe curva la roccia lo inghiotte
ok = e_fuga & libera & ~al_sole & (luce < 0.65) & (ogni > 0.16) & murato & al_buio(radice)
v = np.where(ok, 0.45 * umido + 0.45 * np.exp(-compagne / 0.8) + 0.22 * macchie(radice, 4, 16) + 0.45 * vicino(dal_percorso(radice, -3, 5)) + caso.normal(0, 0.04, len(radice)), -9)
posti = []
for k in np.argsort(-v):
    if v[k] < 0.25 or len(posti) >= 90:
        break
    if any(np.linalg.norm(radice[q] - radice[k]) < 0.22 for q in posti) or sum(np.linalg.norm(radice[q] - radice[k]) < 1.6 for q in posti) >= 5:
        continue
    posti.append(k)
    f = forma("ombelico", radice[k])
    # girata e inclinata quel tanto che basta: due vicine con la stessa posa sembrano adesivi sulla pietra
    gr, pe = np.radians(caso.uniform(-14, 14)), np.radians(caso.uniform(-14, 14))
    piega = np.array([[np.cos(pe), -np.sin(pe), 0], [np.sin(pe), np.cos(pe), 0], [0, 0, 1]])
    fughe.metti(f"ombelico_{f}", np.stack([lato[k], SU, m[k]], 1) @ piega @ gira(gr) * caso.uniform(0.55, 1.05), radice[k] + m[k] * 0.012)
    quante["ombelico", "fuga"] += 1
print("fughe in ombra buone", int(ok.sum()))

for chi, n_ in sorted(quante.items()):
    print(*chi, n_)
if "--prova" in sys.argv:
    POSE_PROVA = CARTELLA / "prova"
    POSE_PROVA.mkdir(exist_ok=True)
    np.savez(POSE_PROVA / "fiori.npz", che=np.array(terra.che + fughe.che), dove=np.array([x[1] for x in terra.dove + fughe.dove]))
else:
    togli_ciuffi(file)
    terra.salva("fiori_terra.tres")
    fughe.salva("fiori_fughe.tres")
