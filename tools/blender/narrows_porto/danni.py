"""Pochi danni nel porto, ognuno con un motivo: dati e aggancio a `pezzi_veri.blocco`.

Fuori dalle zone qui sotto ogni pietra esce identica a prima (il caso delle schegge è separato da quello dei muri).
Le pietre tolte non sono copie: sono quelle uscite dal muro, posate ai suoi piedi. Cambia solo ciò che si vede:
le collisioni vengono dal porto in grigio, quindi nessun passaggio si apre o si chiude.
"""

import math
import os
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1] / "bordi_vissuti"))
import crepe
from rompi import scheggia

# assi di Blender del porto: x a est, y verso la rupe, z in alto.
BANCHINA = 3.5
# Gli spigoli rotti: (x, y dello spigolo, verso in cui guarda, morsi (quota, mezza altezza, fondo),
# piano su cui cadono i pezzi, perché).
# Lo spigolo perde pietra davvero, malta compresa, e quello che manca sta a pezzi ai suoi piedi.
MORSI_GRANDI = ((3.62, 0.34, 0.17), (4.62, 0.42, 0.25), (5.45, 0.16, 0.10))
ROTTURE = [
    (26.98, 9.89, (-1, -1), ((3.95, 0.30, 0.16), (4.72, 0.36, 0.21)), BANCHINA, "porta del porto: i mozzi dei carri battono sullo stipite"),
    (33.67, 9.99, (-1, -1), MORSI_GRANDI, BANCHINA, "rimessa: le barche tirate dentro urtano il pilastro"),
    (34.33, 9.99, (1, -1), ((3.70, 0.30, 0.14), (4.35, 0.34, 0.20)), BANCHINA, "rimessa: le barche tirate dentro urtano il pilastro"),
    (39.00, 9.99, (1, -1), ((3.62, 0.34, 0.24), (4.00, 0.34, 0.26), (5.38, 0.48, 0.36)), BANCHINA, "rimessa: lo spigolo verso il mare, sale, gelo e onde"),  # in mezzo resta sano: lì è murato l'anello
    # l'arrivo della scala in terrazza e l'angolo della Casa 3, dove Wren passa rasente
    (26.96, 23.08, (-1, 1), ((10.80, 0.30, 0.20), (11.45, 0.42, 0.32)), 10.50, "scala: l'arrivo in terrazza, carichi urtati all'uscita"),
    (26.47, 25.53, (1, -1), ((10.92, 0.42, 0.30), (11.98, 0.38, 0.26)), 10.50, "casa 3: l'angolo sul passaggio delle reti"),
]
# (centro, raggi, dove finisce (x, y, z del piano), giro in radianti, perché)
TOLTE = [
    ((8.61, 25.65, 10.90), (0.08, 0.15, 0.08), (8.40, 25.30, 10.50), 0.35, "casa 1: il piede del muro ha ceduto"),
    ((9.05, 25.65, 10.90), (0.08, 0.15, 0.08), (9.20, 25.22, 10.50), -0.50, "casa 1: il piede del muro ha ceduto"),
]
# (linee (x, z) sul muro rivolto a -y, y del filo del muro, perché)
CREPE = [
    # sale dal crollo al piede fino in cima, per le fughe tra le pietre; spacca solo architrave e davanzale
    ([[(9.04, 13.76), (9.045, 13.45), (8.995, 13.43), (8.99, 13.17), (9.015, 13.16), (9.015, 12.91), (9.12, 12.90),
       (9.125, 12.71), (8.91, 12.70), (8.91, 12.55), (8.97, 12.38), (8.98, 12.30)],
      [(8.93, 11.80), (8.87, 11.62), (8.835, 11.60), (8.835, 11.47), (8.825, 11.45), (8.825, 11.26), (8.975, 11.255),
       (8.98, 11.03), (8.875, 11.02), (8.87, 10.90)]],
     25.55, "casa 1: l'angolo a ponente si è assestato"),
]


def _frastaglia(linea, seme):
    """La linea a passi di pochi centimetri, ognuno un poco fuori posto: una rottura non è mai dritta."""
    caso = np.random.default_rng(seme)
    fuori = [linea[0]]
    for a, b in pairwise(np.array(linea, float)):
        n = max(1, int(np.linalg.norm(b - a) / 0.045))
        for k in range(1, n):
            fuori.append(tuple(a + (b - a) * k / n + caso.uniform(-0.013, 0.013, 2)))
        fuori.append(tuple(b))
    return fuori


CREPE = [([_frastaglia(linea, 11 + i) for i, linea in enumerate(linee)], faccia, perche) for linee, faccia, perche in CREPE]
_distanza_dritta = crepe.distanza


def _larghezza(z):
    """Larga dove nasce, al piede, un capello in cima; e lungo la strada si stringe e si allarga."""
    resta = np.clip((13.78 - z) / (13.78 - 10.9), 0, 1)
    onda = np.clip(0.95 + 0.45 * np.sin(z * 9.3) * np.sin(z * 3.7 + 1) + 0.3 * np.sin(z * 31 + 2), 0.35, 1.6)
    return 0.003 + 0.034 * resta ** 1.25 * onda


def distanza(linee, x, z):
    d, lato, _, via = _distanza_dritta(linee, x, z)
    return d, lato, _larghezza(z), via


crepe.distanza = distanza  # la usa anche `spacca`


def _fondo_crepa(can, materiale, linee, y):
    """Il buio nelle fughe aperte: una striscia scura a filo della malta, larga quanto la crepa in quel punto."""
    for linea in linee:
        p = np.array(linea, float)
        for a, b in pairwise(p):
            n = np.array((-(b - a)[1], (b - a)[0])) / max(np.linalg.norm(b - a), 1e-6)
            la, lb = _larghezza(np.array((a[1], b[1]))) * 0.55
            q = np.array([(c[0], y, c[1]) for c in (a - n * la, b - n * lb, b + n * lb, a + n * la)])
            if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0:  # deve guardare a -y
                q = q[::-1]
            can.aggiungi(materiale, q, [[0, 1, 2, 3]], q[None][:, :, [0, 2]], (0.09, 0.075, 0.06), False)


def _sbecca(parte, linee, faccia):
    """I labbri scheggiati: i punti sul filo della crepa rientrano, chi più chi meno."""
    p, f, u, c, liscio = parte
    d, _, largo, _ = distanza(linee, p[:, 0], p[:, 2])
    vicino = np.clip(1 - (d - largo / 2) / 0.035, 0, 1) * (p[:, 1] < faccia + 0.06)
    rotto = np.abs(np.sin(p[:, 0] * 97 + p[:, 2] * 41) * np.sin(p[:, 2] * 63 + 2))
    p = p.copy()
    p[:, 1] += 0.022 * vicino * rotto
    return p, f, u, c * (1 - 0.3 * vicino)[:, None], liscio

CONTA = {}
# per chi conta i punti che passano da una posa (`muro_bucato`): SONDA = chiamata di prova, INTERA = pietra che si vedrà da ogni lato
SONDA = False
INTERA = False


def _sonda(porta, punti):
    global SONDA
    SONDA = True
    try:
        return porta(punti)
    finally:
        SONDA = False


def _dentro(w, centro, raggi):
    return bool(np.all(np.abs((w - centro) / raggi) < 1))


def _detriti(blocco, can, x, y, piano, quanti, seme):
    """Scaglie ai piedi di dove la pietra si è rotta: poche, piccole, rasenti al muro."""
    caso = np.random.default_rng(seme)
    for _ in range(quanti):
        s = caso.uniform(0.035, 0.11)
        dove = np.array((x + caso.uniform(-0.28, 0.28), y - caso.uniform(0.0, 0.22), piano - 0.004))
        blocco(can, "pietra", (s, s * caso.uniform(0.6, 1.3), s * caso.uniform(0.4, 0.7)), dove, s * 0.2, 0.07, 0.004, 0.007,
               np.array((0.60, 0.56, 0.49)) * caso.uniform(0.8, 1.1))


def avvolgi(blocco):
    def rovinato(can, materiale, misure, posa, tondo=0.02, passo=0.16, *altri, **kw):
        if materiale != "pietra" or os.environ.get("SENZA_DANNI"):
            return blocco(can, materiale, misure, posa, tondo, passo, *altri, **kw)
        m = np.asarray(misure, float)
        if callable(posa):
            porta = posa
        else:
            origine = np.asarray(posa, float)
            porta = lambda p: p + origine
        w = _sonda(porta, m[None] / 2)[0]
        tolta = next((t for t in TOLTE if _dentro(w, np.array(t[0]), np.array(t[1]))), None)
        linee, faccia = [], 0.0
        for c_linee, c_faccia, _ in CREPE:
            punti = _sonda(porta, np.stack(np.meshgrid(*[np.linspace(0, v, 9) for v in m], indexing="ij"), -1).reshape(-1, 3))
            davanti = punti[:, 1] < c_faccia + 0.09
            if abs(w[1] - c_faccia) < 0.5 and davanti.any() and (distanza(c_linee, punti[davanti, 0], punti[davanti, 2])[0] < 0.07).any():
                linee, faccia = c_linee, c_faccia
        if not (tolta or linee):
            return blocco(can, materiale, misure, posa, tondo, passo, *altri, **kw)
        global INTERA
        INTERA = bool(tolta)
        try:
            blocco(can, materiale, misure, porta, tondo, min(passo, 0.03) if linee else min(passo, 0.11), *altri, **kw)
        finally:
            INTERA = False
        if linee and not tolta:
            can.parti[materiale][-1], fianchi = crepe.spacca(linee, can.parti[materiale][-1], faccia)
            can.parti[materiale][-1] = _sbecca(can.parti[materiale][-1], linee, faccia)
            if not CONTA.get("crepa"):
                _fondo_crepa(can, materiale, linee, faccia + 0.028)
            if fianchi:
                can.parti[materiale].append(fianchi)
            CONTA["crepa"] = CONTA.get("crepa", 0) + 1
        if tolta:
            _, _, posto, giro, perche = tolta
            p, f_, u, c, liscio = can.parti[materiale].pop()
            co, se = math.cos(giro), math.sin(giro)
            q = (p - p.mean(0)) @ np.array([(co, se, 0), (-se, co, 0), (0, 0, 1)])
            q += np.array(posto, float) - (0, 0, q[:, 2].min() - 0.005)
            can.parti[materiale].append((q, f_, u, c, liscio))
            # il vuoto che resta: la malta in fondo al buco, scura
            y = m[1] * 0.2
            buio = _sonda(porta, np.array([(0, y, 0), (m[0], y, 0), (m[0], y, m[2]), (0, y, m[2])], float))
            can.aggiungi(materiale, buio, [[0, 1, 2, 3]], buio[None][:, :, [0, 2]], (0.10, 0.085, 0.065), False)
            caso = np.random.default_rng(int(abs(w @ (31.0, 57.0, 91.0))))
            for _ in range(6):  # il riempimento del muro, che dal vuoto si vede
                lato = caso.uniform(0.07, 0.15)
                q = np.array((caso.uniform(0, max(m[0] - lato, 0.01)), y - 0.012, caso.uniform(0, max(m[2] - lato * 0.8, 0.01))))
                SASSO = lambda p, q=q: _sonda(porta, p + q)
                blocco(can, materiale, (lato, 0.06, lato * 0.8), SASSO, 0.025, 0.07, 0.006, 0.012, np.array((0.34, 0.30, 0.24)) * caso.uniform(0.7, 1.1))
            _detriti(blocco, can, posto[0], posto[1] + 0.15, posto[2], 5, int(abs(w @ (3.0, 5.0, 7.0))))
            CONTA[perche] = CONTA.get(perche, 0) + 1
        return None

    return rovinato


# ---------------------------------------------------------------- gli spigoli rotti

_FATTI = set()


def _grana(p):
    """Rumore legato al posto: due punti coincidenti si muovono uguali, e la pietra non si apre."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    return (0.55 * np.sin(x * 17 + z * 9) * np.sin(z * 13 - y * 11) + 0.3 * np.sin(z * 31 + x * 7 + 1) * np.sin(y * 29 + 2)
            + 0.15 * np.sin((x + y) * 67) * np.sin(z * 59))


def _fitti(parte, vicini, passo=0.065):
    """Infittisce solo le facce dove si rompe: senza punti in mezzo non c'è sagoma da cambiare."""
    p, f, u, c, liscio = parte
    if f.shape[1] != 4:
        return parte
    nuovi_p, nuove_f, nuove_u, nuovi_c, base = [p], [f[~vicini]], [u[~vicini]], [c], len(p)
    for faccia, uv in zip(f[vicini], u[vicini]):
        q, k = p[faccia], c[faccia]
        na = max(1, int(np.ceil(max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3])) / passo)))
        nb = max(1, int(np.ceil(max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])) / passo)))
        a, b = np.meshgrid(np.linspace(0, 1, na + 1), np.linspace(0, 1, nb + 1), indexing="ij")
        pesi = np.stack([(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b], -1)
        griglia = base + np.arange((na + 1) * (nb + 1)).reshape(na + 1, nb + 1)
        angoli = np.stack([griglia[:-1, :-1], griglia[1:, :-1], griglia[1:, 1:], griglia[:-1, 1:]], -1).reshape(-1, 4)
        uvg = (pesi @ uv).reshape(-1, 2)
        nuovi_p.append((pesi @ q).reshape(-1, 3))
        nuovi_c.append((pesi @ k).reshape(-1, 3))
        nuove_f.append(angoli)
        nuove_u.append(uvg[angoli - base])
        base += (na + 1) * (nb + 1)
    return (np.concatenate(nuovi_p), np.concatenate(nuove_f), np.concatenate(nuove_u), np.concatenate(nuovi_c), liscio)


def _oltre(p, x, y, verso, morsi):
    """Di quanto ogni punto sporge oltre la frattura (negativo: resta dov'è)."""
    n = np.array((*verso, 0.0)) / np.linalg.norm(verso)
    grana = _grana(p)
    taglio = np.full(len(p), -9.0)
    for quota, mezza, fondo in morsi:
        forma = np.clip(1 - ((p[:, 2] - quota - 0.05 * grana) / mezza) ** 2, 0, 1) ** 0.6
        entra = fondo * forma * (1 + 0.45 * grana) - 0.06 * (1 - forma)
        taglio = np.maximum(taglio, np.where(forma > 0, entra, -9.0))
    vicino = np.hypot(p[:, 0] - x, p[:, 1] - y) < 0.75
    return np.where(vicino & (taglio > 0), (p - (x, y, 0)) @ n + taglio, -9.0), n


def _mordi(parte, x, y, verso, morsi, piano):
    """Taglia lo spigolo: i punti oltre la frattura rientrano fin quasi sulla frattura. Le facce rotte restano a spigolo vivo.

    Ne resta un quinto di rilievo: schiacciarli tutti sullo stesso piano farebbe combaciare davanti e dietro delle pietre.
    """
    p, f, u, c, liscio = parte
    if not len(f):
        return [parte]
    # si infittisce solo dove la frattura passa davvero: un campione 5×5 di ogni faccia
    t = np.linspace(0, 1, 5)
    a, b = (v.ravel() for v in np.meshgrid(t, t))
    pesi = np.stack([(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b], 1)
    if f.shape[1] == 4:
        campioni = (pesi @ p[f]).reshape(-1, 3)
        tocca = (_oltre(campioni, x, y, verso, morsi)[0] > -0.01).reshape(len(f), -1).any(1)
        if not tocca.any():
            return [parte]
        p, f, u, c, liscio = _fitti(parte, tocca)
    oltre, n = _oltre(p, x, y, verso, morsi)
    oltre = np.clip(oltre, 0, None)
    nuovo = piano != BANCHINA
    if nuovo:  # il suolo e i gradini su cui si cammina non si toccano
        oltre[p[:, 2] < piano + 0.03] = 0
    if not (oltre > 0).any():
        return [parte]
    # la malta (le parti a spigolo vivo) sta un dito più dentro: se no, schiacciata contro le pietre, le buca
    dietro = 0.0 if liscio else 0.035 * np.clip(oltre / 0.05, 0, 1)
    p = p - (0.82 * oltre + dietro)[:, None] * n
    rotti = np.clip(oltre / 0.04, 0, 1)[:, None]
    if nuovo:  # qui i muri sono scuri di muschio e malta: senza pietra chiara la rottura sembra una macchia
        c = c + rotti * (np.maximum(c, 0.85) - c)
    c = c * (1 - rotti + rotti * np.array((0.92, 0.85, 0.74)))  # il cuore della pietra, fresco, e la terra della malta
    vive = (oltre[f] > 0.02).all(1)
    # sulla frattura la trama si rimette di piatto: trascinata coi punti si stirerebbe
    piatta = np.stack([p @ (-n[1], n[0], 0.0), p[:, 2]], 1) / 1.5
    return [(p, f[~vive], u[~vive], c, liscio), (p, f[vive], piatta[f[vive]], c, False)]


# di solito i pezzi restano davanti allo spigolo; dove lì si passa, si dice dove stanno (x, y): contro il muro, non sulla soglia
DA_PARTE = {"scala: l'arrivo in terrazza, carichi urtati all'uscita": (27.28, 23.24)}


def _caduti(blocco, can, x, y, verso, piano, quanti, seme, fuori_passo=None):
    """I pezzi dello spigolo ai suoi piedi: qualche blocco spezzato e le sue schegge."""
    caso = np.random.default_rng(seme)
    n = np.array(verso, float) / np.linalg.norm(verso)
    fianco = np.array((-n[1], n[0]))
    for i in range(quanti):
        lato = caso.uniform(0.20, 0.34) if i < 2 else caso.uniform(0.07, 0.13)
        m = np.array((lato, lato * caso.uniform(0.7, 1.0), lato * caso.uniform(0.5, 0.75)))
        giro = caso.uniform(-1.2, 1.2)
        posto = np.array((x, y)) + n * caso.uniform(0.02, 0.30) + fianco * caso.uniform(-0.32, 0.32)
        if fuori_passo:
            posto = np.array(fuori_passo) + caso.uniform(-1, 1, 2) * (0.12, 0.07)
        giri = np.array(((math.cos(giro), math.sin(giro), 0), (-math.sin(giro), math.cos(giro), 0), (0, 0, 1)))
        s = int(caso.integers(1 << 31))

        def posa(p, m=m, giri=giri, posto=posto, s=s):
            q = scheggia(p, m, np.random.default_rng(s), 1.0, profonda=0.09, lunga=0.2)
            return (q - m * (0.5, 0.5, 0)) @ giri + (*posto, piano - 0.005)

        blocco(can, "pietra", tuple(m), posa, 0.012, 0.08, 0.006, 0.012, np.array((0.78, 0.72, 0.62)) * caso.uniform(0.85, 1.05))


def avvolgi_finisci(finisci, blocco):
    def rotto(can, nome, *altri, **kw):
        if os.environ.get("SENZA_DANNI") or nome.startswith(("Lontano", "Ombra")) or not can.parti.get("pietra"):
            return finisci(can, nome, *altri, **kw)
        for i, (x, y, verso, morsi, piano, perche) in enumerate(ROTTURE):
            parti, toccato = [], False
            for parte in can.parti["pietra"]:
                nuove = _mordi(parte, x, y, verso, morsi, piano)
                toccato |= nuove[0] is not parte
                parti += nuove
            can.parti["pietra"] = parti
            if toccato:
                CONTA[perche] = CONTA.get(perche, 0) + 1
                if i not in _FATTI:
                    _FATTI.add(i)
                    _caduti(blocco, can, x, y, verso, piano, 7 if piano == BANCHINA else 5, 41 + i, DA_PARTE.get(perche))
        return finisci(can, nome, *altri, **kw)

    return rotto
