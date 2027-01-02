"""Che cosa c'e' nel porto a zone e dove puo' nascere una pianta: parti comuni a semina_scogliera.py e semina_composta.py.

Il primo argomento dello script che la usa e' la cartella con suolo.json, suolo.bin (ground_faces.tscn) e piante.json (harbour_plants.tscn).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

RADICE = Path(__file__).resolve().parents[3]
CARTELLA = Path(sys.argv[1])
POSE = "src/levels/narrows_porto/riva/"
SU = np.array([0.0, 1.0, 0.0])
SOLE = np.array([-0.203, 0.727, 0.656])  # verso il sole di mezzogiorno (DayNightCycle, narrows_noon)
MARE = np.array([-0.35, 0.0, 0.94])  # da dove viene il vento
ROCCIA = ("rupe", "affiora", "cava.tres", "masso_")
MURO = ("pietra.tres", "pietra_licheni", "arenaria", "scisto", "granito", "blocchi_al_sole", "rupe")
CHIUSI = ("_interno", "relitto", "casa_pescatori", "cantina/", "Fire", "House", "Load", "Zattera", "cancello", "gru_", "barche", "secca", "ponte/", "scaletta/")
FISSE = {"WallPlants", "CengiaPiante", "Ortaggi", "TrialTrees", "TrialTufts"}


# ------------------------------------------------------------------ che cosa c'e'
def suolo():
    elenco, dati, qui = json.loads((CARTELLA / "suolo.json").read_text()), (CARTELLA / "suolo.bin").read_bytes(), 0
    v, f, quale, rosso, base = [], [], [], [], 0
    for k, s in enumerate(elenco):
        p = np.frombuffer(dati, "<f4", s["points"] * 3, qui).reshape(-1, 3); qui += p.nbytes
        i = np.frombuffer(dati, "<i4", s["index"], qui).reshape(-1, 3); qui += i.nbytes
        r = np.frombuffer(dati, "<f4", s["path"], qui); qui += r.nbytes
        v.append(p); f.append(i + base); quale.append(np.full(len(i), k)); rosso.append(r if len(r) else np.zeros(len(p), "f4"))
        base += len(p)
    return elenco, np.concatenate(v), np.concatenate(f), np.concatenate(quale), np.concatenate(rosso)


ELENCO, V, F, QUALE, ROSSO = suolo()
MAGLIA = trimesh.Trimesh(V, F, process=False)
NORMALI = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
AREE = np.linalg.norm(NORMALI, axis=1) / 2
NORMALI = NORMALI / np.maximum(AREE[:, None] * 2, 1e-12)
NOME = np.array([s["name"] + " " + s["material"] for s in ELENCO])
PRATO = np.array(["/prato" in n for n in NOME])
E_ROCCIA = np.array([any(r in n for r in ROCCIA) and "/prato" not in n for n in NOME])
E_MURO = np.array([any(n.split(" ")[1].startswith(m) for m in MURO) and not any(c in n for c in CHIUSI) for n in NOME])


def raggi(da, verso, lungo=np.inf):
    """Distanza del primo incontro (inf se niente) e triangolo (-1)."""
    da, verso = np.atleast_2d(da).astype(float), np.broadcast_to(verso, np.shape(np.atleast_2d(da))).astype(float)
    punti, chi, tri = MAGLIA.ray.intersects_location(da, verso, multiple_hits=False)
    d, t = np.full(len(da), np.inf), np.full(len(da), -1)
    d[chi], t[chi] = np.linalg.norm(punti - da[chi], axis=1), tri
    t[d > lungo] = -1
    d[d > lungo] = np.inf
    return d, t


def attorno(p, raggio, quanti, sopra=0.8):
    """Dislivello (positivo = scende) e triangolo sotto `quanti` punti in cerchio: matrici (n, quanti)."""
    a = np.arange(quanti) / quanti * 2 * np.pi
    q = (p[:, None] + np.c_[np.cos(a), np.zeros(quanti), np.sin(a)][None] * raggio + SU * sopra).reshape(-1, 3)
    d, t = raggi(q, -SU, 60)
    return (np.where(np.isinf(d), 60, d) - sopra).reshape(-1, quanti), t.reshape(-1, quanti)


def aperto(p, alto=0.35):
    """Quanto vento di mare arriva: parte dei raggi bassi verso il mare che non incontra niente entro 40 m."""
    a = np.radians([-60, -40, -20, 0, 20, 40, 60])
    base = np.arctan2(MARE[2], MARE[0])
    versi = [np.array([np.cos(base + b), 0.10, np.sin(base + b)]) for b in a]
    return np.mean([np.isinf(raggi(p + SU * alto, v / np.linalg.norm(v), 40)[0]) for v in versi], axis=0)


def cielo(p):
    """Parte del cielo che si vede da un punto."""
    versi = [SU] + [np.array([np.cos(a) * c, np.sqrt(1 - c * c), np.sin(a) * c]) for c in (0.55, 0.9) for a in np.arange(6) * np.pi / 3 + c]
    return np.mean([np.isinf(raggi(p, v, 60)[0]) for v in versi], axis=0)


def macchie(p, larghe, seme):
    """Rumore a onde fra -1 e 1, con macchie di circa `larghe` metri."""
    r = np.random.default_rng(seme)
    return sum(np.sin(p @ (v / np.linalg.norm(v) * 6.283 / larghe * r.uniform(0.7, 1.5)) + r.uniform(0, 6.28)) for v in r.normal(0, 1, (6, 3))) / 2.5


zona = json.loads((RADICE / "src/levels/narrows_porto/data/zone_grigio.json").read_text())
orto = [(p["x"], p["y"], p["z"]) for p in json.loads((RADICE / "src/levels/narrows_porto/data/orti_erbe.json").read_text())["points"]]


def dal_percorso(p, giu=-1.5, su=2.2):
    """Metri fra ogni punto e il bordo del percorso piu' vicino alla sua quota."""
    m = np.full(len(p), 99.0)
    for via in zona["percorsi"].values():
        q = np.array(via["punti"], float)
        for a, b in zip(q[:-1], q[1:]):
            d = (b - a)[[0, 2]]
            t = np.clip(((p[:, [0, 2]] - a[[0, 2]]) @ d) / max(d @ d, 1e-9), 0, 1)
            y = a[1] + t * (b[1] - a[1])
            lato = np.linalg.norm(p[:, [0, 2]] - a[[0, 2]] - t[:, None] * d, axis=1) - (1.0 if via["principale"] else 0.6)
            m = np.where((p[:, 1] - y > giu) & (p[:, 1] - y < su), np.minimum(m, lato), m)
    for q in orto:
        m = np.minimum(m, np.linalg.norm(p - q, axis=1) - 0.7)
    return m


def vicino(via):
    """1 accanto a un percorso, 0 lontano: le piante nuove vanno prima dove qualcuno le vede."""
    return np.exp(-np.clip(via, 0, 99) / 8)


def gira(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def appoggia(n, quanto):
    """Rotazione che inclina la pianta verso la normale del terreno, di `quanto` (0-1)."""
    n = SU * (1 - quanto) + n * quanto
    n /= np.linalg.norm(n)
    v, c = np.cross(SU, n), n[1]
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


class Posa:
    def __init__(self):
        self.che, self.dove = [], []

    def metti(self, che, m, p):
        self.che.append(che); self.dove.append((m, p))

    def salva(self, nome):
        righe = ["Transform3D(" + ", ".join(f"{a:.4f}" for a in m.ravel()) + "".join(f", {a:.3f}" for a in p) + ")" for m, p in self.dove]
        (RADICE / POSE / nome).write_text('[gd_resource type="Resource" script_class="ShorePlanting" format=3]\n\n'
                                          '[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/shore_planting.gd" id="1_planting"]\n\n[resource]\n'
                                          'script = ExtResource("1_planting")\n'
                                          "kinds = PackedStringArray(" + ", ".join(f'"{k}"' for k in self.che) + ")\n"
                                          "places = Array[Transform3D]([" + ", ".join(righe) + "])\n")


# ------------------------------------------------------------------ i ciuffi che possono lasciare il posto
def leggi_ciuffi(piante):
    """Liste di posa da riscrivere, ciuffi di festuca ed erica, posto a terra, quali sono erica, triangolo sotto e normale."""
    file = {}
    for p in piante:
        if p["file"] not in file:
            testo = (RADICE / p["file"].removeprefix("res://")).read_text()
            file[p["file"]] = [testo, re.search(r"kinds = PackedStringArray\((.*)\)", testo)[1].split(", "), re.findall(r"Transform3D\([^()]*\)", testo), set()]
        p["che"] = p["kind"].split("_")[0]
    ciuffi = [p for p in piante if p["che"] in ("festuca", "erica") and p["group"] not in FISSE]
    P = np.array([p["at"] for p in ciuffi], float)
    erica = np.array([p["che"] == "erica" for p in ciuffi])
    d, t = raggi(P + SU * 0.5, -SU, 3)
    P[:, 1] = np.where(t >= 0, P[:, 1] + 0.5 - d, P[:, 1])
    n = np.where((t >= 0)[:, None], NORMALI[t], SU)
    n *= np.sign(n[:, 1:2] + 1e-9)
    return file, ciuffi, P, erica, t, n


def togli_ciuffi(file):
    """Riscrive le liste di posa senza i ciuffi segnati nell'insieme in coda a ogni voce di `file`."""
    for nome, (testo, che, posti_, via_) in file.items():
        if not via_:
            continue
        resta = [k for k in range(len(che)) if k not in via_]
        testo = re.sub(r"kinds = PackedStringArray\(.*\)", lambda _: "kinds = PackedStringArray(" + ", ".join(che[k] for k in resta) + ")", testo)
        testo = re.sub(r"places = Array\[Transform3D\]\(\[.*\]\)", lambda _: "places = Array[Transform3D]([" + ", ".join(posti_[k] for k in resta) + "])", testo)
        (RADICE / nome.removeprefix("res://")).write_text(testo)


# ------------------------------------------------------------------ le fughe di muri e pareti
def cerca_fughe(caso, quanti=60000):
    """Punti di muro con una fuga vera: radice, verso in fuori, lato, cielo, sole, vento, altezza da terra, se e' fuga e se e' libera."""
    centro = V[F].mean(1)
    ok = E_MURO[QUALE] & (np.abs(NORMALI[:, 1]) < 0.45) & (centro[:, 1] > 1.3) & (AREE > 1e-5)
    scelti = caso.choice(np.flatnonzero(ok), quanti, p=AREE[ok] / AREE[ok].sum())
    p, m = centro[scelti], NORMALI[scelti] * (1, 0, 1)
    m /= np.linalg.norm(m, axis=1)[:, None]
    fuori = np.ones(len(p), bool)
    d, _ = raggi(p + m * 0.02, m, 0.9)
    d2, _ = raggi(p - m * 0.02, -m, 0.9)
    m = np.where((np.isinf(d2) & ~np.isinf(d))[:, None], -m, m)  # triangoli con il verso al contrario
    d, _ = raggi(p + m * 0.02, m, 0.9)
    fuori = np.isinf(d)  # davanti c'e' aria
    p, m = p[fuori], m[fuori]
    luce = cielo(p + m * 0.15)
    fuori = luce > 0.12
    p, m, luce = p[fuori], m[fuori], luce[fuori]
    lato = np.cross(SU, m)
    # la fuga: lungo la verticale la faccia rientra di piu' in un punto che attorno, e resta muro sopra, sotto e di fianco
    alti = np.linspace(-0.16, 0.16, 17)
    prof = np.stack([raggi(p + m * 0.35 + SU * a, -m, 0.8)[0] for a in alti], 1)
    faccia = np.median(prof, 1)
    cava = prof - faccia[:, None]
    dove = cava[:, 2:-2].argmax(1) + 2
    fondo = cava[np.arange(len(p)), dove]
    fianchi = np.stack([raggi(p + m * 0.35 + lato * b, -m, 0.8)[0] for b in (-0.2, -0.1, 0.1, 0.2)], 1) - faccia[:, None]
    e_fuga = np.isfinite(prof).all(1) & (fondo > 0.010) & (fondo < 0.22) & (np.abs(fianchi) < 0.07).all(1) & (np.abs(cava[:, [0, -1]]) < 0.07).all(1)
    radice = p + m * (0.35 - faccia)[:, None] + SU * alti[dove][:, None] - m * 0.01
    al_sole = np.isinf(raggi(p + m * 0.1, SOLE, 60)[0]) & (m @ SOLE > 0.1)
    v3 = aperto(p + m * 0.2, 0.0)
    a_terra = raggi(p + m * 0.25, -SU, 6)[0]
    via3 = dal_percorso(radice)
    # dove Wren passa vicino si lasciano libere le altezze di mani e spalle; gli anelli si scalano
    libera = (via3 > 0.45) | (a_terra > 2.3) | ((a_terra < 0.5) & (via3 > 0.1))
    for a in zona["pareti"]:
        s = np.array(a["scatola"])
        libera &= ~((radice > s[:3] - 0.6) & (radice < s[3:] + 0.6)).all(1)
    return radice, m, lato, luce, al_sole, v3, a_terra, e_fuga, libera
