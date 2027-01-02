"""Le fondazioni dei parapetti che stanno fuori dal filo della rupe: un corso di conci e, sotto, roccia che sale a reggerlo.

    python3 fondazioni.py CARTELLA     (dopo cuori.py; CARTELLA come per passaggi.py)

Dove la rupe rientra sotto un parapetto, o il terreno scende, il muro restava per aria. Lungo ogni faccia si guarda com'e' la roccia sotto:

- terra o roccia entro TERRA metri sotto il muro: corsi di conci fino a entrarci dentro;
- solo la parete che rientra: un corso di fondazione e sotto una mensola di roccia, sporgente in alto quanto il muro, che
  scendendo torna nella parete. Ha le lame della rupe e il suo materiale, e i colori della roccia piu' vicina.

I conci sono quelli del primo corso del parapetto degli orti (protezioni.glb): stessa pietra, stesse facce. VICINI usa quelli
fitti, gli altri quelli a spigoli vivi. Nessuna texture nuova: pezzi `fondazione_*` e `lembo_mensola_*` in raccordi.glb.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import cuori
import passaggi
import raccordi
from passaggi import apri, dati, metti, onda

MURI = ("parapetto", "parapetto del ripiano")
PASSO = 0.25
CORSO = 0.33  # alto un corso (m)
TERRA = 1.3  # fin qui si scende con i conci (m)
AVANTI = 0.03  # la fondazione sporge dal muro (m)
LABBRO = 0.1  # e la roccia sporge dalla fondazione (m)
RIENTRO = 0.9  # oltre, la parete e' troppo indietro: la mensola si chiude sotto il muro (m)
# parapetti che si guardano da un passo: conci con gli spigoli smussati
VICINI = ((70.0, 24.0, -52.8), (30.0, 19.0, -36.7), (66.0, 23.5, -52.8), (30.0, 19.0, -19.15), (60.0, 23.0, -49.1))
PROTEZIONI = passaggi.AMBIENTI / "narrows_porto/protezioni.glb"
# questi scendono a terra con i conci anche da piu' in alto, perche' reggono il terrapieno: parapetto e faccia, da, a, fin dove (m)
TERRAPIENI = {((66.0, 23.5, -52.8), 1): (66.0, 70.0, 2.4), ((70.0, 24.0, -52.8), 1): (70.0, 73.0, 3.2)}
SEPOLTI = {((30.6, 17.0, -42.0), 1)}  # facce dentro la terra: non le vede nessuno
# orli d'erba che sporgono nel vuoto sopra la rupe, senza muro: la roccia sale fin sotto; scatola e faccia
ORLI = (((30.1, 18.97 + CORSO, -42.3, 30.5, 20.0, -36.2), -1),)
CONCI, MENSOLA = "fondazione_", "lembo_mensola_"


def primo(s, o, d):
    """Distanza della prima faccia, davanti o di spalle, esclusi i cuori."""
    r = s.run(np.float32(o), np.float32(np.broadcast_to(d, np.shape(o))), query="INTERSECT", output=True)
    return np.where(r["primID"] >= 0, r["tfar"], np.inf)


def conci_veri():
    """I conci del primo corso, lato scala, del parapetto degli orti: (vertici lungo-alto-fuori, normali, uv, colori, facce)."""
    j, b = apri(PROTEZIONI)
    presi = {}
    for nome in ("ParapettoZona13", "Lontano_ParapettoZona13"):
        q = j["meshes"][next(n for n in j["nodes"] if n["name"] == nome)["mesh"]]["primitives"][0]
        v, n, u, c = (dati(j, b, q["attributes"][a]) for a in ("POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0"))
        f = dati(j, b, q["indices"]).reshape(-1, 3).astype(int)
        _, uno = np.unique(np.round(v, 4), axis=0, return_inverse=True)
        g = uno.ravel()[f]
        k, di = connected_components(coo_matrix((np.ones(2 * len(g)), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), (g.max() + 1,) * 2), False)
        di = di[uno.ravel()]
        lista = []
        for i in range(k):
            p = v[di == i]
            lungo = np.ptp(p[:, 2])
            if p[:, 1].max() > 19.45 or p[:, 1].min() > 19.1 or p[:, 0].max() > 30.2 or not 0.3 < lungo < 1.2:
                continue
            usati, ff = np.unique(f[di[f[:, 0]] == i], return_inverse=True)
            w = v[usati].astype(float)
            w = np.c_[w[:, 2] - p[:, 2].min(), w[:, 1] - 19.0, 30.0 - w[:, 0]]
            w[:, 0] /= lungo
            lista.append((lungo, w, n[usati][:, [2, 1, 0]] * (1, 1, -1), u[usati], c[usati, :3] / np.iinfo(c.dtype).max, ff.reshape(-1, 3)))
        presi[nome.startswith("Lontano")] = lista
    return presi


class Muro:
    """Una faccia di un parapetto: `punto(t, y, fuori)` da' le coordinate vere."""

    def __init__(self, b, asse, lato):
        self.b, self.asse, self.lato = np.array(b, float), asse, lato
        self.piano = self.b[2 - asse + (3 if lato > 0 else 0)]
        self.spesso = self.b[5 - asse] - self.b[2 - asse]
        self.da, self.a, self.y = self.b[asse], self.b[asse + 3], self.b[1]

    def punto(self, t, y, fuori):
        p = np.zeros((*np.broadcast_shapes(np.shape(t), np.shape(y), np.shape(fuori)), 3))
        p[..., self.asse], p[..., 1], p[..., 2 - self.asse] = t, y, self.piano + self.lato * np.asarray(fuori)
        return p

    def verso(self, v):
        """Un vettore (lungo, alto, fuori) nel mondo."""
        w = np.zeros_like(v)
        w[:, self.asse], w[:, 1], w[:, 2 - self.asse] = v[:, 0], v[:, 1], v[:, 2] * self.lato
        return w


def appeso(s, m):
    """Per ogni passo lungo la faccia: se e' per aria, e quanto c'e' fino a terra."""
    t = np.arange(m.da + PASSO / 2, m.a, PASSO)
    sotto = primo(s, m.punto(t, m.y - 0.02, -0.06), np.float32([0, -1, 0])) + 0.02
    dentro = np.zeros(3)
    dentro[2 - m.asse] = -m.lato
    spalla = primo(s, m.punto(t, m.y - 0.08, 0.5), dentro)  # la roccia sta gia' davanti?
    muro = primo(s, m.punto(t, m.y + 0.2, 0.3), dentro) < 0.45  # dove il parapetto e' stato tolto non si regge niente
    libero = (sotto > 0.1) & (spalla > 0.56) & muro
    fuori = primo(s, m.punto(t, m.y + 0.1, AVANTI + 0.08), np.float32([0, -1, 0])) - 0.1
    sotto = np.where(fuori < 4, np.maximum(sotto, fuori), sotto)  # si scende fino al terreno davanti, non alla mensola dietro
    return t, libero, sotto


def tratti(si, buco=5, corto=2):
    """Gli intervalli di indici veri, uniti se fra loro ci sono meno di `buco` passi."""
    k = np.nonzero(si)[0]
    if not len(k):
        return []
    gruppi = np.split(k, np.nonzero(np.diff(k) > buco)[0] + 1)
    return [(g[0], g[-1]) for g in gruppi if len(g) >= corto]


def corsi(m, da, a, quanti, conci, caso, sciolto=False):
    """I corsi di fondazione fra `da` e `a`; `quanti(t)` dice quanti corsi servono li'."""
    for r in range(12):
        x, fine = da, a - (caso.uniform(0, 0.12 * r) if sciolto else 0)
        while x < fine - 0.02:
            lungo, v, n, u, c, f = conci[caso.integers(len(conci))]
            largo = min(lungo * caso.uniform(0.9, 1.15), fine - x)
            if fine - x - largo < 0.25:
                largo = fine - x
            if quanti(np.array([x + 0.05, x + largo / 2, x + largo - 0.05])).max() > r:
                v = v.copy()
                v[:, 0] = x + v[:, 0] * largo
                v[:, 1] = m.y - (r + 1) * CORSO + v[:, 1] * (CORSO + 0.005) / 0.34
                v[:, 2] += AVANTI * (1 + 0.6 * r) + caso.uniform(-0.008, 0.012)
                w = m.punto(v[:, 0], v[:, 1], v[:, 2])
                yield w, m.verso(n), u, c * (0.94 - 0.05 * min(r, 2)) * caso.uniform(0.92, 1.05), f
            x += largo


def mensola(s, m, da, a):
    """La roccia sotto la fondazione: dal labbro alla parete."""
    t = np.linspace(da, a, max(3, int((a - da) / 0.22) + 1))
    cima = m.y - CORSO
    giu = np.linspace(0, 1, 9)
    dentro = np.zeros(3)
    dentro[2 - m.asse] = -m.lato
    # dove sta la parete, a ogni quota: quanto e' indietro dal filo del muro
    quote = np.linspace(cima, cima - 2.2, 12)
    T, Q = np.meshgrid(t, quote, indexing="ij")
    dietro = primo(s, m.punto(T, Q, 0.9).reshape(-1, 3), dentro).reshape(T.shape) - 0.9
    dietro = np.where(dietro > RIENTRO, RIENTRO, dietro)
    medio = np.median(dietro, 1)
    for _ in range(2):
        medio = np.convolve(np.r_[medio[0], medio, medio[-1]], [0.25, 0.5, 0.25], "valid")
    alto = np.clip(0.55 + 1.3 * np.maximum(medio, 0) + 0.7 * (onda(np.c_[t, 0 * t + m.y], 1.3, 5) - 0.5), 0.45, 2.1)
    V = np.zeros((len(t), len(giu) + 1, 3))
    fuori = AVANTI + LABBRO * (0.5 + 1.1 * onda(np.c_[t, 0 * t + m.piano], 0.6, 9))
    V[:, 0] = m.punto(t, cima + 0.012, -min(m.spesso, 0.3))  # il piano su cui posano i conci
    for k, g in enumerate(giu):
        y = cima + 0.012 - g * alto
        pari = np.array([np.interp(-q, -quote, d) for q, d in zip(y, dietro)])
        p = np.c_[t * 0.6, y * 2.6]
        lama = (onda(p, 0.5, 21) - 0.5) * 0.24 + (onda(np.c_[t, y], 0.35, 22) - 0.5) * 0.1
        curva = g**1.5
        x = fuori * (1 - curva) - (pari + 0.1) * curva + lama * np.sin(np.pi * min(g + 0.12, 1)) * (g < 1)
        V[:, k + 1] = m.punto(t, y, x)
    nt, nk = V.shape[:2]
    # ai capi si richiude nella parete
    for i, j in ((0, 1), (-1, -2)):
        V[i, 1:] = m.punto(t[i], V[i, 1:, 1], -min(m.spesso, 0.3) - 0.05)
        V[j, 1:] = V[j, 1:] * 0.8 + V[i, 1:] * 0.2
    i, k = (z.ravel() for z in np.meshgrid(np.arange(nt - 1), np.arange(nk - 1), indexing="ij"))
    n = i * nk + k
    # la diagonale cambia verso a caso: niente righe da macchina
    alt = (i * 7 + k * 13) % 3 == 0
    F = np.concatenate([np.where(alt[:, None], np.c_[n, n + 1, n + nk], np.c_[n, n + 1, n + nk + 1]), np.where(alt[:, None], np.c_[n + 1, n + nk + 1, n + nk], np.c_[n, n + nk + 1, n + nk])])
    V = V.reshape(-1, 3)
    q = V[F]
    if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2 - m.asse].sum() * m.lato < 0:
        F = F[:, ::-1]
    return V, F


def main(cartella):
    s = passaggi.Suoli(cartella).scena
    tutti, caso = conci_veri(), np.random.default_rng(12)
    albero, tinte = raccordi.colori_dei_modelli()["rupe_fondo"]
    blocchi, rocce = [], []
    for p in cuori.DATI["pezzi"]:
        if p["nome"] not in MURI or "scatola" not in p:
            continue
        b = p["scatola"]
        asse = 0 if b[3] - b[0] > b[5] - b[2] else 2
        vicino = any(np.allclose(b[:3], w) for w in VICINI)
        for lato in (-1, 1):
            m = Muro(b, asse, lato)
            if (tuple(b[:3]), lato) in SEPOLTI:
                continue
            t, libero, sotto = appeso(s, m)
            pezzi = [(*g, TERRA, False) for g in tratti(libero)]
            if (tuple(b[:3]), lato) in TERRAPIENI:
                x0, x1, fino = TERRAPIENI[tuple(b[:3]), lato]
                i, j = np.nonzero((t > x0) & (t < x1))[0][[0, -1]]
                pezzi = [(i, j, fino, True), *(g for g in pezzi if g[0] > j or g[1] < i)]
            for i, j, fino, pieno in pezzi:
                da, a = max(m.da, t[i] - PASSO), min(m.a, t[j] + PASSO)
                basso = np.where(libero | pieno, sotto, 0.0)[i : j + 1]
                terra = pieno or (basso < fino).mean() > 0.6

                def quanti(x, i=i, j=j, basso=basso, terra=terra, t=t, fino=fino):
                    return np.ceil((np.interp(x, t[i : j + 1], np.minimum(basso, fino)) + 0.06) / CORSO) if terra else np.ones(len(x))

                blocchi += list(corsi(m, da, a, quanti, tutti[not vicino], caso, a < m.a - 0.3))
                if not terra:
                    rocce.append(mensola(s, m, da, a))
                print(f"{b[:3]} lato {lato:+d} da {da:.1f} a {a:.1f} {'conci fino a terra' if terra else 'conci e roccia'}")
            # la testa: conci da faccia a faccia, per quanti corsi scende la faccia piu' bassa accanto
            testa = Muro(b, 2 - asse, lato)
            x = np.array([(testa.da + testa.a) / 2])
            dentro = np.zeros(3)
            dentro[asse] = -lato
            if primo(s, testa.punto(x, testa.y + 0.2, 0.3), dentro)[0] > 0.45 or primo(s, testa.punto(x, testa.y - 0.1, 0.5), dentro)[0] < 0.56:
                continue  # ci si attacca un altro muro, o c'e' gia' terra
            giu = primo(s, testa.punto(x, testa.y - 0.02, -0.08), np.float32([0, -1, 0]))[0] + 0.02
            if giu > 0.1:
                n = np.ceil((giu + 0.06) / CORSO) if giu < TERRA else 1
                blocchi += list(corsi(testa, testa.da - AVANTI, testa.a + AVANTI, lambda q, n=n: np.full(len(q), n), tutti[not vicino], caso))
                print(f"{b[:3]} testa {lato:+d} {giu:.2f}")
    for b, lato in ORLI:
        m = Muro(b, 2, lato)
        rocce.append(mensola(s, m, m.da, m.a))
    metti(raggruppa_conci(blocchi), CONCI)
    metti(raggruppa_rocce(rocce, albero, tinte), MENSOLA)


def raggruppa_conci(blocchi, riquadro=32):
    gruppi = {}
    for v, n, u, c, f in blocchi:
        q = v[f]
        if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * n[f].mean(1)).sum() < 0:
            f = f[:, ::-1]
        gruppi.setdefault(tuple(np.floor(v.mean(0)[[0, 2]] / riquadro).astype(int)), []).append((v, n, u, c, f))
    for r, g in sorted(gruppi.items()):
        quanti = np.cumsum([0, *(len(x[0]) for x in g)])
        v, n, u, c = (np.concatenate([x[k] for x in g]) for k in range(4))
        yield f"{CONCI}{r[0]}_{r[1]}".replace("-", "m"), "pietra", v, n, np.c_[c, np.ones(len(c))], np.concatenate([x[4] + o for x, o in zip(g, quanti)]), u


def raggruppa_rocce(rocce, albero, tinte, riquadro=32):
    gruppi = {}
    for v, f in rocce:
        q = v[f]
        q = q[np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-5]
        dove = np.floor(q.mean(1)[:, [0, 2]] / riquadro).astype(int)
        for r in np.unique(dove, axis=0):
            gruppi.setdefault(tuple(r), []).append(q[(dove == r).all(1)])
    for r, g in sorted(gruppi.items()):
        q = np.concatenate(g)
        n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
        n = np.repeat(n / np.linalg.norm(n, axis=1, keepdims=True), 3, 0)
        v = q.reshape(-1, 3)
        tinta = tinte[albero.query(v, k=12, workers=-1)[1]].mean(1)
        yield f"{MENSOLA}{r[0]}_{r[1]}".replace("-", "m"), "rupe_fondo", v, n, np.c_[tinta, np.ones(len(v))], np.arange(len(v)).reshape(-1, 3)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
