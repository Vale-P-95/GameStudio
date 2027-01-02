"""Semina armeria, finocchio marino, felce e muschio nel porto a zone, secondo terreno, umidita', sole e vento di mare.

    godot --headless --path . res://tools/godot/harbour_plants.tscn -- CARTELLA/piante.json      (le piante di adesso)
    godot --headless --path . res://tools/godot/ground_faces.tscn -- CARTELLA                    (tutto cio' che si vede)
    python3 semina_scogliera.py CARTELLA [--prova]

A terra le piante nuove prendono il posto di festuca ed erica, non si aggiungono: dove la terra e' poca (orlo della rupe, attorno ai
sassi) e il mare si vede, l'armeria fa macchie rosa; piu' in basso, dove arriva lo spruzzo, sta il finocchio marino. Sulle cenge di
roccia nude nascono da sole. Nelle fughe di muri e pareti: armeria e finocchio al sole, felce e muschio all'ombra e all'umido.
Si lancia una volta sola su liste senza queste piante: per rifarla si riprendono da git le liste di prima.
"""
import collections
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

from semina_comune import *

caso = np.random.default_rng(20270102)
terra, fughe = Posa(), Posa()
# ------------------------------------------------------------------ nei prati: al posto di festuca ed erica
piante = json.loads((CARTELLA / "piante.json").read_text())
assert not any(p["kind"][:-1] in ("armeria_", "finocchio_") and p["kind"][-1] in "def" for p in piante), "queste piante ci sono gia': si riparte dalle liste di prima"
file, ciuffi, P, erica, t, n = leggi_ciuffi(piante)
cade = [attorno(P, r, 12) for r in (0.5, 1.2, 2.2)]
orlo = np.mean([(c > 1.0).mean(1) for c, _ in cade[1:]], axis=0)  # quanto vicino e' il vuoto
sasso = np.mean([(E_ROCCIA[QUALE[q]] & (q >= 0) & (c < 0.5)).mean(1) for c, q in cade], axis=0)
vento = aperto(P)
via = dal_percorso(P)
battuto = np.where(t >= 0, ROSSO[F[t]].mean(1), 0)
magra = np.clip(orlo * 1.6 + sasso * 2.2, 0, 1)
voto = magra * (0.35 + 0.65 * vento) + 0.16 * macchie(P, 7, 1) + 0.10 * vento + 0.45 * vicino(dal_percorso(P, -4, 8))
buono = (t >= 0) & PRATO[QUALE[t]] & (via > 0.25) & (battuto < 0.45) & (n[:, 1] > 0.75) & ((cade[0][0] > 0.45).mean(1) < 0.2)
voto = np.where(buono, voto, -9)
albero = cKDTree(P)
cespugli = np.array([p["at"] for p in piante if p["che"] == "ginestrone"], float)
lontano_dai_cespugli = cKDTree(cespugli).query(P)[0] > 0.8
preso, centri, quante = np.zeros(len(P), bool), [], collections.Counter()
for k in np.argsort(-voto):
    if voto[k] < 0.42 or len(centri) >= 120:
        break
    if preso[k] or sum(np.linalg.norm(P[k] - c) < 7 for c in centri) >= 4 or (centri and min(np.linalg.norm(P[k] - c) for c in centri) < 2.3):
        continue
    centri.append(P[k])
    basso = P[k, 1] < 15.5 and vento[k] > 0.4
    largo = caso.uniform(0.9, 1.7)
    vicini = [q for q in albero.query_ball_point(P[k], largo) if buono[q] and not preso[q] and lontano_dai_cespugli[q]]
    vicini.sort(key=lambda q: np.linalg.norm(P[q] - P[k]))
    messi = []
    for q in vicini:
        fuori = np.linalg.norm(P[q] - P[k]) / largo
        if erica[q] and caso.random() < 0.5:
            continue
        preso[q] = True
        if any(np.linalg.norm(P[q] - P[m]) < 0.30 for m in messi):
            continue  # due ciuffi attaccati: ne basta uno
        if len(messi) > 2 and caso.random() < 0.25 + 0.35 * fuori:
            preso[q] = False  # un po' d'erba resta fra i cuscini
            continue
        messi.append(q)
        che = "finocchio" if caso.random() < (0.45 if basso else 0.08) else "armeria"
        forma = "e" if fuori < 0.35 else ("d" if caso.random() < 0.6 else "f")
        scala = caso.uniform(0.8, 1.25) * (1.15 - 0.3 * fuori)
        terra.metti(f"{che}_{forma}", appoggia(n[q], 0.7) @ gira(caso.uniform(0, 6.283)) * scala, P[q] - SU * 0.015)
        quante[che, "prato"] += 1
for q in np.flatnonzero(preso):
    file[ciuffi[q]["file"]][3].add(ciuffi[q]["index"])
print("macchie", len(centri), "tolte", int((preso & ~erica).sum()), "festuche e", int((preso & erica).sum()), "eriche", flush=True)

# ------------------------------------------------------------------ sulle cenge di roccia nude
rupe = np.array(["rupe" in s["material"] and not any(c in n for c in CHIUSI + ("cantina",)) for s, n in zip(ELENCO, NOME)])
centro = V[F].mean(1)
ok = rupe[QUALE] & (np.abs(NORMALI[:, 1]) > 0.72) & (centro[:, 1] > 1.6)
scelti = caso.choice(np.flatnonzero(ok), 9000, p=AREE[ok] / AREE[ok].sum())
p = centro[scelti]
d, t2 = raggi(p + SU * 1.2, -SU, 1.25)
p, scelti = p[np.abs(d - 1.2) < 0.02], scelti[np.abs(d - 1.2) < 0.02]  # quel che si vede dall'alto
salto, sotto = attorno(p, 0.22, 8)
giro2, _ = attorno(p, 1.0, 12)
v2, luce = aperto(p), cielo(p + SU * 0.15)
ok = ((np.abs(salto) < 0.16).mean(1) > 0.85) & ((giro2 > 0.8).mean(1) > 0.15) & (v2 > 0.3) & (luce > 0.35) & (dal_percorso(p) > 0.4) & ~PRATO[QUALE[sotto]].any(1)
parete = (giro2 < -0.25).mean(1)  # contro il gradino di dietro si ferma la terra
voto2 = np.where(ok, 0.4 * parete + 0.25 * v2 + 0.22 * macchie(p, 5, 2) + 0.35 * vicino(dal_percorso(p, -8, 8)) + caso.normal(0, 0.05, len(p)), -9)
posti = []
gia = cKDTree(np.r_[np.array([q["at"] for q in piante]), np.array([x[1] for x in terra.dove])])
for k in np.argsort(-voto2):
    if voto2[k] < 0.12 or len(posti) >= 150:
        break
    vicini = [q for q in posti if np.linalg.norm(p[q] - p[k]) < 2.6]
    if sum(np.linalg.norm(p[q] - p[k]) < 9 for q in posti) >= 12:
        continue
    if any(np.linalg.norm(p[q] - p[k]) < 0.38 for q in vicini) or len(vicini) > 5 or gia.query(p[k])[0] < 0.35:
        continue
    posti.append(k)
    che = "finocchio" if caso.random() < np.clip(0.75 - p[k, 1] / 22, 0.12, 0.75) else "armeria"
    nn = NORMALI[scelti[k]] * np.sign(NORMALI[scelti[k], 1])
    terra.metti(f"{che}_{'dff'[int(caso.integers(3))]}", appoggia(nn, 0.6) @ gira(caso.uniform(0, 6.283)) * caso.uniform(0.8, 1.2), p[k] - SU * 0.02)
    quante[che, "cengia"] += 1

# ------------------------------------------------------------------ nelle fughe di muri e pareti
radice, m, lato, luce, al_sole, v3, a_terra, e_fuga, libera = cerca_fughe(caso)
p = radice
umido = np.clip(1 - luce * 1.5, 0, 1) * 0.6 + np.where(a_terra < 0.7, 0.35, 0) + np.where(al_sole, -0.35, 0.15)
quota = radice[:, 1]
voti = {
    "armeria": np.where(al_sole, 0.25 + 0.35 * v3 + 0.25 * macchie(radice, 6, 3), -9),
    "finocchio": np.where(al_sole & (quota < 17), 0.20 + 0.35 * v3 + 0.25 * np.clip(1 - quota / 14, 0, 1) + 0.25 * macchie(radice, 5, 4), -9),
    "felce": np.where(~al_sole & (luce < 0.6), 0.55 * umido + 0.25 * macchie(radice, 4, 5), -9),
    "muschio": np.where(~al_sole, 0.60 * umido + 0.20 * macchie(radice, 4, 6), -9),
}
QUANTE = {"felce": (80, 0.34, 4), "muschio": (150, 0.16, 7), "finocchio": (70, 0.45, 3), "armeria": (75, 0.42, 3)}
angolo = (radice[:, 0] > 11) & (radice[:, 0] < 25) & (radice[:, 2] > -1.5)  # l'angolo di marea ha gia' le sue
messe = []
for che, (tante, stacco, per_gruppo) in QUANTE.items():
    fatte = []
    for k in np.argsort(-np.where(e_fuga & libera & ~angolo, voti[che] + 0.3 * vicino(dal_percorso(radice, -3, 9)) + caso.normal(0, 0.04, len(p)), -9)):
        if len(fatte) >= tante:
            break
        if voti[che][k] < 0.10:
            continue
        if any(np.linalg.norm(radice[q] - radice[k]) < stacco for q in messe) or sum(np.linalg.norm(radice[q] - radice[k]) < 1.8 for q in fatte) >= per_gruppo:
            continue
        fatte.append(k); messe.append(k)
        base = np.stack([lato[k], SU, m[k]], 1)  # la parete sta dietro: z negativo del modello
        # Due forme, mai specchiate: ogni forma o specchiatura in piu' e' una chiamata di disegno in piu'.
        forma = "ac"[int(caso.choice(2, p=(0.4, 0.6)))]
        fughe.metti(f"{che}_{forma}", base * caso.uniform(0.8, 1.2), radice[k])
        quante[che, "fuga"] += 1
    print(che, "fughe buone", int((e_fuga & libera & ~angolo & (voti[che] > 0.15)).sum()), "messe", len(fatte), flush=True)
for chi, n_ in sorted(quante.items()):
    print(*chi, n_)
if "--prova" not in sys.argv:
    togli_ciuffi(file)
    terra.salva("scogliera_terra.tres")
    fughe.salva("scogliera_fughe.tres")
