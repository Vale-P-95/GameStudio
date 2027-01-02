"""I fossi fra la strada della cava e la rupe, e lo spigolo a schegge li' sopra.

    python3 fossi.py CARTELLA     (dopo raccordi.py, prima di passaggi.py; CARTELLA come per loro)

Fra il bordo della strada e la parete restava un taglio largo un metro e fondo venti: la forma grigia li' e' piena, quindi non ci si
cade, ma si vede il vuoto. Ai piedi di una parete si ferma quello che ne cade: terra, aghi, sassi. Ogni fosso si colma con una falda
che parte da sotto la strada e sale verso la roccia, fin dentro. E' prato come quello accanto, quindi passaggi.py lo unisce da solo.

Lo spigolo della rupe accanto alla strada era fatto di schegge incrociate: lo copre una pelle di roccia tesa sulle loro punte.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import fondazioni
import passaggi
import raccordi
from passaggi import metti, normali, onda

# nome, orlo della strada da un capo all'altro (x, z), quota, verso la rupe (x, z), quanto al massimo e' larga (m), quanto e' battuta accanto alla strada
FOSSI = (
    ("strada", ((48.3, -55.72), (60.75, -55.72)), 23.0, (0, -1), 2.6, 1.0),
    ("pineta", ((60.4, -55.9), (60.4, -68.3)), 23.0, (-1, 0), 2.6, 0.25),
)
# solchi fra due prati che non si toccano: nome, x da, a, z da, a, quota
TOPPE = (("orti", 30.06, 31.5, -42.35, -36.72, 19.0),)
TRATTO = 0.3  # (m)
# spigolo: asse attorno a cui gira la pelle (x, z), angoli da +x verso +z (gradi), quote, da quanto lontano si guarda (m)
SPIGOLI = (("strada_cava", (56.6, -60.2), (-30, 122), (22.2, 27.6), 6.0),)
FOSSO, SPIGOLO = "prato_fosso_", "lembo_spigolo_"


def falda(s, orlo, quota, verso, largo, calpesta):
    """Terra dalla strada alla parete: vertici, facce, colori (battuto, verde, orlo)."""
    a, b = (np.array(p, float) for p in orlo)
    n = int(np.linalg.norm(b - a) / TRATTO) + 1
    p = a + (b - a) * np.linspace(0, 1, n)[:, None]
    verso = np.array(verso, float)
    d = []
    for y in np.arange(quota + 0.15, quota + 1.3, 0.16):
        o = np.c_[p[:, 0], np.full(n, y), p[:, 1]]
        d.append(fondazioni.primo(s, o, np.float32([verso[0], 0, verso[1]])))
    d = np.array(d)
    d = np.minimum(np.where(np.isfinite(d), d, largo), largo).max(0) + 0.5
    d = np.convolve(np.r_[d[0], d[0], d, d[-1], d[-1]], np.ones(5) / 5, "valid")
    d = np.maximum(d, 0.9)
    u = np.linspace(0, 1, 9)
    P = p[:, None] + verso * (d[:, None] * u)[..., None]
    q = P.reshape(-1, 2)
    U = np.tile(u, n)
    alto = 0.32 + 0.5 * np.repeat(onda(np.c_[p @ [1, 1], p @ [1, -1]], 2.3, 61), len(u))
    sale = alto * np.clip((U * np.repeat(d, len(u)) - 0.3) / np.repeat(d - 0.3, len(u)), 0, 1) ** 1.3
    gobbe = (onda(q, 0.7, 62) - 0.4) * 0.12 * np.clip(U * 4 - 0.6, 0, 1)
    capo = np.repeat(np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) * TRATTO / 0.9, 0, 1), len(u))  # ai capi va sotto il suolo accanto
    sale = sale * np.repeat(np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) * TRATTO / 3.0, 0, 1), len(u))  # dove due falde si incontrano niente creste
    V = np.c_[q[:, 0], quota - 0.035 + (0.07 * np.clip(U * 5, 0, 1) + sale + gobbe) * capo, q[:, 1]]
    i, k = (z.ravel() for z in np.meshgrid(np.arange(n - 1), np.arange(len(u) - 1), indexing="ij"))
    m = i * len(u) + k
    F = np.r_[np.c_[m, m + 1, m + len(u) + 1], np.c_[m, m + len(u) + 1, m + len(u)]]
    t = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    F = np.where((t[:, 1] < 0)[:, None], F[:, ::-1], F)
    largo_qui = onda(q, 1.6, 63)
    battuto = np.clip(1.15 - (U * np.repeat(d, len(u)) - 0.15 - 0.55 * largo_qui) * 2.2, 0.12, 1)
    return V, F, np.c_[battuto * calpesta, 0.15 + 0.6 * onda(q, 1.9, 64), 0.9 * np.clip(U * 2 - 0.9, 0, 1), np.ones(len(V))]


def spigolo(s, asse, angoli, quote, lontano):
    """Una pelle di roccia sulle punte delle schegge."""
    g = np.radians(np.linspace(*angoli, 23))
    y = np.linspace(*quote, 25)
    G, Y = np.meshgrid(g, y, indexing="ij")
    d = np.c_[np.cos(G.ravel()), 0 * G.ravel(), np.sin(G.ravel())]
    guarda = np.maximum(Y.ravel(), quote[0] + 1.15)  # piu' in basso c'e' il fosso
    o = np.c_[asse[0] + d[:, 0] * lontano, guarda, asse[1] + d[:, 2] * lontano]
    r = lontano - fondazioni.primo(s, o, -d).reshape(G.shape)
    r = np.where(np.isfinite(r) & (r > 0), r, np.nan)
    r = np.where(np.isnan(r), np.nanmedian(r), r)
    r[:, y < quote[0] + 3.2] = np.maximum(r, np.roll(r, -2, 1))[:, y < quote[0] + 3.2]  # le punte piu' basse si coprono fino a terra
    fuori = gaussian_filter(maximum_filter(np.minimum(r, np.median(r) + 2.1), (3, 3)), 0.7)
    p = np.c_[G.ravel() * 3.2, Y.ravel() * 2.4]
    lame = ((onda(p, 0.9, 71) - 0.6) * 0.75 + (onda(np.c_[G.ravel() * 3.2, Y.ravel()], 0.45, 72) - 0.5) * 0.22).reshape(G.shape)
    # ai bordi, tranne in basso dove arriva la falda, torna dentro la parete
    i, k = np.indices(G.shape)
    bordo = np.minimum(np.minimum(i, G.shape[0] - 1 - i), G.shape[1] - 1 - k)
    dentro = np.clip(bordo / 3, 0, 1)
    R = (fuori + 0.06 + lame) * dentro + (gaussian_filter(r, 1) - 0.45) * (1 - dentro)
    V = np.c_[asse[0] + d[:, 0] * R.ravel(), Y.ravel(), asse[1] + d[:, 2] * R.ravel()]
    a, b = (z.ravel() for z in np.meshgrid(np.arange(len(g) - 1), np.arange(len(y) - 1), indexing="ij"))
    m = a * len(y) + b
    gira = ((a * 7 + b * 13) % 3 == 0)[:, None]
    F = np.r_[np.where(gira, np.c_[m, m + 1, m + len(y)], np.c_[m, m + 1, m + len(y) + 1]), np.where(gira, np.c_[m + 1, m + len(y) + 1, m + len(y)], np.c_[m, m + len(y) + 1, m + len(y)])]
    t = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    return V, F if (t * np.repeat(d.reshape(len(g), len(y), 3)[:-1, :-1].reshape(-1, 3)[None], 2, 0).reshape(-1, 3)).sum() > 0 else F[:, ::-1]


def main(cartella):
    s = passaggi.Suoli(cartella, (FOSSO, SPIGOLO)).scena
    pezzi = []
    for nome, *come in FOSSI:
        V, F, C = falda(s, *come)
        pezzi.append((FOSSO + nome, "prato", V, normali(V, F), C, F))
    modelli = raccordi.colori_dei_modelli()
    for nome, x0, x1, z0, z1, quota in TOPPE:
        x, z = np.linspace(x0, x1, int((x1 - x0) / TRATTO) + 2), np.linspace(z0, z1, int((z1 - z0) / TRATTO) + 2)
        X, Z = (a.ravel() for a in np.meshgrid(x, z, indexing="ij"))
        V = np.c_[X, quota + 0.012 * np.clip((x1 - X) * 4 - 0.5, -1, 1), Z]
        i, k = (a.ravel() for a in np.meshgrid(np.arange(len(x) - 1), np.arange(len(z) - 1), indexing="ij"))
        m = i * len(z) + k
        F = np.r_[np.c_[m, m + 1, m + len(z) + 1], np.c_[m, m + len(z) + 1, m + len(z)]]
        albero, tinte = modelli["prato"]
        pezzi.append((FOSSO + nome, "prato", V, normali(V, F), np.c_[tinte[albero.query(V, k=5)[1]].mean(1), np.ones(len(V))], F))
    metti(pezzi, FOSSO)
    albero, tinte = modelli["rupe_fondo"]
    metti([(SPIGOLO + nome, *p[1:]) for nome, *come in SPIGOLI for p in fondazioni.raggruppa_rocce([spigolo(s, *come)], albero, tinte, 1000)], SPIGOLO)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
