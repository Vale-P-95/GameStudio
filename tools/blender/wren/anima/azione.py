"""Porta sullo scheletro di Wren un'azione catturata che non si ripete: salto, capriola, colpi.

    python3 azione.py scheda.json rig.blend uscita.blend

La scheda dice cattura, finestra, posa neutra e ritocchi. Tronco e testa prendono la rotazione rispetto alla posa
neutra dell'attore, braccia e gambe le direzioni delle ossa; i piedi restano dove toccano terra, sulla suola vera.
Coordinate di Blender: Wren guarda verso -Y, la sua sinistra e' +X.
"""

import json
import math
import os
import sys

import bpy
import numpy as np
from scipy.interpolate import PchipInterpolator
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cammina as C  # noqa: E402
import tocca_corpo  # noqa: E402
from mani import cornice, giro_su_osso, ruota_su, verso  # noqa: E402

FPS = C.FPS
PRESA = "/tmp/wren-corpo/presa.json"
PREDEFINITI = {
    "ginocchio_sul_piede": 0.0,  # quanto la punta del piede guida il ginocchio a gamba tesa
    "apri_braccia": 5.0,  # la giacca e' piu' larga della maglia dell'attore
    "clavicola": 0.7,
    "testa": 0.8,
    "distesa": 0.992,
    "morbido": 2.0,  # fotogrammi della cattura (120 al secondo) su cui si liscia
    "chiude_dita": 0.15,
    "polso_pende": 0.0,
    "lembi": 1.0,
    "altezza_volo": 1.0,  # amplifica la salita del bacino e dei piedi quando tutti e due sono in aria
    "tempi": None,  # coppie [secondo della cattura, secondo finale]
    "alza_bacino": 0.0,
    "passo_largo": 1.0,  # di quanto i piedi si aprono e si incrociano di lato rispetto al bacino: un passo laterale che diventa corsa
    "inclina": None,  # coppie [secondo finale, gradi in avanti] aggiunte al busto
    "specchia": False,
    "corpo_a_terra": False,
    "raccogli": {},  # per lato, coppie [secondo finale, 0-1]: il braccio si chiude davanti al petto
    "impugna": "",  # mani che tengono la spada: "R" o "RL"
    "polso_lama": [28.0, 135.0],  # angolo fra avambraccio e lama che un polso vero concede; 0 = in linea
    "taglio": None,  # coppie [secondo finale, gradi]: inclina il piano delle braccia; negativo = le mani alte vanno a destra
    "talloni": None,  # coppie [secondo finale, 0-1]: quanto il tallone sta giu' mentre il piede e' in appoggio
    "pianta": False,  # in appoggio il piede sta tutto a terra: nei colpi il peso e' pieno
    # la lama resta nel piano in cui gira l'avambraccio fra "da" e "a" (secondi) e lo insegue di "ritardo" gradi;
    # "peso" dice quando vale (0 = polso della cattura). Serve quando l'attore non faceva lavorare il polso.
    "piano": None,
    # guardia di caricamento, negli assi del petto (sinistra, dietro, alto): "mani" in metri dal mezzo delle spalle,
    # "lama" direzione, "peso" coppie [secondo finale, 0-1]. Serve quando l'attore porta le mani troppo dietro la testa.
    "guardia": None,
    # direzione della lama nel mondo (sinistra, dietro, alto), a mano: [secondo finale, x, y, z]; vince sul polso della cattura
    "lama": None,
    # mani guidate a mano, negli assi del petto dal mezzo delle spalle: [secondo finale, sinistra, dietro, alto, peso 0-1]
    "mani": None,
    # verso del gomito sinistro, negli stessi assi: [secondo finale, sinistra, dietro, alto, peso]
    "gomito_sinistro": None,
    # giri in piu' attorno alla verticale, in gradi, coppie [secondo finale, gradi]: positivo = verso la sinistra di Wren.
    # Le braccia seguono il petto; i piedi restano dove sono.
    "torci": {},
    # mento al petto e testa verso la spalla sinistra, in gradi rispetto al busto: [secondo finale, avanti, a sinistra]
    "raccogli_testa": None,
    "filo_segue": 0.8,  # quanto il filo resta legato all'avambraccio anche nel colpo: alto = polso piu' naturale
    "fasi": {},  # nome: secondo finale in cui comincia; diventano segnalibri dell'azione
    "frusta": None,  # coppie [secondo finale, gradi]: di quanto il polso distende la lama nel colpo
    "passi": [],  # passi aggiunti alla cattura: {"lato", "da", "a" in fotogrammi, "avanti", "fuori", "alza" in metri}
    "avanza": None,  # coppie [secondo finale, metri]: il bacino che accompagna i passi
    "affonda": None,  # coppie [secondo finale, metri]: quanto si abbassa il bacino
}


# ------------------------------------------------------------------ segnali
def quasi_teso(spalla, polso, lungo, da=0.92, fino=0.985):
    """Avvicina il polso alla spalla quando il braccio sta per tendersi, cosi' non arriva di colpo al limite."""
    via = polso - spalla
    d, soglia, resto = np.linalg.norm(via), da * lungo, (fino - da) * lungo
    if d <= soglia:
        return polso
    return spalla + via / d * (soglia + resto * math.tanh((d - soglia) / resto))


def liscia(x, sigma):
    if sigma <= 0:
        return x
    r = int(4 * sigma) + 1
    w = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    w /= w.sum()
    piano = x.reshape(len(x), -1)
    lungo = np.r_[np.repeat(piano[:1], r, 0), piano, np.repeat(piano[-1:], r, 0)]
    fuori = np.column_stack([np.convolve(lungo[:, i], w, "valid") for i in range(piano.shape[1])])
    return fuori.reshape(x.shape)


def ortogonale(m):
    u, _, v = np.linalg.svd(m)
    return u @ v


def campiona(x, t):
    """Valori a tempi frazionari (in fotogrammi della cattura)."""
    i = np.clip(np.floor(t).astype(int), 0, len(x) - 2)
    f = (t - i).reshape(-1, *([1] * (x.ndim - 1)))
    return x[i] * (1 - f) + x[i + 1] * f


def tempi_finali(scheda, dt, lung):
    """Tempo della cattura per ogni fotogramma finale; la curva passa per i punti dati senza spigoli."""

    if scheda["tempi"]:
        src, dst = np.array(scheda["tempi"], float).T
    else:
        src = dst = np.array([0.0, (lung - 1) * dt])
    n = int(round(dst[-1] * FPS)) + 1
    return np.clip(PchipInterpolator(dst, src)(np.arange(n) / FPS), 0, (lung - 1) * dt) / dt


def curva(punti, n):
    """Valore per fotogramma di una curva data per coppie [secondo, valore]."""

    if not punti:
        return np.zeros(n)
    t, v = np.array(punti, float).T
    return PchipInterpolator(t, v)(np.clip(np.arange(n) / FPS, t[0], t[-1]))


# ------------------------------------------------------------------ cattura
def leggi(scheda, gamba):
    nomi, dt, rot, pos = C.bvh.cinematica(scheda["cattura"])
    j = {n: i for i, n in enumerate(nomi)}
    a, b = scheda["finestra"]
    neutro = scheda["neutro"]  # nelle conversioni BVH della CMU il fotogramma 0 e' la posa a T, sempre dritta
    tutto = pos
    # il davanti e' quello del bacino nella posa neutra, o la direzione di marcia
    if "marcia" in scheda:
        d = pos[scheda["marcia"][1], 0] - pos[scheda["marcia"][0], 0]
    else:
        fr = scheda.get("fronte", neutro)  # fotogramma in cui l'attore guarda il bersaglio
        lato = pos[fr, j["LeftUpLeg"]] - pos[fr, j["RightUpLeg"]]
        d = np.cross(lato, [0, 1, 0])
    m = C.CAMBIO @ np.array(Matrix.Rotation(-math.atan2(d[0], d[2]), 3, "Y"))
    if scheda.get("gira"):
        m = C.giro("Z", scheda["gira"]) @ m
    m0 = m if neutro else C.CAMBIO  # la posa a T guarda sempre avanti, qualunque sia la marcia
    r0 = np.einsum("ab,jbc->jac", m0, rot[neutro])
    pos0 = np.einsum("ab,jb->ja", m0, pos[neutro]) * C.CMU
    rot = np.einsum("ab,tjbc->tjac", m, rot[a:b + 1])
    pos = np.einsum("ab,tjb->tja", m, pos[a:b + 1]) * C.CMU
    if not neutro:  # il bacino della posa a T sta altrove: lo si porta dove comincia l'azione
        pos0[:, :2] += pos[0, 0, :2] - pos0[0, :2]
    q = lambda x, y: np.linalg.norm(pos0[j[x]] - pos0[j[y]])  # noqa: E731
    scala = gamba / (q("LeftUpLeg", "LeftLeg") + q("LeftLeg", "LeftFoot"))
    d = np.einsum("tjab,jcb->tjac", rot, r0)  # rotazione dalla posa neutra
    pos, pos0 = pos * scala, pos0 * scala
    # terra vera: il punto piu' basso delle punte in tutta la cattura; la posa neutra ci si appoggia
    punte = np.einsum("ab,tjb->tja", m, tutto[:, [j["LeftToeBase"], j["RightToeBase"]]])[:, :, 2] * C.CMU * scala
    pos0[:, 2] += np.percentile(punte.min(1), 3) - min(pos0[j["LeftToeBase"], 2], pos0[j["RightToeBase"], 2])
    if scheda["specchia"]:
        sp = np.diag([-1.0, 1, 1])
        d, pos, pos0 = sp @ d @ sp, pos * [-1, 1, 1], pos0 * [-1, 1, 1]
        scambia = [j[n.replace("Left", "@").replace("Right", "Left").replace("@", "Right")
                     if "Left" in n or "Right" in n else {"L": "R", "R": "L"}[n[0]] + n[1:]
                     if n[:4] in ("LHip", "RHip", "LThu", "RThu") else n] for n in nomi]
        d, pos, pos0 = d[:, scambia], pos[:, scambia], pos0[scambia]
    s = scheda["morbido"]
    pos, d = liscia(pos, s), liscia(d, s)
    t = tempi_finali(scheda, dt, len(pos))
    pos, d = campiona(pos, t), campiona(d, t)
    d = np.array([[ortogonale(x) for x in f] for f in d])
    # l'origine e' il bacino della posa neutra, sopra i piedi di Wren
    origine = np.r_[pos0[0, :2] - scheda["bacino_riposo"], 0.0]
    pos, pos0 = pos - origine, pos0 - origine
    terra = min(pos0[j["LeftToeBase"], 2], pos0[j["RightToeBase"], 2])
    aggiungi_passi(scheda, j, pos)
    return j, pos, pos0, d, terra


def aggiungi_passi(scheda, j, pos):
    """Chi e' stato catturato colpiva quasi da fermo: qui il corpo avanza e i piedi fanno il passo."""
    n = len(pos)
    k = np.arange(n)
    sposta = np.zeros_like(pos)
    corpo = np.column_stack([np.zeros(n), -curva(scheda["avanza"], n), -curva(scheda["affonda"], n)])
    sposta += corpo[:, None]
    for q, src in (("L", "Left"), ("R", "Right")):
        piede_ = np.zeros((n, 3))
        for p in scheda["passi"]:
            if p["lato"] != q:
                continue
            u = np.clip((k - p["da"]) / (p["a"] - p["da"]), 0, 1)
            piede_ += np.outer(C.liscio(u), [p.get("fuori", 0.0) * (1 if q == "L" else -1), -p["avanti"], 0])
            piede_[:, 2] += p.get("alza", 0.06) * np.sin(math.pi * u) ** 1.5
        for nome in ("Foot", "ToeBase"):
            sposta[:, j[src + nome]] = piede_
        sposta[:, j[src + "Leg"]] = 0.5 * (piede_ + corpo)
    pos += sposta
    largo = scheda["passo_largo"]
    if largo != 1.0:
        centro = pos[:, 0, 0].copy()
        for src in ("Left", "Right"):
            for nome, k in (("Foot", largo), ("ToeBase", largo), ("Leg", (1 + largo) / 2)):
                i = j[src + nome]
                pos[:, i, 0] = centro + (pos[:, i, 0] - centro) * k


def appoggi(punta, caviglia, terra, scheda, lato):
    """Tratti in cui il piede e' a terra e fermo. La scheda puo' dettarli."""
    n = len(punta)
    if "appoggi" in scheda:
        return [tuple(x) for x in scheda["appoggi"][lato]]
    v = np.linalg.norm(np.gradient(punta[:, :2], axis=0), axis=1) * FPS
    giu = (punta[:, 2] < terra + 0.045) & (v < 0.6)
    tratti, i = [], 0
    while i < n:
        if giu[i]:
            f = i
            while f + 1 < n and giu[f + 1]:
                f += 1
            if f - i >= 6:
                tratti.append((i, f))
            i = f
        i += 1
    return tratti


def piede(q, pos, pos0, d, j, terra, forma, scheda, tratti):
    """Caviglia, rotazione del piede e della punta: durante l'appoggio l'avampiede resta inchiodato."""
    src = "Left" if q == "L" else "Right"
    n = len(pos)
    cav0, pianta = np.array(forma["caviglia"]), np.array(forma["pianta"])
    r = d[:, j[src + "Foot"]].copy()
    rp = d[:, j[src + "ToeBase"]].copy()
    cav = pos[:, j[src + "Foot"]] + [0, 0, cav0[2] - pos0[j[src + "Foot"], 2]]
    a_terra = np.zeros(n, bool)
    for i, f in tratti:
        a_terra[i:f + 1] = True

    def basso(k):
        dietro = ((forma["suola_piede"] - cav0) @ r[k].T)[:, 2].min()
        davanti = ((forma["suola_punta"] - pianta) @ rp[k].T + r[k] @ (pianta - cav0))[:, 2].min()
        return min(dietro, davanti) + cav[k, 2]

    giu = curva(scheda["talloni"], n)
    # in appoggio la punta resta piatta quando il tallone si alza, e il piede non si inclina di lato
    for k in range(n):
        punta = r[k] @ np.array([0, -1.0, 0])
        su = 0.0 if scheda["pianta"] else math.asin(np.clip(punta[2], -1, 1)) * (1 - giu[k])
        yaw = math.degrees(math.atan2(punta[0], -punta[1]))
        if a_terra[k]:
            piatto = C.giro("Z", yaw)
            r[k] = piatto @ C.giro("X", -math.degrees(su) if abs(su) > math.radians(4) else 0)
            rp[k] = piatto @ (C.giro("X", -max(0.0, math.degrees(su))))
    r, rp = (np.array([ortogonale(x) for x in liscia(y, 2.0)]) for y in (r, rp))
    corr = np.full((n, 3), np.nan)
    for i, f in tratti:
        palla = np.array([cav[k] + r[k] @ (pianta - cav0) for k in range(i, f + 1)])
        fermo = np.median(palla, axis=0)
        for k in range(i, f + 1):
            corr[k, :2] = fermo[:2] - palla[k - i, :2]
            corr[k, 2] = -basso(k)
    noti = np.where(~np.isnan(corr[:, 0]))[0]
    if not len(noti):
        return cav, r, rp, a_terra
    corr[: noti[0]], corr[noti[-1] + 1:] = corr[noti[0]], corr[noti[-1]]
    for i, f in zip(noti, noti[1:]):
        if f - i > 1:
            u = C.liscio(np.arange(1, f - i) / (f - i))[:, None]
            corr[i + 1:f] = corr[i] * (1 - u) + corr[f] * u
    cav = cav + corr
    sotto = np.array([0.0 if a_terra[k] else max(0.0, 0.004 - basso(k)) for k in range(n)])
    cav[:, 2] += liscia(np.max([np.roll(sotto, i) for i in range(-2, 3)], axis=0), 1.5) * ~a_terra
    # in volo la caviglia si liscia, e ci si arriva per gradi: un cambio secco si vede come scatto della gamba
    vicino = np.array([np.abs(np.where(a_terra)[0] - k).min() for k in range(n)])
    u = C.liscio(np.clip(vicino / 6.0, 0, 1))[:, None]
    cav = cav * (1 - u) + liscia(cav, 1.6) * u
    return cav, r, rp, a_terra


# ------------------------------------------------------------------ spada
class Arma:
    """La lama segue la mano destra dell'attore; il polso di Wren si piega solo quanto puo'."""

    def __init__(self, P, ob, scheda, n, avambracci):
        with open(PRESA) as f:
            presa = json.load(f)
        k = ob.data.get("scala_corpo", 1.0)
        self.limiti = scheda["polso_lama"]
        self.presa = {}
        for q in "LR":
            z, x = (np.array(presa[q][c]) for c in ("lungo", "filo"))
            # dal centro del manico sotto la mano al polso, negli assi di riposo
            centro = (np.array(presa[q]["centro"]) + z * (presa[q]["guardia"] - 0.054)) * k
            self.presa[q] = {"z": z, "x": x, "centro": centro - P.testa[f"DEF-hand.{q}"], "asse": C.MANI.asse[q]}
        self.sotto = 0.105 * k  # la sinistra sta sotto la destra, verso il pomo
        self.lame, self.angoli = np.zeros((n, 3)), np.zeros(n)
        self.frusta = curva(scheda["frusta"], n)
        # quanto le mani si spostano e la lama ruota perche' non attraversi il corpo: li riempie scansa()
        self.via, self.torce = np.zeros((n, 3)), np.zeros((n, 3))
        self.a_mano = None
        if scheda["lama"]:
            chiavi = np.array(scheda["lama"], float)
            v = chiavi[:, 1:] / np.linalg.norm(chiavi[:, 1:], axis=1)[:, None]
            v = PchipInterpolator(chiavi[:, 0], v)(np.clip(np.arange(n) / FPS, chiavi[0, 0], chiavi[-1, 0]))
            self.a_mano = liscia(v / np.linalg.norm(v, axis=1)[:, None], 1.0)
        self.guardia = scheda["guardia"]
        self.in_guardia = curva(self.guardia["peso"], n) if self.guardia else np.zeros(n)
        self.sinistro_fuori = np.zeros((n, 4))
        if scheda["gomito_sinistro"]:
            chiavi = np.array(scheda["gomito_sinistro"], float)
            self.sinistro_fuori = np.column_stack([curva(chiavi[:, [0, i]].tolist(), n) for i in (1, 2, 3, 4)])
        if scheda["mani"]:
            chiavi = np.array(scheda["mani"], float)
            self.posti = np.column_stack([curva(chiavi[:, [0, i]].tolist(), n) for i in (1, 2, 3)])
            self.in_guardia = curva(chiavi[:, [0, 4]].tolist(), n)
        elif self.guardia:
            self.posti = np.tile(np.array(self.guardia["mani"], float), (n, 1))
        self.staccata = np.zeros(n)
        self.sinistro = np.zeros((n, 2, 3))
        self.spinta, self.svolta = np.zeros((n, 3)), np.zeros((n, 3))
        self.filo, self.punte, self.avanti, self.giri = None, np.zeros((n, 3)), np.zeros((n, 3)), 0
        self.segue = scheda["filo_segue"]
        self.gomiti, self.gomiti_lisci = {q: np.zeros((n, 3)) for q in "RL"}, None
        self.piano = None
        if scheda["piano"]:
            self.ritardo, self.peso = (curva(scheda["piano"][x], n) for x in ("ritardo", "peso"))
            a, b = (avambracci[round(scheda["piano"][x] * FPS)] for x in ("da", "a"))
            self.piano = verso(np.cross(a, b))

    def orienta_filo(self):
        """Verso del filo, fotogramma per fotogramma: nel colpo guarda dove va la lama, da ferma segue l'avambraccio.

        L'avambraccio da solo non basta: all'impatto la lama lo supera, e la mano si ribalterebbe di 180 gradi.
        """
        moto = np.gradient(self.punte, axis=0) * FPS
        n, lama = len(moto), self.lame / np.linalg.norm(self.lame, axis=1)[:, None]
        forte = C.liscio((np.linalg.norm(moto, axis=1) - 5.0) / 7.0)
        x = np.cross(lama[0], [0.3, 0.1, 1.0])
        angoli, assi = np.zeros(n), np.zeros((n, 2, 3))
        for k in range(n):  # un riferimento che accompagna la lama senza girarle attorno
            x = verso(x - np.dot(x, lama[k]) * lama[k])
            y = np.cross(lama[k], x)
            assi[k] = x, y
            via, av = (w - np.dot(w, lama[k]) * lama[k] for w in (moto[k], self.avanti[k]))
            e = forte[k] * verso(via + 1e-9) + (1 - forte[k] + self.segue) * av
            angoli[k] = math.atan2(np.dot(e, y), np.dot(e, x))
        angoli = liscia(np.unwrap(angoli)[:, None], 2.5)[:, 0]
        self.filo = np.cos(angoli)[:, None] * assi[:, 0] + np.sin(angoli)[:, None] * assi[:, 1]

    def mano(self, q, lama, f):
        p = self.presa[q]
        return cornice(lama, f) @ cornice(p["z"], p["asse"]).T

    def braccio(self, P, q, k, u, f, polso_attore):
        a, b = (np.linalg.norm(P.coda[x] - P.testa[x]) for x in (f"DEF-upper_arm.{q}", f"DEF-forearm.{q}"))
        spalla = P.posto(f"DEF-upper_arm.{q}")
        if q == "R":
            # nella posa a T il manico stretto nel pugno guarda avanti
            lama = verso(polso_attore @ np.array([0, -1.0, 0])) if self.a_mano is None else verso(self.a_mano[k])
            if self.piano is not None and self.peso[k]:
                t = math.radians(self.ritardo[k])
                nel_piano = math.cos(t) * f - math.sin(t) * verso(np.cross(self.piano, f))
                lama = verso(lama * (1 - self.peso[k]) + nel_piano * self.peso[k])
            ang = math.degrees(math.acos(np.clip(np.dot(lama, f), -1, 1)))
            basso, alto = self.limiti
            meta, ampio = (basso + alto) / 2, (alto - basso) / 2
            ang -= self.frusta[k]
            nuovo = meta + ampio * math.tanh((ang - meta) / ampio)
            lato = verso(lama - np.dot(lama, f) * f)
            lama = math.cos(math.radians(nuovo)) * f + math.sin(math.radians(nuovo)) * lato
            self.angoli[k] = ang
            g = self.in_guardia[k]
            if g or self.gomiti_lisci is not None or np.any(self.via[k]) or np.any(self.torce[k]):
                polso = spalla + a * u + b * f
                verso_gomito = u * (1 - g)
                if g:
                    petto = P.d["DEF-spine.003"]
                    mezzo = (spalla + P.posto("DEF-upper_arm.L")) / 2
                    verso_gomito = verso_gomito + 1.5 * g * (petto @ np.array([-0.5, -0.1, -0.85]))
                    polso = polso * (1 - g) + g * (mezzo + petto @ self.posti[k])
                    if self.guardia:
                        lama = verso(lama * (1 - g) + g * (petto @ verso(np.array(self.guardia["lama"]))))
                lama = verso(C.da_vettore(self.torce[k]) @ lama)
                polso = polso + self.via[k]
                if self.gomiti_lisci is not None:
                    verso_gomito, polso = self.gomiti_lisci["R"][k], quasi_teso(spalla, polso, a + b)
                gomito, polso, _ = C.due_ossa(spalla, polso, a, b, verso_gomito, 0.995)
                u, f = verso(gomito - spalla), verso(polso - gomito)
            self.gomiti["R"][k] = verso(a * u / 2 - b * f / 2 + 1e-9)
            mano = self.mano(q, lama, f if self.filo is None else self.filo[k])
            self.manico = spalla + a * u + b * f + mano @ self.presa[q]["centro"]
            self.lama = lama
            self.lame[k], self.avanti[k], self.punte[k] = lama, f, self.manico + 0.75 * lama
            self.scontri(P, k)
            return u, f, mano
        # la sinistra raggiunge il manico: gomito dove lo tiene l'attore
        posto = self.manico - self.lama * self.sotto
        g = self.in_guardia[k]
        verso_gomito = u * (1 - g) + 1.5 * g * (P.d["DEF-spine.003"] @ np.array([0.5, -0.1, -0.85]))
        fuori = self.sinistro_fuori[k]
        verso_gomito = verso_gomito * (1 - fuori[3]) + fuori[3] * (P.d["DEF-spine.003"] @ fuori[:3])
        guidato = g or fuori[3]
        if self.gomiti_lisci is not None:
            verso_gomito, guidato = self.gomiti_lisci["L"][k], True
        for _ in range(6):
            mano = self.mano(q, self.lama, f)
            polso = posto - mano @ self.presa[q]["centro"]
            gomito, polso, _ = C.due_ossa(spalla, polso, a, b, verso_gomito if guidato else u, 0.995)
            u, f = verso(gomito - spalla), verso(polso - gomito)
        self.sinistro[k] = gomito, polso
        self.gomiti["L"][k] = verso(a * u / 2 - b * f / 2 + 1e-9)
        lontano = np.linalg.norm(posto - mano @ self.presa[q]["centro"] - spalla) - 0.985 * (a + b)
        self.staccata[k] = max(0.0, lontano)
        if lontano > 0:  # la sinistra non arriva al manico: le mani tornano verso di lei
            self.spinta[k] += verso(spalla - polso) * lontano
        return u, f, mano


    def scontri(self, P, k):
        """Dove spada e mani entrano nel corpo, e da che parte uscirne: a destra, se il dubbio e' alla pari."""
        testa, su = P.posto("DEF-head"), P.d["DEF-head"] @ (P.coda["DEF-head"] - P.testa["DEF-head"])
        spalle = [P.posto(f"DEF-upper_arm.{q}") for q in "RL"]
        collo, bacino = P.posto("DEF-neck"), P.posto("DEF-hips")
        destra = verso(spalle[0] - spalle[1])
        mezzo = (spalle[0] + spalle[1]) / 2
        corpo = [  # capsule: due estremi e raggio
            (testa + 0.42 * su, testa + 0.62 * su, 0.125), (collo, testa + 0.3 * su, 0.075),
            (mezzo + 0.75 * (spalle[0] - mezzo), mezzo + 0.75 * (spalle[1] - mezzo), 0.085), (mezzo, bacino, 0.125),
        ]
        peggio = 0.0
        self.spinta[k] = self.svolta[k] = 0
        for t in np.arange(-0.20, 0.80, 0.04):
            punto = self.manico + self.lama * t
            grosso = 0.045 if t < 0.05 else 0.02
            for a, b, raggio in corpo:
                u = np.clip(np.dot(punto - a, b - a) / np.dot(b - a, b - a), 0, 1)
                via = punto - (a + u * (b - a))
                via -= np.dot(via, self.lama) * self.lama
                dentro = raggio + grosso - np.linalg.norm(punto - (a + u * (b - a)))
                if dentro > peggio:
                    peggio = dentro
                    lato = destra - np.dot(destra, self.lama) * self.lama
                    esce = verso(via + 0.08 * lato)
                    self.spinta[k] = esce * dentro * (0.8 if t < 0.25 else 0.35)
                    self.svolta[k] = np.cross(self.lama, esce) * dentro / max(t, 0.3) * (0.3 if t < 0.1 else 0.8)
        # l'avambraccio sinistro passa davanti al viso, non dentro: si allontanano le mani
        gomito, polso = self.sinistro[k]
        peggio = 0.0
        for t in np.linspace(0.3, 1.0, 8) if np.any(polso) else ():
            punto = gomito + t * (polso - gomito)
            for a, b, raggio in corpo[:2]:
                u = np.clip(np.dot(punto - a, b - a) / np.dot(b - a, b - a), 0, 1)
                via = punto - (a + u * (b - a))
                dentro = raggio + 0.04 - np.linalg.norm(via)
                if dentro > peggio:
                    peggio, esce = dentro, verso(via)
        if peggio:
            self.spinta[k] += esce * peggio

    def scansa(self):
        """Un passo della correzione, liscio nel tempo. Restituisce quanto manca, in metri."""
        self.via += liscia(self.spinta, 2.0) * 1.2
        self.torce += liscia(self.svolta, 2.0) * 1.2
        if self.a_mano is not None and self.giri < 4:  # il limite del polso piega la lama di colpo: si riliscia
            v = liscia(self.lame, 1.3)
            self.a_mano = v / np.linalg.norm(v, axis=1)[:, None]
        self.giri += 1
        if self.a_mano is not None and self.giri == 2:  # a braccio quasi teso il gomito non ha un verso stabile
            self.gomiti_lisci = {q: liscia(self.gomiti[q], s) for q, s in (("R", 4.0), ("L", 2.5))}
        if self.giri > 2 and self.a_mano is not None:
            self.orienta_filo()
        return float(np.linalg.norm(self.spinta, axis=1).max())


# ------------------------------------------------------------------ posa
def anima(ob, scheda, regole_corpo=None, arma=None, scosta=None):
    P = C.Posa(ob)
    a = np.linalg.norm(P.coda["DEF-thigh.L"] - P.testa["DEF-thigh.L"])
    b = np.linalg.norm(P.coda["DEF-shin.L"] - P.testa["DEF-shin.L"])
    scheda = scheda | {"bacino_riposo": P.testa["DEF-hips"][:2]}
    j, pos, pos0, d, terra = leggi(scheda, a + b)
    n = len(pos)
    forma = C.forma_scarpone(ob)
    tratti = {q: appoggi(pos[:, j[s + "ToeBase"]], pos[:, j[s + "Foot"]], terra, scheda, q)
              for q, s in (("L", "Left"), ("R", "Right"))}
    if arma is None:
        print("fotogrammi", n, "appoggi", tratti)
    piedi = {q: piede(q, pos, pos0, d, j, terra, forma[q], scheda, tratti[q]) for q in "LR"}
    # bacino: spostamento dalla posa neutra; a gambe dritte Wren sta alla sua altezza
    bac0 = P.testa["DEF-hips"]
    sposta = pos[:, 0] - pos0[0]
    sposta[:, 2] += scheda["alza_bacino"]
    volo = ~(piedi["L"][3] | piedi["R"][3])
    if regole_corpo is not None:  # il piede in aria segue il corpo, quello a terra resta dov'e'
        sposta[:, 2] += regole_corpo
        for q in "LR":
            fermi = np.where(piedi[q][3])[0]
            lontano = np.array([np.min(np.abs(fermi - k)) if len(fermi) else n for k in range(n)])
            piedi[q][0][:, 2] += regole_corpo * C.liscio(lontano / 8.0)
    # la gamba d'appoggio deve arrivare: il bacino scende quanto serve, senza scatti
    manca = np.zeros(n)
    for k in range(n):
        for q in "LR":
            anca = bac0 + sposta[k] + d[k, 0] @ (P.testa[f"DEF-thigh.{q}"] - bac0)
            v = piedi[q][0][k] - anca
            massimo = scheda["distesa"] * (a + b)
            oriz = math.hypot(v[0], v[1])
            if piedi[q][3][k] and oriz < massimo:
                manca[k] = max(manca[k], math.sqrt(massimo**2 - oriz**2) * -1 - v[2])
    giu = liscia(np.max([np.roll(manca, i) for i in range(-3, 4)], axis=0), 3.0)
    sposta[:, 2] -= giu
    # la posa neutra puo' avere le braccia a T: di quanto sono alzate rispetto ai fianchi
    da_fianco = {}
    for q, src in (("L", "Left"), ("R", "Right")):
        su = Vector(verso(pos0[j[src + "ForeArm"]] - pos0[j[src + "Arm"]]))
        da_fianco[q] = np.array(Vector((0, 0, -1)).rotation_difference(su).to_matrix())
    taglio = curva(scheda["taglio"], n)
    avambracci = np.array([  # gia' nel piano del colpo: serve a sapere dove passa la lama
        d[k, j["Spine1"]] @ C.giro("Y", taglio[k]) @ d[k, j["Spine1"]].T
        @ verso(pos[k, j["RightHand"]] - pos[k, j["RightForeArm"]]) for k in range(n)])
    if arma is None and scheda["impugna"]:
        arma = Arma(P, ob, scheda, n, avambracci)
    inclina = curva(scheda["inclina"], n)
    raccogli = {q: curva(scheda["raccogli"].get(q), n) for q in "LR"}
    raccolta = np.zeros((n, 2))
    if scheda["raccogli_testa"]:
        chiavi = np.array(scheda["raccogli_testa"], float)
        raccolta = np.column_stack([curva(chiavi[:, [0, i]].tolist(), n) for i in (1, 2)])
    torci = {x: curva(scheda["torci"].get(x), n) for x in ("bacino", "petto", "testa")}
    ginocchia = {q: verso_ginocchio(pos, d, j, src, s, piedi[q][1], scheda["ginocchio_sul_piede"])
                 for q, src, s in (("L", "Left", 1), ("R", "Right", -1))}
    pose, prima, polsi = [], {}, {"L": [], "R": []}
    for k in range(n):
        P.inizia(sposta[k])
        rb, rs, rt = d[k, 0], d[k, j["Spine1"]], d[k, j["Head"]]
        if inclina[k]:  # il busto si piega dal bacino, la testa compensa per meta'
            rb, rs, rt = (C.giro("X", inclina[k] * u) @ r for u, r in ((0.35, rb), (1.0, rs), (0.5, rt)))
        if raccolta[k].any():
            rt = rs @ C.giro("X", raccolta[k, 0]) @ C.giro("Y", raccolta[k, 1]) @ rs.T @ rt
        gira = C.giro("Z", torci["petto"][k])
        rb, rs, rt = C.giro("Z", torci["bacino"][k]) @ rb, gira @ rs, C.giro("Z", torci["testa"][k]) @ rt
        P.metti("DEF-hips", rb)
        qb, qs, qt = (Matrix(x).to_quaternion() for x in (rb, rs, rt))
        for nome, u in (("DEF-spine.001", 0.3), ("DEF-spine.002", 0.65), ("DEF-spine.003", 1.0)):
            P.metti(nome, np.array(qb.slerp(qs, u).to_matrix()))
        qt = qs.slerp(qt, scheda["testa"])
        P.metti("DEF-neck", np.array(qs.slerp(qt, 0.5).to_matrix()))
        P.metti("DEF-head", np.array(qt.to_matrix()))
        for q, src in (("R", "Right"), ("L", "Left")):  # prima la destra: decide dove sta la spada
            s = 1 if q == "L" else -1
            # clavicola, rispetto al petto e alla posa neutra
            z0 = verso(pos0[j[src + "Arm"]] - pos0[j["Neck"]])
            z1 = verso(rs.T @ gira @ (pos[k, j[src + "Arm"]] - pos[k, j["Neck"]]))
            z = Quaternion().slerp(Vector(z0).rotation_difference(Vector(z1)), scheda["clavicola"])
            P.metti(f"DEF-shoulder.{q}", rs @ np.array(z.to_matrix()))
            apri = rs @ C.giro("Y", -s * scheda["apri_braccia"]) @ rs.T @ gira
            polso_attore = gira @ d[k, j[src + "Hand"]]
            if q in scheda["impugna"] and taglio[k]:
                piano = rs @ C.giro("Y", taglio[k]) @ rs.T
                apri, polso_attore = piano @ apri, piano @ polso_attore
            u = verso(apri @ (pos[k, j[src + "ForeArm"]] - pos[k, j[src + "Arm"]]))
            f = verso(apri @ (pos[k, j[src + "Hand"]] - pos[k, j[src + "ForeArm"]]))
            if raccogli[q][k]:
                u = verso(u + raccogli[q][k] * (rs @ verso(np.array([s * 0.25, -0.6, -0.76])) - u))
                f = verso(f + raccogli[q][k] * (rs @ verso(np.array([-s * 0.5, -0.8, 0.1])) - f))
            if scosta and q not in scheda["impugna"]:
                via = C.da_vettore(scosta[q][k])
                apri = via @ apri
                u, f = via @ u, via @ f
            alto = apri @ d[k, j[src + "Arm"]] @ da_fianco[q]
            palmo = gira @ d[k, j[src + "ForeArm"]] @ da_fianco[q] @ np.array([-s * 0.98, 0.17, 0.0])
            if q in scheda["impugna"]:
                u, f, mano = arma.braccio(P, q, k, u, f, polso_attore)
            else:
                mano = C.MANI.orienta(q, f, palmo, scheda["polso_pende"])
            # piano del gomito: dalle due ossa; quasi teso, dalla rotazione del braccio dell'attore
            norma = verso(np.cross(u, f) + 0.3 * (alto @ np.array([-1.0, 0, 0])))
            norma = verso(norma - np.dot(norma, u) * u)
            u0 = P.coda[f"DEF-upper_arm.{q}"] - P.testa[f"DEF-upper_arm.{q}"]
            f0 = P.coda[f"DEF-forearm.{q}"] - P.testa[f"DEF-forearm.{q}"]
            n0 = np.cross(u0, f0)
            P.metti(f"DEF-upper_arm.{q}", cornice(u, norma) @ cornice(u0, n0).T)
            av = cornice(f, norma) @ cornice(f0, n0).T
            # il giro non salta da +180 a -180, e il polso si ferma dove si ferma quello vero
            tw = giro_su_osso(av, mano, f0)
            tw += 360 * round((prima.get(q, tw) - tw) / 360)
            prima[q] = tw
            polsi[q].append(tw)
            if q not in scheda["impugna"]:
                fermo = 95.0 * math.tanh(tw / 95.0)
                mano, tw = ruota_su(mano, f, fermo - tw), fermo
            # il resto lo fanno le ossa di torsione, che oltre mezzo giro si ribalterebbero
            quota_giro = max(0.4, 1 - 150 / max(abs(tw), 1))
            P.metti(f"DEF-forearm.{q}", ruota_su(av, f, tw * quota_giro))
            P.metti(f"DEF-hand.{q}", mano)
            # gamba
            cav, rf, rp, _ = piedi[q]
            anca = P.posto(f"DEF-thigh.{q}")
            gin = ginocchia[q][k]
            g, caviglia, _ = C.due_ossa(anca, cav[k], a, b, gin, scheda["distesa"])
            asse_g = np.cross(verso(g - anca), verso(gin))
            t0 = P.coda[f"DEF-thigh.{q}"] - P.testa[f"DEF-thigh.{q}"]
            h0 = P.coda[f"DEF-shin.{q}"] - P.testa[f"DEF-shin.{q}"]
            lat = np.cross(t0, np.array([0.05 * s, -1, 0]))
            P.metti(f"DEF-thigh.{q}", cornice(g - anca, asse_g) @ cornice(t0, lat).T)
            P.metti(f"DEF-shin.{q}", cornice(caviglia - g, asse_g) @ cornice(h0, lat).T)
            P.metti(f"DEF-foot.{q}", rf[k])
            P.metti(f"DEF-toe.{q}", rp[k])
        pose.append((dict(P.d), dict(P.p), sposta[k].copy()))
    return P, pose, {"n": n, "volo": volo, "piedi": piedi, "arma": arma, "polsi": polsi}


def verso_ginocchio(pos, d, j, src, s, r_piede, sul_piede):
    """Dove guarda il ginocchio, fotogramma per fotogramma.

    A gamba piegata lo dicono le tre articolazioni dell'attore. A gamba tesa quella misura e' rumore, e il ginocchio
    potrebbe girarsi di scatto: li' comanda la punta del piede, e il passaggio e' graduale. Alcune catture (79_01) hanno
    il ginocchio che piega all'indietro per come sono state convertite: quella parte si ignora.
    """
    gi = pos[:, j[src + "Leg"]] - pos[:, j[src + "UpLeg"]]
    ca = pos[:, j[src + "Foot"]] - pos[:, j[src + "UpLeg"]]
    ca = ca / np.linalg.norm(ca, axis=1)[:, None]
    fuori = gi - (gi * ca).sum(1)[:, None] * ca
    coscia = np.array([r @ np.array([0.10 * s, -1, 0]) for r in d[:, j[src + "UpLeg"]]])
    punta = np.array([r @ np.array([0.0, -1, 0]) for r in r_piede])
    sicuro = C.liscio(((fuori * coscia).sum(1) - 0.02) / 0.07)[:, None]
    guida = coscia * (1 - sul_piede) + punta * sul_piede
    return liscia(sicuro * fuori / 0.1 + 0.5 * guida, 2.0)


def quota_minima(ob, n):
    """Quota del punto piu' basso di Wren a ogni fotogramma, misurata sulla maglia vera (senza capelli e pendenti)."""
    sc = bpy.context.scene
    leggeri = ("capelli", "pendente")  # si piegano sotto il peso: non reggono il corpo
    maglie = [o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_l2")
              and not any(x in o.name for x in leggeri)]
    quota = np.full(n, np.inf)
    for f in range(n):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for o in maglie:
            m = o.evaluated_get(dg).to_mesh()
            co = np.empty(len(m.vertices) * 3)
            m.vertices.foreach_get("co", co)
            quota[f] = min(quota[f], np.percentile(co[2::3], 0.3))
    return quota


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
    percorso, rig, uscita = sys.argv[1:4]
    with open(percorso) as f:
        scheda = PREDEFINITI | json.load(f)
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    P, pose, info = anima(ob, scheda)
    if scheda["impugna"]:  # la spada non attraversa testa, collo e busto
        for _ in range(24):
            manca = info["arma"].scansa()
            P, pose, info = anima(ob, scheda, None, info["arma"])
        print("giro dell'avambraccio, gradi:", {q: [round(f(v)) for f in (min, max)] for q, v in info["polsi"].items()})
        print("spada nel corpo, mm:", round(1000 * manca), "spostamento massimo delle mani, mm:",
              round(1000 * np.linalg.norm(info["arma"].via, axis=1).max()), "mano sinistra lontana dal manico, mm:",
              round(1000 * info["arma"].staccata.max()))
    c = {"n": info["n"], "ciclo": False, "chiude_dita": scheda["chiude_dita"], "lembi": scheda["lembi"], "impugna": scheda["impugna"]}
    azione = C.scrivi(ob, c, P, pose, scheda["nome"])
    scosta = {q: np.zeros((info["n"], 3)) for q in "LR"}
    if scheda["impugna"] != "RL":  # le braccia libere sfiorano i vestiti senza entrarci
        corpo = tocca_corpo.Corpo()
        for _ in range(6):
            spinte, peggio = corpo.spinte(info["n"], False)
            print("mani e avambracci nel corpo, mm:", round(1000 * peggio))
            if peggio < 0.005:
                break
            scosta = {q: scosta[q] + spinte[q] for q in "LR"}
            P, pose, info = anima(ob, scheda, None, info["arma"], scosta)
            bpy.data.actions.remove(azione)
            azione = C.scrivi(ob, c, P, pose, scheda["nome"])
    if scheda["corpo_a_terra"]:  # chi rotola tocca sempre: si misura la maglia vera e si sposta il bacino
        alza = np.zeros(info["n"])
        for giro in range(6):
            quota = quota_minima(ob, info["n"])
            print("punto piu' basso, mm: da", round(1000 * quota.min()), "a", round(1000 * quota.max()),
                  "al fotogramma", int(quota.argmax()))
            if quota.min() > -0.004 and quota.max() < 0.012:
                break
            larga = np.pad(0.003 - quota, 1, mode="edge")
            alza += liscia(np.max([larga[i:i + info["n"]] for i in range(3)], axis=0), 1.2)
            P, pose, info = anima(ob, scheda, alza, None, scosta)
            bpy.data.actions.remove(azione)
            azione = C.scrivi(ob, c, P, pose, scheda["nome"])
    azione["velocita"] = 0.0
    for nome, secondo in scheda["fasi"].items():
        azione.pose_markers.new(nome).frame = round(secondo * FPS)
    in_aria = np.where(info["volo"])[0]
    if len(in_aria):
        print("in aria", in_aria[0], "-", in_aria[-1])
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)
