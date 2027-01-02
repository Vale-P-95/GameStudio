"""Distribuisce i fiori del porto secondo il disegno visto dall'alto di composizione_fiori.json: una dominante per zona, masse grandi con i bordi sfumati, vuoti voluti.

    python3 semina_composta.py CARTELLA USCITA      (CARTELLA con suolo.json, suolo.bin e piante.json)

Si parte dalle liste di prima dei cinque fiori: git checkout 47e99ac3 -- src/levels/narrows_porto/{riva,zone}, poi harbour_plants.tscn e
ground_faces.tscn.

Sostituisce ciuffi di festuca ed erica, non aggiunge. Vale anche per l'armeria dei prati: quella fuori dalle masse torna festuca; restano
dove sono armeria e finocchio sulla roccia nuda e nelle fughe. Scrive in USCITA tutte le liste cambiate.
"""
import collections
import json
import re
import sys

import numpy as np
from scipy.spatial import cKDTree

from semina_comune import *

USCITA = Path(sys.argv[2])
USCITA.mkdir(parents=True, exist_ok=True)
DISEGNO = json.loads((Path(__file__).parent / "composizione_fiori.json").read_text())
caso = np.random.default_rng(20270102)
# Le lanterne (x, y, z, portata), da FinishedCorner.lanterns(): una pianta mossa dal vento nel cubo attorno fa ridisegnare la loro ombra a
# ogni fotogramma (PR 1095). La fiamma in cima alla torre non fa ombra.
LANTERNE = np.array([(14.0, 4.1, -11.6, 8), (19.4, 4.1, -11.6, 8), (34.0, 4.1, -12.0, 8), (13.2, 5.8, -12.6, 7.5), (19.8, 5.8, -12.6, 7.5), (34.0, 6.2, -14.0, 7.5),
                     (23.1, 6.0, -9.6, 7.5), (28.1, 6.0, -9.5, 7.5), (19.9, 11.2, -32.9, 7), (30.1, 3.8, -17.3, 7), (20.3, 5.8, -13.0, 7), (24.0, 23.7, -59.5, 10),
                     (6.0, 3.4, -51.3, 11), (13.2, 3.6, -57.8, 11), (8.9, 3.4, -64.6, 11), (18.9, 3.4, -63.5, 11), (5.2, 10.9, -64.2, 11), (7.7, 18.2, -64.2, 11)])
FORME = {"silene": "aba", "vulneraria": "aba", "camomilla": "baa", "jasione": "aba", "ombelico": "aaa"}
STACCO = {"silene": 0.43, "camomilla": 0.36, "jasione": 0.24, "vulneraria": 0.27, "armeria": 0.34}  # nel cuore; verso il bordo si allarga
NUOVE = set(FORME)


MISURA = {"vulneraria": 1.28, "jasione": 1.15}  # fra le piante vere piu' alte: a dieci metri la misura media spariva nell'erba


def al_buio(p):
    return (np.abs(p[:, None] - LANTERNE[None, :, :3]).max(2) > LANTERNE[:, 3] + 0.35).all(1)


def forma(che, p):
    return FORME[che][int(p[0] > 2) + int(p[0] > 50)]


def dentro(p, linea):
    """Distanza dalla linea divisa per la mezza larghezza in quel punto: 0 nel cuore, 1 sul bordo."""
    m, L = np.full(len(p), 99.0), np.array(linea, float)
    for a, b in zip(L[:-1], L[1:]):
        d = (b - a)[:2]
        s = np.clip(((p[:, [0, 2]] - a[:2]) @ d) / (d @ d), 0, 1)
        m = np.minimum(m, np.linalg.norm(p[:, [0, 2]] - a[:2] - s[:, None] * d, axis=1) / (a[2] + s * (b[2] - a[2])))
    return m


piante = [p for p in json.loads((CARTELLA / "piante.json").read_text()) if p["group"] not in ("Flowers", "Pennyworts")]
assert not any(p["kind"].split("_")[0] in NUOVE for p in piante), "si riparte dalle liste di prima dei cinque fiori"
file, ciuffi, P, erica, t, n = leggi_ciuffi(piante)
terra, fughe, quante = Posa(), Posa(), collections.Counter()

# ------------------------------------------------------------------ l'armeria dei prati torna erba, quella sulla roccia resta
NOME_SCOGLIERA = "res://src/levels/narrows_porto/riva/scogliera_terra.tres"
testo = (RADICE / NOME_SCOGLIERA.removeprefix("res://")).read_text()
sc_che = re.search(r"kinds = PackedStringArray\((.*)\)", testo)[1].split(", ")
sc_dove = re.findall(r"Transform3D\([^()]*\)", testo)
sc_p = np.array([[float(x) for x in q[12:-1].split(",")][9:] for q in sc_dove])
_, tt = raggi(sc_p + SU * 0.5, -SU, 1.5)
mobile = np.array(["armeria" in c for c in sc_che]) & ((np.arange(len(sc_che)) < len(sc_che) - 150) | (tt >= 0) & PRATO[QUALE[tt]])
sulla_roccia = ~mobile
fisse = sc_p[sulla_roccia]
P = np.r_[P, sc_p[mobile]]
t, n = np.r_[t, tt[mobile]], np.r_[n, NORMALI[tt[mobile]] * np.sign(NORMALI[tt[mobile]][:, 1:2] + 1e-9)]
erica = np.r_[erica, np.zeros(mobile.sum(), bool)]
da_armeria = np.arange(len(P)) >= len(ciuffi)

# ------------------------------------------------------------------ dove un fiore puo' stare
ripido, _ = attorno(P, 0.5, 12)
via = dal_percorso(P)
battuto = np.where(t >= 0, ROSSO[F[t]].mean(1), 0)
buono = (t >= 0) & PRATO[QUALE[t]] & (via > 0.2) & (battuto < 0.55) & (n[:, 1] > 0.70) & ((ripido > 0.45).mean(1) < 0.25)
buono &= cKDTree(np.array([p["at"] for p in piante if p["che"] == "ginestrone"], float)).query(P)[0] > 0.7
buono &= cKDTree(np.r_[fisse, [p["at"] for p in piante if p["group"] in ("Ortaggi", "WallPlants")]]).query(P)[0] > 0.35
preso = np.zeros(len(P), bool)
spine = cKDTree(np.array([p["at"] for p in piante if p["che"] == "ginestrone"], float))
ferme = cKDTree(np.r_[fisse, [p["at"] for p in piante if p["group"] in ("Ortaggi", "WallPlants")]])
arm_che, arm_dove = [], []
for massa in DISEGNO["masse"]:
    che, L = massa["che"], np.array(massa["linea"], float)
    bordo = 1.7 * L[:, 2].max()
    quanti = int(np.prod(np.ptp(L[:, :2], axis=0) + 2 * bordo) * 60)
    s = np.c_[caso.uniform(L[:, 0].min() - bordo, L[:, 0].max() + bordo, quanti), np.zeros(quanti), caso.uniform(L[:, 1].min() - bordo, L[:, 1].max() + bordo, quanti)]
    fuori = dentro(s, massa["linea"])
    s, fuori = s[fuori < 1.8], fuori[fuori < 1.8]
    # la quota del prato: quella del ciuffo piu' vicino in pianta, purche' sotto la linea (sopra possono esserci rami)
    vicini = cKDTree(P[buono][:, [0, 2]])
    lontano, chi = vicini.query(s[:, [0, 2]])
    s[:, 1] = P[buono][chi, 1]
    d, ts = raggi(s + SU * 0.8, -SU, 2)
    s[:, 1] += 0.8 - np.where(ts >= 0, d, 0.8)
    grana = macchie(s, 3.2, 21) * 0.30 + macchie(s, 1.1, 22) * 0.25  # bordo frastagliato e ciuffi piu' fitti dentro la massa
    fuori = fuori * (1 + np.clip(grana, -0.4, 0.6))
    nm = np.abs(NORMALI[ts][:, 1])
    va = (ts >= 0) & PRATO[QUALE[ts]] & (lontano < 1.2) & (nm > 0.70) & (dal_percorso(s) > 0.2) & (np.where(ts >= 0, ROSSO[F[ts]].mean(1), 1) < 0.55) & al_buio(s)
    va &= (spine.query(s)[0] > 0.6) & (ferme.query(s)[0] > 0.3)
    quota = np.where(fuori < 1, massa["fitto"], 0.05 * np.exp(-np.clip(fuori - 1, 0, 9) * 2))
    va &= caso.random(len(s)) < quota
    passo = STACCO[che] * (1 + 1.3 * np.clip(fuori, 0, 1.2) ** 3) * np.where(grana > 0.12, 1.5, 1.0)
    messi = np.zeros((0, 3))
    for q in np.flatnonzero(va)[np.argsort(caso.random(va.sum()))]:
        if len(messi) and np.linalg.norm(messi - s[q], axis=1).min() < passo[q]:
            continue
        messi = np.r_[messi, s[q][None]]
        f0, nn = min(fuori[q], 1.4), NORMALI[ts[q]] * np.sign(NORMALI[ts[q]][1])
        quante[massa["zona"], che] += 1
        if che == "armeria":
            f = "e" if f0 < 0.4 else ("d" if caso.random() < 0.6 else "f")
            arm_che.append(f'"armeria_{f}"')
            arm_dove.append((appoggia(nn, 0.7) @ gira(caso.uniform(0, 6.283)) * caso.uniform(0.85, 1.25) * (1.15 - 0.25 * f0), s[q] - SU * 0.015))
            continue
        f = forma(che, s[q])
        terra.metti(f"{che}_{f}", appoggia(nn, 0.6) @ gira(caso.uniform(0, 6.283)) * caso.uniform(0.8, 1.2) * (1.15 - 0.25 * f0) * (1.0 if f == "a" else 1.25) * MISURA.get(che, 1.0), s[q] - SU * 0.01)
    if len(messi):  # i ciuffi d'erba che la massa copre le lasciano il posto
        preso |= (cKDTree(messi).query(P)[0] < 0.30) & (caso.random(len(P)) < np.where(erica, 0.5, 0.92))
    print(massa["zona"], che, len(messi), flush=True)

for q in np.flatnonzero(preso & ~da_armeria):
    file[ciuffi[q]["file"]][3].add(ciuffi[q]["index"])


def riga(m, p):
    return "Transform3D(" + ", ".join(f"{a:.4f}" for a in m.ravel()) + "".join(f", {a:.3f}" for a in p) + ")"


def scrivi(nome, testo, che, dove):
    testo = re.sub(r"kinds = PackedStringArray\(.*\)", lambda _: "kinds = PackedStringArray(" + ", ".join(che) + ")", testo)
    testo = re.sub(r"places = Array\[Transform3D\]\(\[.*\]\)", lambda _: "places = Array[Transform3D]([" + ", ".join(dove) + "])", testo)
    (USCITA / nome.split("/")[-1]).write_text(testo)


# l'erba che torna dove l'armeria se ne va, solo se li' accanto non ce n'e' gia'
restano = cKDTree(P[~preso & ~da_armeria])
torna = [q for q in np.flatnonzero(da_armeria & ~preso) if restano.query(P[q])[0] > 0.28]
base = "res://src/levels/narrows_porto/riva/harbour_plants.tres"
for nome, (testo_, che, posti_, via_) in file.items():
    resta = [k for k in range(len(che)) if k not in via_]
    che, posti_ = [che[k] for k in resta], [posti_[k] for k in resta]
    if nome == base:
        for q in torna:
            che.append(f'"festuca_{caso.choice(list("abc"))}"')
            posti_.append(riga(appoggia(n[q], 0.5) @ gira(caso.uniform(0, 6.283)) * caso.uniform(0.8, 1.15), P[q]))
    if via_ or nome == base:
        scrivi(nome, testo_, che, posti_)
scrivi(NOME_SCOGLIERA, testo, [sc_che[k] for k in np.flatnonzero(sulla_roccia)] + arm_che, [sc_dove[k] for k in np.flatnonzero(sulla_roccia)] + [riga(*x) for x in arm_dove])
print("ciuffi tolti", int((preso & ~da_armeria).sum()), "di cui eriche", int((preso & erica).sum()), "- armerie spostate", int(mobile.sum()), "- festuche tornate", len(torna))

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
    scelto = np.array([np.linalg.norm(p[:, [0, 2]] - (x, z), axis=1) < r for x, z, r in DISEGNO["muretti"]]).any(0)
    v = np.where(buoni & scelto, 0.5 * macchie(p, 4, 15) + 0.6 * vicino(dal_percorso(p, -3, 3)), -9)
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
ancora = np.array([np.exp(-np.linalg.norm(radice - a, axis=1) / 3) for a in DISEGNO["muri"]]).max(0)  # pochi muri scelti, non uno qui e uno li'
v = np.where(ok & (ancora > 0.12), 0.45 * umido + 0.45 * np.exp(-compagne / 0.8) + 0.9 * ancora + caso.normal(0, 0.04, len(radice)), -9)
posti = []
for k in np.argsort(-v):
    if v[k] < 0.25 or len(posti) >= 90:
        break
    if any(np.linalg.norm(radice[q] - radice[k]) < 0.22 for q in posti) or sum(np.linalg.norm(radice[q] - radice[k]) < 1.6 for q in posti) >= 9:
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
print("fiori da terra", len(terra.che) + len(arm_che), "nei muri", len(fughe.che))
sposta = {"fiori_terra.tres": terra, "fiori_fughe.tres": fughe}
for nome, posa in sposta.items():
    (USCITA / nome).write_text((RADICE / POSE / nome).read_text())
    scrivi(nome, (USCITA / nome).read_text(), [f'"{k}"' for k in posa.che], [riga(*x) for x in posa.dove])
