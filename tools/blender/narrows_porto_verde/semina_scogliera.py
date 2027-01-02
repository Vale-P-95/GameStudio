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
import re
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

RADICE = Path(__file__).resolve().parents[3]
CARTELLA = Path(sys.argv[1])
POSE = "src/levels/narrows_porto/riva/"
caso = np.random.default_rng(20270102)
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


terra, fughe = Posa(), Posa()
# ------------------------------------------------------------------ nei prati: al posto di festuca ed erica
piante = json.loads((CARTELLA / "piante.json").read_text())
assert not any(p["kind"][:-1] in ("armeria_", "finocchio_") and p["kind"][-1] in "def" for p in piante), "queste piante ci sono gia': si riparte dalle liste di prima"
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
ok = E_MURO[QUALE] & (np.abs(NORMALI[:, 1]) < 0.45) & (centro[:, 1] > 1.3) & (AREE > 1e-5)
scelti = caso.choice(np.flatnonzero(ok), 60000, p=AREE[ok] / AREE[ok].sum())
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
    for nome, (testo, che, posti_, via_) in file.items():
        if not via_:
            continue
        resta = [k for k in range(len(che)) if k not in via_]
        testo = re.sub(r"kinds = PackedStringArray\(.*\)", lambda _: "kinds = PackedStringArray(" + ", ".join(che[k] for k in resta) + ")", testo)
        testo = re.sub(r"places = Array\[Transform3D\]\(\[.*\]\)", lambda _: "places = Array[Transform3D]([" + ", ".join(posti_[k] for k in resta) + "])", testo)
        (RADICE / nome.removeprefix("res://")).write_text(testo)
    terra.salva("scogliera_terra.tres")
    fughe.salva("scogliera_fughe.tres")
