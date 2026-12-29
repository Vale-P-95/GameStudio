"""La casa dei pescatori: la stanza vera al posto di quella grigia, nelle stesse misure e con gli stessi oggetti.

    python3 casa_pescatori.py USCITA.glb [USCITA.blend]

Si entra dalla terrazza sulle lastre bagnate, poi si sale sulle assi asciutte. Sotto la finestra grande si ripara la
rete, sotto la piccola si mangia; nell'angolo il focolare affumica il pesce e scalda la culla; letto chiuso e scala
stanno dove la luce non serve. Tavole di riferimento: interni-4 e interni-5. Ogni oggetto risponde a "a che serve".
"""

import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import pezzi_veri as V  # noqa: E402
import pianta  # noqa: E402
from pezzi_interni import (BLU, CALCE, CASTAGNO, CORDA, LINO, MIELE, OCRA, anta_a_doghe, brocca, cade, cavicchio, ceppo, chiodo,  # noqa: E402
                           filo_grosso, liscia, nodo, parete_calce, pesa_normali, raddrizza, rete_appesa, rigira, ritorta, scatola_urto, secchio, sgabello,
                           spalla, stoffa, tavola, trave_vera)
from pezzi_veri import Cantiere, anello, blocco, cesta, ciotola, filo, lastricato, onda, pesce, piano_fitto, tinta_pietra, tornito  # noqa: E402

X0, X1, Y0, Y1, Z = 13.6, 21.0, 25.6, 32.6, 10.5  # i muri fuori, come in pianta
A, B, C, D, H = X0 + 0.35, X1 - 0.35, Y0 + 0.5, Y1 + 1.0, 3.4  # il fondo è scavato sotto il piano della veleria
PIETRE = C + 1.7  # dove finiscono le lastre e cominciano le assi
GRANDE, PICCOLA, PORTA = (14.5, 16.1, Z + 0.85, Z + 2.2), (18.5, 19.9, Z + 1.0, Z + 2.2), (16.57, 18.03, Z - 0.03, Z + 2.54)
ASSI = np.array([1.12, 1.04, 0.98])  # la trama è già bruna: la tinta la lascia quasi com'è
TRAVI = [C + 0.45 + i * 1.05 for i in range(7)]
SPIGOLO = np.array([0.15, 1.5, 0.0])  # quanto si è spostato l'angolo del focolare da quando la stanza era 6,4 x 6,0
FUOCO = np.array([19.72, 31.42, Z + 0.40]) + SPIGOLO
SCALA = (17.0, 31.72, 33.48)  # mezzeria, piede e cima
BOTOLA = (16.46, 17.54, 32.02)  # dove si apre il soffitto
LUME = tuple(FUOCO + (0, -0.03, 0.30))  # il cuore della fiamma
VANI = [(*v, Y0 + 0.03) for v in (GRANDE, PICCOLA, PORTA)]
DENTRO = ((A, C, Z), (B, D, Z + H))
SPORGE = pianta.SPALLA_CASA  # quanto rientra il vano: il muro di fuori fa il resto
FONDI = (Z - 0.03, Z - 0.013)  # sotto le assi e fra le lastre


def al_suo_posto(c, fai, sposta, alza=False):
    """Esegue un pezzo con le misure della stanza di prima e lo porta dove sta ora; `alza`: la cappa arriva al soffitto nuovo."""
    qui = globals()
    ora = {k: qui[k] for k in ("A", "B", "D", "H", "TRAVI", "FUOCO")}
    qui.update(A=14.1, B=20.5, D=32.1, H=3.0, TRAVI=[C + 0.45 + i * 1.03 for i in range(6)], FUOCO=FUOCO - SPIGOLO)
    prima = {k: len(v) for k, v in c.parti.items()}
    fai(c)
    qui.update(ora)
    for k, v in c.parti.items():
        for i in range(prima[k], len(v)):
            p = np.array(v[i][0], float)
            if alza:
                z = p[:, 2] - Z - 1.80
                p[:, 2] += np.where(z > 0, z * (H - 1.80) / (3.0 - 1.80) - z, 0)
            v[i] = (p + sposta, *v[i][1:])


def verso(lato):
    """Posa di una parete: x lungo il muro da sinistra a destra per chi la guarda da dentro, y dentro il muro, z."""
    return {"N": lambda p: np.stack([p[:, 0], D + p[:, 1], p[:, 2]], 1),
            "S": lambda p: np.stack([-p[:, 0], C - p[:, 1], p[:, 2]], 1),
            "E": lambda p: np.stack([B + p[:, 1], -p[:, 0], p[:, 2]], 1),
            "O": lambda p: np.stack([A - p[:, 1], p[:, 0], p[:, 2]], 1)}[lato]


def usura(p):
    """Quanto le assi sono scese dove si passa: porta, scala, focolare, tavolo."""
    giro = np.array([(17.3, 26.0), (17.2, 28.6), (17.0, 31.6)]), np.array([(17.2, 28.6), (18.7, 31.3), (19.8, 31.7)]), np.array([(17.3, 26.8), (19.4, 27.5)])
    d = np.full(len(p), 9.0)
    for tratto in giro:
        for a, b in zip(tratto[:-1], tratto[1:]):
            t = np.clip(((p[:, :2] - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            d = np.minimum(d, np.linalg.norm(p[:, :2] - a - t[:, None] * (b - a), axis=1))
    return 0.006 * (1 - liscia(0.1, 0.75, d))


# ---------------------------------------------------------------- struttura

def pavimento(c):
    lastricato(c, A - 0.08, B + 0.08, C - 0.07, PIETRE - 0.07, Z, riga=(0.40, 0.58), pezzo=(0.5, 1.0), spesso=0.08, chiara=0.98, passo=0.12)
    trave_vera(c, (A - 0.06, PIETRE, Z - 0.035), (B + 0.06, PIETRE, Z - 0.035), 0.13, 0.09, CASTAGNO * 1.05, spacchi=1, ascia=0.002)
    file = np.linspace(PIETRE + 0.065, D + 0.08, int(round((D - PIETRE) / 0.205)) + 1)
    travetti = np.arange(A + 0.55, B, 0.92)
    piano_fitto(c, "legno", A, B, PIETRE, D, Z - 0.03, (0.10, 0.075, 0.055))
    for i, (a, b) in enumerate(zip(file[:-1], file[1:])):
        tagli = [A - 0.08] + sorted(c.caso.choice(travetti[1:-1], size=1 + i % 2, replace=False).tolist()) + [B + 0.08]
        for u, v in zip(tagli[:-1], tagli[1:]):
            if v - u < 0.5:
                continue
            tavola(c, (v - u - 0.004, b - a - 0.005, 0.04), (u + 0.002, a, Z - 0.04 - c.a_caso(0, 0.002)), ASSI, "assi", passo=0.16, conca=0.0022, consumo=usura, senza=((2, 0),))
        for t in travetti:
            for y in (a + 0.045, b - 0.045):
                q = np.array([(t + c.a_caso(-0.008, 0.008), y + c.a_caso(-0.005, 0.005), Z)])
                chiodo(c, q[0] - (0, 0, usura(q)[0] + 0.001))


def soffitto(c):
    file = np.linspace(A - 0.08, B + 0.08, 27)
    appoggi = [y for y in TRAVI]
    for i, (a, b) in enumerate(zip(file[:-1], file[1:])):
        giunto = appoggi[(i * 2 + 1) % 4 + 1]
        for u, v in ((C - 0.08, giunto), (giunto, D + 0.08)):
            if BOTOLA[0] < (a + b) / 2 < BOTOLA[1] and v > BOTOLA[2]:
                v = BOTOLA[2] + 0.02
            if v - u < 0.2:
                continue
            tavola(c, (b - a - 0.006, v - u - 0.004, 0.03), (a, u, Z + H - c.a_caso(0, 0.003)), MIELE * 0.98, passo=0.3, fibra=1, conca=-0.002, senza=((2, 1),))
    c.aggiungi("legno", [(X0, Y0, Z + H + 0.032), (X1, Y0, Z + H + 0.032), (X1, D + 0.3, Z + H + 0.032), (X0, D + 0.3, Z + H + 0.032)], [[3, 2, 1, 0]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], (0.08, 0.06, 0.045), False)
    for i, y in enumerate(TRAVI):
        tratti = [(A - 0.05, BOTOLA[0]), (BOTOLA[1], B + 0.05)] if y > BOTOLA[2] else [(A - 0.05, B + 0.05)]  # dove sale la scala la trave si ferma sulla cornice
        for a, b in tratti:
            trave_vera(c, (a, y, Z + H - 0.125), (b, y, Z + H - 0.125), 0.18, 0.25, CASTAGNO, spacchi=3, ascia=0.0055, tondo=0.014, passo=0.05, storta=0.010, teste=False)
        for x in np.arange(A + 0.3, B, 0.55):  # cavicchi che tengono le assi
            if y < BOTOLA[2] or not BOTOLA[0] < x < BOTOLA[1]:
                cavicchio(c, (x, y - 0.0925, Z + H - 0.08), (0, -1, 0), 0.010, 0.004)
    # botola: cornice e buio sopra
    x0, x1, y0 = BOTOLA
    for a, b in (((x0, y0, Z + H - 0.12), (x1, y0, Z + H - 0.12)), ((x0, y0, Z + H - 0.12), (x0, D, Z + H - 0.12)), ((x1, y0, Z + H - 0.12), (x1, D, Z + H - 0.12))):
        trave_vera(c, a, b, 0.10, 0.23, CASTAGNO * 0.95, spacchi=1, ascia=0.003, tondo=0.010)


def muri(c):
    def fumo(p):
        """La calce ingiallisce verso l'alto e s'annerisce sopra il fuoco; in basso la spazzolano gli stivali."""
        z = p[:, 2] - Z
        alto = liscia(1.6, 3.0, z) * 0.10
        basso = (1 - liscia(0.0, 0.38, z + 0.10 * onda(p, 11, 0.5))) * 0.26
        return (1 - alto - basso)[:, None] * (1, 1 - 0.02, 1 - 0.05) + (basso * 0.02)[:, None]

    specchia = lambda q: (-q[1], -q[0], q[2], q[3])
    buchi = [specchia(GRANDE), specchia(PORTA), specchia(PICCOLA)]
    parete_calce(c, -B, -A, Z - 0.03, Z + H + 0.02, verso("S"), buchi, tono=fumo, passo=0.08)
    parete_calce(c, A, B, Z - 0.03, Z + H + 0.02, verso("N"), tono=fumo)
    parete_calce(c, -D, -C, Z - 0.03, Z + H + 0.02, verso("E"), tono=fumo)
    parete_calce(c, C, D, Z - 0.03, Z + H + 0.02, verso("O"), tono=fumo)
    for (x0, x1, z0, z1), porta in ((GRANDE, 0), (PICCOLA, 0), (PORTA, 1)):
        for x, s in ((-x1, -1), (-x0, 1)):
            spalla(c, lambda p, x=x, z=z0: verso("S")(p + (x, 0, z)), z1 - z0, SPORGE, lato=s)
        # architrave: tre travi affiancate nello spessore del muro
        for i, y in enumerate((C - 0.055, C - 0.19, C - 0.33)):
            trave_vera(c, (x0 - 0.24, y + (0.018 if i == 0 else 0), z1 + 0.075), (x1 + 0.24, y + (0.018 if i == 0 else 0), z1 + 0.075), 0.13, 0.155, CASTAGNO * 0.95, spacchi=2, ascia=0.003, storta=0.004)
        if porta:
            blocco(c, "pietra", (x1 - x0 + 0.10, SPORGE + 0.06, 0.12),
                   lambda p: np.stack([p[:, 0] + x0 - 0.05, C + 0.01 - p[:, 1], Z - 0.115 + p[:, 2] - 0.022 * np.exp(-((p[:, 0] - 0.66) / 0.34) ** 2) * (p[:, 2] > 0.06)], 1)[:, :],
                   0.02, 0.07, 0.002, 0.004, tinta_pietra(c, 0.92))
            continue
        # davanzale: una tavola spessa dentro, pietra in pendenza fuori
        trave_vera(c, (x0 - 0.13, C - 0.02, z0 - 0.03), (x1 + 0.13, C - 0.02, z0 - 0.03), 0.20, 0.055, MIELE * 0.9, spacchi=1, ascia=0.0015, materiale="tavole")
        for a, b in zip(*(lambda t: (t[:-1], t[1:]))(np.linspace(x0, x1, 4))):
            blocco(c, "pietra", (b - a - 0.006, SPORGE - 0.10, 0.10), lambda p, a=a: np.stack([p[:, 0] + a, C - 0.11 - p[:, 1], z0 - 0.11 + p[:, 2] - p[:, 1] * 0.08], 1)[:, :],
                   0.015, 0.09, 0.003, 0.005, tinta_pietra(c, 1.05))
    blocchi_specchiati(c)


def blocchi_specchiati(c):
    """Le pose con un asse solo rovesciato girano le facce al contrario: qui si rimettono verso l'esterno del pezzo."""
    for k, (p, f, u, col, l) in enumerate(c.parti["pietra"]):
        if len(p) < 20:
            continue
        a, b, d = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]
        n = np.cross(b - a, d - a)
        if ((a - p.mean(0)) * n).sum() < 0:
            c.parti["pietra"][k] = (p, f[:, ::-1], u[:, ::-1], col, l)


def infissi(c):
    """Porta blu spalancata verso l'interno e scuri di legno: qui non c'è vetro, si chiude quando tira vento."""
    x0, x1, z0, z1 = PORTA
    for x in (x0 + 0.035, x1 - 0.035):
        trave_vera(c, (x, C - 0.02, Z), (x, C - 0.02, z1), 0.085, 0.09, BLU * 0.92, su=(1, 0, 0), spacchi=1, ascia=0.0015, materiale="vernice")
    trave_vera(c, (x0, C - 0.02, z1 - 0.04), (x1, C - 0.02, z1 - 0.04), 0.09, 0.085, BLU * 0.92, spacchi=1, ascia=0.0015, materiale="vernice")

    def girata(cx, cy, z, gradi, segno):
        a = math.radians(gradi)
        e, n = np.array([math.cos(a) * segno, math.sin(a), 0]), np.array([math.sin(a), -math.cos(a) * segno, 0])
        return lambda p: np.array([cx, cy, z]) + p[:, :1] * e + p[:, 1:2] * n + p[:, 2:] * (0, 0, 1)

    def anta(cx, larga, alta, z, gradi, segno, **k):
        prima = {m: len(v) for m, v in c.parti.items()}
        g = girata(cx, C + 0.035, z, gradi, segno)
        anta_a_doghe(c, larga, alta, g, **k)
        q = g(np.eye(3)) - g(np.zeros((1, 3)))
        if np.linalg.det(q) < 0:
            rigira(c, prima)

    anta(x0 + 0.085, x1 - x0 - 0.17, z1 - Z - 0.10, Z + 0.015, 97, 1, cinghie=True, anello_a=(0.90, 1.02), traverse=(0.10, 0.82))
    fuori = girata(x0 + 0.085, C + 0.035, Z + 0.015, 97, 1)
    e, n0 = fuori(np.array([(1.0, 0, 0)]))[0] - fuori(np.zeros((1, 3)))[0], fuori(np.array([(0, 1.0, 0)]))[0] - fuori(np.zeros((1, 3)))[0]
    larga = x1 - x0 - 0.17
    for h in (0.20, 1.05, 1.90):  # teste ribattute dei chiodi delle traverse
        for x in np.linspace(0.07, larga - 0.07, 7):
            cavicchio(c, fuori(np.array([(x, 0.032, h)]))[0], n0, 0.012, 0.007, (0.17, 0.16, 0.15), "ferro")
    q = fuori(np.array([(0.90, 0.036, 1.10)]))[0]
    a = np.linspace(0, 2 * math.pi, 25)
    filo(c, q + n0 * (0.016 + 0.006 * np.cos(a))[:, None] + e * (np.sin(a) * 0.064)[:, None] + np.stack([0 * a, 0 * a, np.cos(a) * 0.064 - 0.055], 1), 0.0085, "ferro", (0.16, 0.15, 0.145), 7)
    cavicchio(c, q, n0, 0.020, 0.024, (0.17, 0.16, 0.15), "ferro")
    for (a, b, z, w), (ga, gb) in ((GRANDE, (164, 120)), (PICCOLA, (130, 162))):
        m = (b - a) / 2
        for x, segno, gradi in ((a + 0.01, 1, ga), (b - 0.01, -1, gb)):
            anta(x, m - 0.012, w - z - 0.02, z + 0.012, gradi, segno, traverse=(0.12, 0.78))


def scala(c):
    """Ripida come sulle barche: gradini incastrati nei fianchi, mangiati al centro da chi scende."""
    mezzo, piede, cima = SCALA
    giu, su = np.array([mezzo, piede, Z]), np.array([mezzo, cima, Z + H - 0.03])
    for s in (-1, 1):
        trave_vera(c, giu + (s * 0.43, 0, 0), su + (s * 0.43, 0, 0), 0.055, 0.22, CASTAGNO * 1.05, su=(0, -1, 0.5), spacchi=2, ascia=0.003)
    n = 13
    for i in range(1, n):
        q = giu + (su - giu) * (i / n)

        def porta(p, q=q):
            u = p[:, 0] / 0.82 * 2 - 1
            scavo = 0.013 * np.exp(-(u / 0.45) ** 2) * (1 - p[:, 1] / 0.23) * (p[:, 2] > 0.02)
            return np.stack([p[:, 0] + mezzo - 0.41, p[:, 1] + q[1] - 0.14, p[:, 2] + q[2] - 0.036 - scavo], 1)

        blocco(c, "tavole", (0.82, 0.23, 0.036), porta, 0.009, 0.055, 0.0008, 0.0015, MIELE * c.a_caso(0.82, 1.0), fibra=0)
        for s in (-1, 1):
            for dy in (-0.06, 0.03):
                cavicchio(c, (mezzo + s * 0.458, q[1] + dy, q[2] - 0.018), (s, 0, 0), 0.010, 0.005)


# ---------------------------------------------------------------- focolare

def affumica(c):
    """Il pesce appena messo sul fumo: dorso bruno, pancia color d'oro vecchio."""
    for i in range(len(c.parti["pesce"]) - 10, len(c.parti["pesce"])):
        p, f, u, k, l = c.parti["pesce"][i]
        c.parti["pesce"][i] = (p, f, u, np.clip(k * 1.25 - 0.17, 0.03, 1) * (0.86, 0.72, 0.52), l)


def coperte(p):
    """Punti dei muri nascosti dietro la cappa: nessuno li vede e sono al buio."""
    t = np.clip((p[:, 2] - Z - 1.72) / (H - 1.72), 0, 1)
    k = t + 0.05 * np.sin(t * math.pi)
    v = p - SPIGOLO
    return (p[:, 2] > Z + 1.76) & (v[:, 0] > 18.98 + 0.75 * k + 0.05) & (v[:, 1] > 30.46 + 0.78 * k + 0.05)


def focolare(c):
    x0, x1, y0 = 19.0, B, 30.5
    # piano di pietre su due muretti, con la legna sotto
    for a, b in ((x0, 19.14), (19.96, x1)):
        z = 0.0
        for h in (0.15, 0.14):
            blocco(c, "pietra", (b - a, 0.40, h - 0.006), (a, y0 + 0.02, Z + z), 0.016, 0.07, 0.004, 0.006, tinta_pietra(c, 0.85), dentro=0.3)
            z += h
    c.aggiungi("pietra", [(19.14, y0 + 0.42, Z), (19.96, y0 + 0.42, Z), (19.96, y0 + 0.42, Z + 0.3), (19.14, y0 + 0.42, Z + 0.3)], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]], (0.10, 0.09, 0.08), False)
    c.aggiungi("pietra", [(x0 + 0.01, y0 + 0.3, Z), (x0 + 0.01, D, Z), (x0 + 0.01, D, Z + 0.3), (x0 + 0.01, y0 + 0.3, Z + 0.3)], [[3, 2, 1, 0]], [[(0, 0), (1.5, 0), (1.5, .3), (0, .3)]], (0.55, 0.50, 0.45), False)
    for a, b, da, a_ in ((0, 0.42, x0 - 0.03, x1), (0.42, 0.92, x0 - 0.02, x1), (0.92, D - y0, x0 - 0.02, x1)):
        tagli = np.linspace(da, a_, 4 if a else 5) + np.r_[0, c.caso.uniform(-0.06, 0.06, (2 if a else 3)), 0]
        for u, v in zip(tagli[:-1], tagli[1:]):
            blocco(c, "pietra", (v - u - 0.007, b - a - 0.007, 0.115), (u, y0 + a - (0.02 if a == 0 else 0), Z + 0.29 - c.a_caso(0, 0.004)), 0.016, 0.075, 0.003, 0.006, tinta_pietra(c, 0.88), dentro=0.35)
    # spalle di calce, piene dal piano alla trave
    zt = Z + 1.62
    # la spalla verso la stanza è corta: dal fianco aperto il fuoco scalda la culla e chi rammenda
    for a, b, g, h in ((x0 - 0.01, 19.17, y0 + 0.05, y0 + 0.25), (x0 - 0.01, 19.17, D - 0.34, D), (20.24, x1, y0 + 0.05, D)):
        blocco(c, "calce", (b - a, h - g, 1.24), lambda p, a=a, g=g: p + (a, g, Z + 0.395), 0.030, 0.07, 0.0025, 0.005, CALCE, senza=((2, 0), (2, 1)))
    # fondo annerito, di mattoni di pietra
    for z in np.arange(0.40, 1.75, 0.155):
        u = 19.18 - c.a_caso(0, 0.2)
        while u < 20.26:
            w = c.a_caso(0.2, 0.36)
            blocco(c, "pietra", (w - 0.008, 0.09, 0.148), (u, D - 0.10 - c.a_caso(0, 0.008), Z + z), 0.014, 0.09, 0.003, 0.004, tinta_pietra(c, 0.75), dentro=0.4, senza=((1, 1),))
            u += w
    # cappa: piramide di calce che stringe verso il tetto, vuota dentro
    zb, zc = Z + 1.72, Z + H
    n, m = 22, 16
    for faccia in ("davanti", "fianco", "dietro", "dentro"):
        u, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
        u, t = u.ravel(), t.ravel()
        k = t + 0.05 * np.sin(t * math.pi)
        sx, sy = 18.98 + 0.75 * k, 30.46 + 0.78 * k
        if faccia == "davanti":
            p = np.stack([sx + (B + 0.02 - sx) * u, sy, zb + (zc - zb) * t], 1)
        elif faccia == "fianco":
            p = np.stack([sx, D + 0.02 + (sy - D - 0.02) * u, zb + (zc - zb) * t], 1)
        elif faccia == "dentro":
            p = np.stack([sx + 0.09 + (B - sx - 0.09) * (1 - u), sy + 0.09, zb + (zc - zb) * t], 1)
        else:
            p = np.stack([sx + 0.09, D + (sy + 0.09 - D) * (1 - u), zb + (zc - zb) * t], 1)
        q = p + (onda(p, 71, 0.6) * 0.010 + onda(p, 72, 0.22) * 0.004)[:, None] * ((0, 1, 0) if faccia in ("davanti", "dentro") else (1, 0, 0))
        f = np.array([[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1] for i in range(n - 1) for j in range(m - 1)])
        c.aggiungi("calce", q, f, np.stack([q[:, 0 if faccia in ("davanti", "dentro") else 1], q[:, 2]], 1)[f] + c.caso.random(2), CALCE * 0.97 if faccia in ("davanti", "fianco") else (0.16, 0.13, 0.11))
    # la trave di quercia che regge la cappa: lontana dalla fiamma, davanti e di lato
    trave_vera(c, (x0 - 0.10, y0 - 0.02, Z + 1.70), (B + 0.02, y0 - 0.02, Z + 1.70), 0.15, 0.17, CASTAGNO * 0.92, spacchi=3, ascia=0.005, passo=0.045)
    trave_vera(c, (x0 - 0.03, y0 + 0.05, Z + 1.70), (x0 - 0.03, D, Z + 1.70), 0.13, 0.165, CASTAGNO * 0.9, spacchi=2, ascia=0.005, passo=0.045)
    for x in (19.1, 20.38):
        cavicchio(c, (x, y0 - 0.095, Z + 1.70), (0, -1, 0), 0.026, 0.018, CASTAGNO * 0.8)
    # legna nella nicchia
    r = c.caso
    for h in range(2):
        for i in range(5 - h):
            raggio = c.a_caso(0.055, 0.070)
            x = 19.215 + 0.155 * i + 0.075 * h
            ceppo(c, (x, y0 + 0.03 + c.a_caso(0, 0.05), Z + 0.068 + h * 0.122), (x + c.a_caso(-0.02, 0.02), y0 + 0.40, Z + 0.068 + h * 0.122), raggio, spaccato=r.random() < 0.3)
    # legna che arde: cinque ceppi a stella, le punte al centro
    fx, fy, fz = FUOCO
    for i, (a, l) in enumerate(((0.35, 0.34), (1.55, 0.27), (2.75, 0.33), (3.75, 0.36), (5.35, 0.36))):
        d = np.array([math.cos(a), math.sin(a) * 0.85, 0])
        ceppo(c, FUOCO + d * l + (0, 0, 0.040), FUOCO + d * 0.015 + (0, 0, 0.085 + 0.018 * (i % 3)), c.a_caso(0.034, 0.046), (0.16, 0.135, 0.12), (0.30, 0.24, 0.2), arso=True)
    # paiolo alla catena, a un gancio nella cappa
    px, py, pz = fx, fy, Z + 0.86
    tornito(c, [(0, 0), (0.035, 0.001), (0.068, 0.007), (0.098, 0.020), (0.123, 0.040), (0.140, 0.067), (0.149, 0.097), (0.149, 0.125), (0.143, 0.152), (0.134, 0.175), (0.128, 0.190), (0.133, 0.199), (0.140, 0.205), (0.142, 0.213), (0.132, 0.213), (0.120, 0.19), (0.132, 0.15), (0.13, 0.12), (0, 0.12)],
            lambda p: p + (px, py, pz), "ferro", (0.20, 0.185, 0.175), 64)
    t = np.linspace(0, math.pi, 17)
    filo(c, np.stack([px + 0.145 * np.cos(t), np.full(17, py), pz + 0.18 + 0.19 * np.sin(t)], 1), 0.006, "ferro", (0.14, 0.13, 0.12), 6)
    for i in range(17):
        z = pz + 0.385 + i * 0.044
        gira = (lambda p, z=z: p + (px, py, z)) if i % 2 else (lambda p, z=z: p[:, [1, 0, 2]] * (1, -1, 1) + (px, py, z))
        anello(c, np.zeros(3), 0.017, 0.0042, gira, "ferro", (0.15, 0.14, 0.13), 10, 5, 1.6)
    # la spranga dei pesci, sotto la trave, e quattro pesci appesi per la coda a testa in giù
    filo_grosso(c, [(19.18, 30.72, Z + 1.56), (20.27, 30.72, Z + 1.56)], [0.009, 0.009], "ferro", (0.16, 0.15, 0.14), 8)
    for i, x in enumerate((19.33, 19.47, 20.0, 20.13)):
        l = c.a_caso(0.30, 0.36)
        gira = c.a_caso(-0.5, 0.5)
        co, se = math.cos(gira), math.sin(gira)

        def appeso(p, x=x, l=l, co=co, se=se):
            q = np.stack([-p[:, 1], -(p[:, 2] - 0.07 * l), p[:, 0] - l * 0.96], 1)
            return np.stack([q[:, 0] * co - q[:, 1] * se + x, q[:, 0] * se + q[:, 1] * co + 30.72, q[:, 2] + Z + 1.47], 1)

        pesce(c, appeso, l, scaglie=True)
        affumica(c)
        filo(c, [(x, 30.72, Z + 1.565), (x + 0.005, 30.715, Z + 1.50), (x, 30.72, Z + 1.455)], 0.0028, k=5)
    sgabello(c, (18.62, 31.05, Z), 0.38, 0.165, gira=0.3)
    # il ferro murato nella cappa a cui si aggancia la catena
    filo_grosso(c, [(px - 0.52, py + 0.012, pz + 0.385 + 17 * 0.044), (B + 0.02, py + 0.012, pz + 0.385 + 17 * 0.044)], [0.011, 0.011], "ferro", (0.15, 0.14, 0.13), 8)


# ---------------------------------------------------------------- arredo

def posto_rete(c):
    """Cassapanca con il cuscino, la rete stesa sul palo dove la finestra la mostra in controluce, aghi e galleggianti."""
    x0, x1, y0, y1 = 14.45, 16.25, C + 0.03, C + 0.52
    for x in (x0 + 0.03, x1 - 0.03):
        for y in (y0 + 0.03, y1 - 0.03):
            trave_vera(c, (x, y, Z), (x, y, Z + 0.40), 0.06, 0.06, MIELE * 0.8, su=(1, 0, 0), spacchi=1, ascia=0.0015)
    for z in (0.05, 0.215):
        tavola(c, (x1 - x0 - 0.10, 0.026, 0.158), (x0 + 0.05, y1 - 0.03, Z + z), MIELE * 0.92, passo=0.14)
        for x in (x0 + 0.004, x1 - 0.03):
            tavola(c, (0.026, y1 - y0 - 0.08, 0.158), (x, y0 + 0.04, Z + z), MIELE * 0.9, passo=0.14, fibra=1)
    for i in range(3):
        w = (y1 - y0 + 0.05) / 3
        tavola(c, (x1 - x0 + 0.06, w - 0.004, 0.032), (x0 - 0.03, y0 - 0.01 + i * w, Z + 0.40), MIELE, passo=0.14)
    # cuscino: due teli cuciti e pieni di lana, schiacciati dove ci si siede
    n, m = 60, 20
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij")
    u, v = u.ravel(), v.ravel()
    gonfio = (np.clip(1 - np.abs(u) ** 7, 0, 1) * np.clip(1 - np.abs(v) ** 4, 0, 1)) ** 0.5
    piano = np.stack([(x0 + x1) / 2 + u * 0.86, (y0 + y1) / 2 + v * 0.235, np.zeros(n * m)], 1)
    grinze = onda(piano, 5, 0.16) * 0.004 + onda(piano * (1, 0.4, 1), 6, 0.07) * 0.002
    alto = gonfio * (0.075 - 0.022 * np.exp(-((u - 0.25) / 0.35) ** 2 - (v / 0.7) ** 2)) + grinze * gonfio
    for s, z in ((1, alto), (-1, np.zeros(n * m))):
        p = piano + np.stack([0 * u, 0 * u, Z + 0.448 + z - (0.012 * gonfio if s < 0 else 0)], 1)
        if s > 0:
            stoffa(c, p, n, m, (1.7, 0.47), LINO * (0.74, 0.71, 0.66))
    f = [(x0 + 0.05, y1 - 0.02), (x1 - 0.05, y1 - 0.02)]
    for x, y in f:  # legacci agli angoli
        t = np.linspace(0, 1, 6)
        filo(c, np.stack([x + 0.02 * np.sin(t * 5), y + 0.03 + 0.012 * t, Z + 0.45 - 0.16 * t], 1), 0.004, "panno", LINO * 0.9, 5)
    # palo appeso alle travi e rete
    py, pz = 27.55, Z + 2.44
    filo_grosso(c, np.stack([np.linspace(14.17, 16.40, 9), py + 0.01 * np.sin(np.arange(9) * 1.7), pz + 0.006 * np.cos(np.arange(9) * 2.1)], 1),
                0.030 + 0.003 * np.sin(np.arange(9) * 2.3), "legno", CASTAGNO * 1.15, 12, 0.002)
    vicina = min(TRAVI, key=lambda y: abs(y - py))
    for x in (14.42, 16.12):
        ritorta(c, [(x, vicina, Z + H - 0.255), (x, (vicina + py) / 2 + 0.015, Z + H - 0.36), (x, py + 0.02, pz + 0.04)], 0.010)
        nodo(c, (x, py, pz), (1, 0, 0), 0.036, 0.010, 3)
        a = np.linspace(0, 2 * math.pi, 21)
        ritorta(c, np.stack([np.full(21, x), vicina + 0.108 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.5, Z + H - 0.125 + 0.139 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.5], 1), 0.010)

    def stende(u, v):
        x = 14.38 + 1.68 * u
        cade_ = 1.86 * v
        dietro = -0.95 * np.sin(np.clip(v, 0, 1) * math.pi / 2) ** 2.2  # il lembo è posato sul grembo della panca
        piega = 0.05 * np.sin(u * 15 + v * 2) * v + 0.02 * np.sin(u * 37 + 1) * v
        stretta = 1 - 0.10 * np.sin(v * math.pi)
        z = pz - 0.03 - cade_ * (1 - 0.0 * v) + 0.10 * np.sin(u * math.pi) * v * -1
        z = np.maximum(z, Z + 0.56 + 0.012 * np.sin(u * 40) + 0.02 * np.sin(v * 50))
        return np.stack([15.22 + (x - 15.22) * stretta, py + dietro + piega, z], -1)

    rete_appesa(c, stende, 1.75, 2.0, 0.082, 0.0036)
    v = np.linspace(0, 1, 60)
    for u0 in (0.0, 1.0):  # le due cimose
        filo(c, stende(0 * v + u0, v), 0.0055, colore=CORDA * 0.8)
    filo(c, stende(v, 0 * v + 1.0), 0.0065, colore=CORDA * 0.8)
    for i, u in enumerate(np.linspace(0.02, 0.98, 15)):
        q = stende(np.array([u]), np.array([0.0]))[0]
        nodo(c, (q[0], py, pz), (1, 0, 0), 0.0335, 0.0045, 2, CORDA * 0.9)
    # cesta dei galleggianti
    cx, cy = 14.44, 27.02
    cesta(c, lambda p: p + (cx, cy, Z), 0.21, 0.27, 14, CORDA * 0.95, fine=2)
    for i, (x, y, z) in enumerate(((0.07, 0.05, 0.24), (-0.08, 0.04, 0.24), (0.0, -0.09, 0.25), (0.01, 0.01, 0.35), (0.10, -0.08, 0.23), (-0.10, -0.07, 0.22))):
        r = c.a_caso(0.060, 0.072)
        t = np.linspace(-math.pi / 2, math.pi / 2, 11)
        o = np.array([cx + x, cy + y, Z + z])
        tornito(c, np.stack([np.cos(t) * r, np.sin(t) * r * 0.92], 1), lambda p, o=o: p + o, "legno", MIELE * c.a_caso(0.95, 1.2), 18)
        a = np.linspace(0, 2 * math.pi, 15)
        filo(c, np.stack([np.cos(a) * 0.024, np.full(15, 0.004), np.sin(a) * 0.026 + r + 0.012], 1) + o, 0.0045, k=5)
    # sei aghi da rete appesi alla loro tavoletta
    trave_vera(c, (A + 0.025, 26.78, Z + 1.44), (A + 0.025, 27.66, Z + 1.44), 0.035, 0.13, CASTAGNO * 1.05, spacchi=1, ascia=0.0015)
    for i in range(6):
        y, l = 26.89 + i * 0.133, c.a_caso(0.21, 0.26)
        cavicchio(c, (A + 0.045, y, Z + 1.455), (1, 0, 0.25), 0.006, 0.035, MIELE)
        ago_da_rete(c, (A + 0.062, y, Z + 1.452), l)


def ago_da_rete(c, dove, lungo):
    """La navetta che porta il filo: punta, finestra con la linguetta, coda a forchetta. È piatta, non tonda."""
    d = np.asarray(dove, float)
    col = MIELE * c.a_caso(0.9, 1.15)
    storto = c.a_caso(-0.06, 0.06)

    def lista(bordo_a, bordo_b):
        """Nastro spesso 4 mm fra due profili (y, z)."""
        a, b = np.asarray(bordo_a, float), np.asarray(bordo_b, float)
        n = len(a)
        q = np.concatenate([np.c_[np.full(n, x), v] for x in (0.002, -0.002) for v in (a, b)])
        q[:, 1] += q[:, 2] * storto
        f = []
        for i in range(n - 1):
            f += [[i, i + 1, n + i + 1, n + i], [2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1], [i, 2 * n + i, 2 * n + i + 1, i + 1], [n + i, n + i + 1, 3 * n + i + 1, 3 * n + i]]
        f = np.array(f)
        c.aggiungi("tavole", q * (1, 1, -1) + d, f, q[f][:, :, 1:], col, False)

    l, m = lungo, 0.016
    lista([(-m * 0.9, 0), (-m, l * 0.12), (-m, l * 0.42)], [(-m * 0.35, 0), (-m * 0.1, l * 0.10), (0, l * 0.42)])
    lista([(m * 0.35, 0), (m * 0.1, l * 0.10), (0, l * 0.42)], [(m * 0.9, 0), (m, l * 0.12), (m, l * 0.42)])
    lista([(-m, l * 0.42), (-m, l * 0.6), (-m, l * 0.78), (-m * 0.62, l * 0.9)], [(-m * 0.55, l * 0.42), (-m * 0.55, l * 0.6), (-m * 0.5, l * 0.78), (-m * 0.15, l * 0.86)])
    lista([(m * 0.55, l * 0.42), (m * 0.55, l * 0.6), (m * 0.5, l * 0.78), (m * 0.15, l * 0.86)], [(m, l * 0.42), (m, l * 0.6), (m, l * 0.78), (m * 0.62, l * 0.9)])
    lista([(-m * 0.62, l * 0.86), (-m * 0.35, l * 0.95), (0, l)], [(m * 0.62, l * 0.86), (m * 0.35, l * 0.95), (0, l)])
    lista([(-m * 0.18, l * 0.42), (-m * 0.12, l * 0.70)], [(m * 0.18, l * 0.42), (m * 0.12, l * 0.70)])
    a = np.linspace(0, 2 * math.pi * 6, 60)  # filo avvolto attorno alla linguetta
    filo(c, np.stack([0.005 * np.sin(a), m * 0.75 * np.cos(a), -l * (0.10 + 0.30 * a / a[-1])], 1) + d, 0.0012, "corda", CORDA, 3)


def letto(c):
    """Il letto chiuso: si dorme al caldo e al buio, le provviste nei cassetti, le ceste sul tetto."""
    x1, y0 = 15.45, 30.0
    for x, y in ((x1 - 0.02, y0 + 0.05), (x1 - 0.02, D - 0.05), (A + 0.05, y0 + 0.05)):
        trave_vera(c, (x, y, Z), (x, y, Z + 2.34), 0.10, 0.10, CASTAGNO * 1.05, su=(1, 0, 0), spacchi=2, ascia=0.003)
    for a, b in (((x1 - 0.02, y0 - 0.03, Z + 2.36), (x1 - 0.02, D, Z + 2.36)), ((A, y0 + 0.03, Z + 2.36), (x1 + 0.06, y0 + 0.03, Z + 2.36)),
                 ((x1 - 0.02, y0, Z + 0.52), (x1 - 0.02, D, Z + 0.52)), ((A, y0 + 0.03, Z + 0.52), (x1 + 0.03, y0 + 0.03, Z + 0.52)), ((A, y0 + 0.03, Z + 0.05), (x1 + 0.03, y0 + 0.03, Z + 0.05)),
                 ((x1 - 0.02, y0, Z + 0.05), (x1 - 0.02, D, Z + 0.05))):
        trave_vera(c, a, b, 0.10 if a[2] > Z + 1 else 0.085, 0.13 if a[2] > Z + 1 else 0.09, CASTAGNO * 1.05, spacchi=2, ascia=0.003)
        for q in (np.array(a) + (np.array(b) - a) * 0.04, np.array(a) + (np.array(b) - a) * 0.96):
            fuori = np.array((0, -1.0, 0)) if a[0] < 15 else np.array((1.0, 0, 0))
            cavicchio(c, q + fuori * 0.05, fuori, 0.013, 0.008)
    n = 9
    for i in range(n):  # fianco di tavole verticali, pieno fino al tetto
        w = (x1 - 0.06 - A) / n
        tavola(c, (w - 0.004, 0.026, 1.76), (A + i * w, y0 + 0.03, Z + 0.56), CASTAGNO * 1.08, passo=0.3, fibra=2)
        tavola(c, (w - 0.004, 0.026, 0.42), (A + i * w, y0 + 0.03, Z + 0.09), CASTAGNO * 1.0, passo=0.3, fibra=2)
    for i in range(7):  # tetto
        w = (D - y0) / 7
        tavola(c, (x1 - A, w - 0.004, 0.028), (A, y0 + i * w, Z + 2.415), CASTAGNO * 1.1, passo=0.3)
    c.aggiungi("legno", [(A + 0.01, y0 + 0.06, Z + 2.40), (x1, y0 + 0.06, Z + 2.40), (x1, D, Z + 2.40), (A + 0.01, D, Z + 2.40)], [[3, 2, 1, 0]], [[(0, 0), (1.3, 0), (1.3, 2), (0, 2)]], CASTAGNO * 0.8, False)
    for y in (30.12, 31.10):  # cassetti
        tavola(c, (0.028, 0.86, 0.345), (x1 - 0.005, y, Z + 0.115), MIELE * 0.95, passo=0.12, fibra=1)
        for dz in (0.115, 0.445):
            tavola(c, (0.012, 0.86, 0.022), (x1 + 0.018, y, Z + dz - (0.022 if dz > 0.2 else 0) + 0.0), MIELE * 0.82, passo=0.3, fibra=1)
        q = np.array([x1 + 0.026, y + 0.43, Z + 0.31])
        tornito(c, [(0.030, 0), (0.028, 0.006), (0.012, 0.009), (0, 0.010)], lambda p: p[:, [2, 0, 1]] + q, "ferro", (0.17, 0.16, 0.15), 14)
        a = np.linspace(0, 2 * math.pi, 21)
        filo(c, np.stack([0.016 + 0.004 * np.cos(a), np.sin(a) * 0.044, -0.040 + np.cos(a) * 0.044], 1) + q, 0.0065, "ferro", (0.16, 0.15, 0.14), 6)
    # materasso
    u, v = np.meshgrid(np.linspace(0, 1, 24), np.linspace(0, 1, 34), indexing="ij")
    u, v = u.ravel(), v.ravel()
    p = np.stack([A + 0.04 + u * 1.22, y0 + 0.07 + v * (D - y0 - 0.10), np.zeros(len(u))], 1)
    bordo = np.clip(np.minimum(np.minimum(u, 1 - u) * 1.22, np.minimum(v, 1 - v) * 2) / 0.09, 0, 1)
    p[:, 2] = Z + 0.57 + 0.13 * np.sqrt(1 - (1 - bordo) ** 2) + onda(p, 31, 0.4) * 0.006 - 0.02 * np.exp(-((v - 0.4) / 0.25) ** 2 - ((u - 0.5) / 0.3) ** 2)
    stoffa(c, p, 24, 34, (1.22, 2.0), LINO * 0.95)
    c_mat = ([tuple(q - (0, 0, 0.0)) for q in p], [(i * 34 + j, (i + 1) * 34 + j, (i + 1) * 34 + j + 1, i * 34 + j + 1) for i in range(23) for j in range(33)])
    # guanciale contro il muro in fondo
    n, m = 26, 18
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij")
    u, v = u.ravel(), v.ravel()
    g = (np.clip(1 - u ** 4, 0, 1) * np.clip(1 - v ** 4, 0, 1)) ** 0.6
    for s in (1, -1):
        q = np.stack([A + 0.66 + u * 0.40 * (1 - 0.06 * v * v), D - 0.30 + v * 0.21 * (1 - 0.06 * u * u), Z + 0.755 + s * g * 0.062], 1)
        q[:, 2] += onda(q, 8, 0.14) * 0.006 * g - 0.025 * np.exp(-(u / 0.4) ** 2 - (v / 0.6) ** 2) * (s > 0)
        prima = {k: len(w) for k, w in c.parti.items()}
        stoffa(c, q, n, m, (0.8, 0.42), LINO * 1.08)
        if s < 0:
            rigira(c, prima)
    # coperta blu lasciata cadere sul materasso, un lembo oltre la sponda
    n, m = 46, 40
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    p = np.stack([A + 0.06 + u.ravel() * 1.52, y0 + 0.10 + v.ravel() * 1.22, Z + 0.80 + 0.03 * np.sin(u.ravel() * 9 + v.ravel() * 6)], 1)
    f = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]
    sponda = scatola_urto(x1 - 0.07, x1 + 0.045, y0 - 0.02, D, Z + 0.35, Z + 0.565)
    q = cade(p, f, urti=[c_mat, sponda], fotogrammi=70, rigida=1.2)
    righe = lambda g, col: col * np.where((np.abs(g[:, 1:] - 1.08) < 0.035) | (np.abs(g[:, 1:] - 0.98) < 0.012), 1.9, 1.0)
    stoffa(c, q, n, m, (1.52, 1.22), (0.40, 0.50, 0.60), righe)
    # tenda ocra raccolta di lato: anelli di legno su un'asta
    asta = [(x1 - 0.02, y0 + 0.10, Z + 2.24), (x1 - 0.02, D - 0.10, Z + 2.24)]
    filo_grosso(c, asta, [0.013, 0.013], "legno", CASTAGNO, 9)
    n, m = 64, 30
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij")
    u, v = u.ravel(), v.ravel()
    fase = u * 2 * math.pi * 7.5
    amp = 0.030 + 0.016 * v + 0.010 * np.sin(u * 17)
    p = np.stack([x1 - 0.02 + amp * np.sin(fase) + 0.012 * v * np.sin(u * 9 + 2), D - 0.12 - (0.60 + 0.10 * v ** 2 + 0.02 * np.sin(v * 3)) * u + 0.010 * np.cos(fase * 2) * v,
                  Z + 2.19 - 1.60 * v - 0.012 * np.cos(fase) * (1 - v)], 1)
    p += onda(p, 4, 0.35)[:, None] * (0.006, 0.004, 0) * v[:, None]
    stoffa(c, p, n, m, (1.6, 1.6), OCRA)
    for i in range(8):
        y = D - 0.12 - 0.60 * (i * 2 + 0.5) / 15
        anello(c, np.zeros(3), 0.021, 0.0045, lambda p, y=y: p[:, [0, 1, 2]] + (x1 - 0.02, y, Z + 2.232), "legno", CASTAGNO * 0.8, 14, 6)
    for x, y, r, h in ((14.42, 30.85, 0.21, 0.24), (14.98, 30.62, 0.19, 0.22), (14.5, 31.45, 0.16, 0.17)):
        cesta(c, lambda p, x=x, y=y: p + (x, y, Z + 2.443), r, h, 13, CORDA * c.a_caso(0.9, 1.05), fine=1)


def culla(c):
    """Pende dalla trave vicino al fuoco: chi ripara la rete la spinge con il piede."""
    kx, ky, z = 18.35, 30.75, Z + 0.86
    trave_y = min(TRAVI, key=lambda y: abs(y - ky))
    r, l = 0.25, 0.86
    n = 7
    for i in range(n):  # doghe curve, sovrapposte come il fasciame di una barca
        a0, a1 = math.pi * (1.03 + 0.94 * i / n), math.pi * (1.03 + 0.94 * (i + 1) / n)
        corda = r * (a1 - a0) + 0.010

        def porta(p, a0=a0, corda=corda):
            a = a0 + p[:, 1] / r
            q = r - 0.010 + p[:, 2] + 0.007 * (p[:, 1] / corda)
            gonfio = 1 - 0.07 * ((p[:, 0] / l * 2 - 1) ** 2)
            return np.stack([kx + np.cos(a) * q * gonfio, ky - l / 2 + p[:, 0], z + 0.26 + np.sin(a) * q * gonfio], 1)

        blocco(c, "tavole", (l, corda, 0.014), porta, 0.004, 0.035, 0.0004, 0.0008, MIELE * c.a_caso(0.92, 1.12), fibra=0)
    for y, s in ((ky - l / 2 + 0.03, -1), (ky + l / 2 - 0.03, 1)):  # testate tagliate a mezzaluna
        a = np.linspace(math.pi, 2 * math.pi, 25)
        arco = np.stack([np.cos(a) * r * 0.955, np.sin(a) * r * 0.955 + 0.26], 1)
        cima = np.stack([np.linspace(r * 0.955, -r * 0.955, 13), 0.26 + 0.075 * np.sin(np.linspace(0, math.pi, 13)) ** 0.7], 1)
        orlo = np.concatenate([arco, cima[1:-1]])
        mezzo = np.array([[0, 0.16]])
        k = len(orlo)
        for t, v in ((0.012, 1), (-0.012, -1)):
            q = np.concatenate([orlo, orlo * 0.5 + mezzo * 0.5, mezzo])
            q = np.stack([kx + q[:, 0], np.full(len(q), y + t), z + q[:, 1]], 1)
            f4 = np.array([[j, (j + 1) % k, k + (j + 1) % k, k + j] for j in range(k)])
            f3 = np.array([[k + j, k + (j + 1) % k, 2 * k] for j in range(k)])
            for f in (f4, f3):
                f = f if v < 0 else f[:, ::-1]
                c.aggiungi("tavole", q, f, q[f][:, :, [2, 0]], MIELE * 0.95, False)
        q = np.concatenate([np.stack([kx + orlo[:, 0], np.full(k, y + t), z + orlo[:, 1]], 1) for t in (0.012, -0.012)])
        f = np.array([[j, k + j, k + (j + 1) % k, (j + 1) % k] for j in range(k)])
        c.aggiungi("tavole", q, f, np.tile([(0, 0), (0.024, 0), (0.024, 0.03), (0, 0.03)], (k, 1, 1)), MIELE * 0.8)
    for s in (-1, 1):
        tavola(c, (0.026, l + 0.02, 0.05), (kx + s * r * 0.95 - 0.013, ky - l / 2 - 0.01, z + 0.245), MIELE, passo=0.1, fibra=1)
        for y in (ky - l / 2 + 0.07, ky + l / 2 - 0.07):
            q = np.array([kx + s * r * 0.95, y, z + 0.27])
            cima = np.array([kx + s * 0.03, trave_y + (0.02 if y > ky else -0.02), Z + H - 0.27])
            t = np.linspace(0, 1, 14)[:, None]
            ritorta(c, q + (0, 0, 0.03) + (cima - q - (0, 0, 0.03)) * t, 0.0105)
            nodo(c, q + (0, 0, 0.035), cima - q, 0.017, 0.009, 3)
            a = np.linspace(0, 2 * math.pi, 17)
            ritorta(c, np.stack([np.cos(a) * 0.024, 0 * a, np.sin(a) * 0.040 - 0.004], 1) + q, 0.009)
    for dx in (-0.03, 0.03):  # il giro sulla trave
        a = np.linspace(0, 2 * math.pi, 29)
        ritorta(c, np.stack([np.full(29, kx + dx), trave_y + 0.110 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.45, Z + H - 0.125 + 0.145 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.45], 1), 0.0105)
    nodo(c, (kx, trave_y, Z + H - 0.29), (1, 0, 0), 0.026, 0.0105, 4)
    # lenzuolo di lino morbido dentro, lasciato cadere nella culla
    n, m = 34, 40
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij")
    u, v = u.ravel(), v.ravel()
    p = np.stack([kx + u * 0.205, ky + v * 0.375, z + 0.235 + 0.0 * u], 1)
    p[:, 2] += 0.022 * (1 - u ** 4) * (1 - v ** 6) + onda(p, 21, 0.2) * 0.010 + 0.010 * np.sin(v * 14 + 1.5 * np.sin(u * 3)) * (1 - u ** 2)
    stoffa(c, p, n, m, (0.41, 0.75), LINO * 1.05)
    p2 = np.stack([kx + u * 0.21, ky - 0.10 + v * 0.27, z + 0.275 + 0.045 * (1 - u ** 4) * (1 - np.abs(v) ** 5) ** 0.5 + 0.0 * u], 1)
    p2[:, 2] += onda(p2, 23, 0.11) * 0.006 + 0.014 * np.sin(u * 5 + v * 9 + 0.8 * np.sin(v * 5)) * (1 - u ** 4)
    righe = lambda g, col: np.where((np.abs(g[:, 1:] - 0.45) < 0.016) | (np.abs(g[:, 1:] - 0.41) < 0.008), (0.30, 0.38, 0.46), col)
    stoffa(c, p2, n, m, (0.42, 0.54), LINO * 0.92, righe)


def tavolo(c):
    """Il piano sotto la finestra piccola si ribalta contro il muro quando serve spazio."""
    x0, x1 = 18.55, 20.35
    w = 0.70 / 3
    for i in range(3):
        tavola(c, (x1 - x0 + c.a_caso(-0.015, 0.015), w - 0.004, 0.048), (x0, C + 0.03 + i * w, Z + 0.742), MIELE * 0.98, passo=0.12, conca=0.0015)
    for x in (18.80, 20.10):
        trave_vera(c, (x, C + 0.05, Z + 0.715), (x, C + 0.66, Z + 0.715), 0.065, 0.055, MIELE * 0.85, spacchi=1, ascia=0.002)
        trave_vera(c, (x, C + 0.035, Z + 0.24), (x, C + 0.035, Z + 0.74), 0.065, 0.06, MIELE * 0.82, su=(1, 0, 0), spacchi=1, ascia=0.002)
        trave_vera(c, (x, C + 0.06, Z + 0.32), (x, C + 0.52, Z + 0.69), 0.055, 0.055, MIELE * 0.85, spacchi=1, ascia=0.002)
        cavicchio(c, (x - 0.033, C + 0.47, Z + 0.655), (-1, 0, 0), 0.010, 0.008)
    for x, dy, g in ((18.8, 0.92, 0.2), (19.45, 1.05, 0.9), (20.08, 0.90, 0.5)):
        sgabello(c, (x, C + dy, Z), 0.43, 0.165, gira=g)
    z = Z + 0.79
    for x, y in ((18.88, 0.47), (19.52, 0.55), (20.02, 0.44)):
        ciotola(c, lambda p, x=x, y=y: p + (x, C + y, z), c.a_caso(0.085, 0.10), 0.058, (0.62, 0.42, 0.27))
    brocca(c, (19.28, C + 0.24, z), 0.25, 0.082, 0.040, (0.58, 0.51, 0.42), 2, 0.4)
    # pane e coltello: si mangia davvero qui
    t = np.linspace(-math.pi / 2, math.pi / 2, 13)
    pane = np.stack([np.cos(t) * 0.085, np.maximum(np.sin(t) * 0.055, -0.018) + 0.018], 1)
    tornito(c, pane, lambda p: p * (1.25, 0.9, 1) + (19.80, C + 0.24, z) + (0, 0, 0), "coccio", (0.70, 0.46, 0.24), 26, np.stack([(0.62, 0.39, 0.19)] * 7 + [(0.74, 0.52, 0.28)] * 3 + [(0.80, 0.62, 0.40)] * 3))


def parete_est(c):
    """Stoviglie a portata del fuoco, acqua dolce sulla pietra fresca."""
    tinte = ((0.62, 0.31, 0.18), (0.74, 0.68, 0.57), (0.55, 0.25, 0.14), (0.66, 0.36, 0.21), (0.70, 0.60, 0.46))
    for r, q in enumerate((1.30, 1.70)):
        tavola(c, (0.23, 1.44, 0.034), (B - 0.225, 28.18, Z + q), CASTAGNO * 1.1, passo=0.12, fibra=1)
        for y in (28.42, 29.38):
            trave_vera(c, (B + 0.02, y, Z + q - 0.13), (B - 0.17, y, Z + q - 0.012), 0.04, 0.045, CASTAGNO, spacchi=0, ascia=0.0015)
        for i in range(5):
            k = (i * 2 + r * 3) % 5
            brocca(c, (B - 0.115, 28.34 + i * 0.28 + c.a_caso(-0.02, 0.02), Z + q + 0.034), c.a_caso(0.19, 0.25), c.a_caso(0.068, 0.082), c.a_caso(0.034, 0.042), tinte[k], 1 + (i + r) % 2, c.a_caso(1.0, 2.2))
    blocco(c, "pietra", (0.52, 1.06, 0.48), (B - 0.53, 28.28, Z + 0.0), 0.035, 0.07, 0.006, 0.010, tinta_pietra(c, 0.86))
    brocca(c, (20.23, 28.62, Z + 0.475), 0.50, 0.185, 0.10, (0.66, 0.34, 0.20), 2, 1.3, 36, smalto=(0.70, 0.62, 0.50))
    secchio(c, (20.22, 29.08, Z + 0.475))


def mantelle(c):
    """Tele cerate appese a sgocciolare sopra la vaschetta di pietra, a un passo dalla porta."""
    trave_vera(c, (A + 0.025, 28.12, Z + 1.77), (A + 0.025, 29.60, Z + 1.77), 0.045, 0.10, CASTAGNO * 1.1, spacchi=1, ascia=0.002)
    pioli = [28.24 + i * 0.247 for i in range(6)]
    for y in pioli:
        cavicchio(c, (A + 0.045, y, Z + 1.775), (1, 0, 0.18), 0.013, 0.085, MIELE)
        tornito(c, [(0.0, 0), (0.017, 0.003), (0.019, 0.011), (0.012, 0.018), (0, 0.020)], lambda p, y=y: p[:, [2, 0, 1]] + (A + 0.122, y, Z + 1.791), "legno", MIELE, 12)
    for i, (y, col) in enumerate(((pioli[0] + 0.03, OCRA), (pioli[2], OCRA * (1.06, 0.98, 0.9)), (pioli[4] + 0.03, LINO))):
        n, m = 88, 40
        u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m), indexing="ij")
        u, v = u.ravel(), v.ravel()
        s = 40 + i
        largo = (0.045 + 0.150 * liscia(0, 0.75, v) ** 0.8 + 0.015 * v) * (1 + 0.05 * np.sin(v * 5 + i))
        pieghe = 3.4 + 0.5 * i
        f = u * math.pi * pieghe + 0.9 * onda(np.stack([u * 0.6, v * 0.25, 0 * u], 1), s, 0.8) + i
        punta = np.sin(f) * 0.5 + 0.5
        fondo_ = liscia(0.02, 0.5, v)
        x = 0.030 + (0.050 + 0.045 * (1 - u ** 2)) * (0.55 + 0.45 * fondo_) * (0.35 + 0.65 * punta ** 0.8) + 0.05 * (1 - u ** 2) * np.exp(-((v - 0.10) / 0.16) ** 2)
        yy = y + largo * (u + 0.035 * np.cos(f) * fondo_) + 0.012 * np.sin(v * 4 + i * 2) * v
        z = Z + 1.755 - (0.98 + 0.05 * (i == 1)) * v - 0.030 * (1 - np.cos(f)) * 0.5 * v ** 4 - 0.035 * np.abs(u) ** 1.5 * (1 - v) - 0.02 * v * np.abs(u) + 0.022 * onda(np.stack([u, 0 * u, 0 * u], 1), s + 5, 0.9) * v ** 3
        q = np.stack([A + x, yy, z], 1)
        q += onda(q * (1, 1, 0.5), s + 9, 0.16)[:, None] * (0.005, 0.002, 0.0)
        stoffa(c, q, n, m, (1.6, 1.0), col, lambda g, k: k * (1 - 0.30 * liscia(0.72, 1.0, g[:, 1:] + 0.05 * np.sin(g[:, :1] * 21))), rovescia=True)
        # cappuccio floscio che ricade davanti
        n, m = 26, 16
        u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m), indexing="ij")
        u, v = u.ravel(), v.ravel()
        s = np.sin(v * math.pi) ** 0.7
        grinza = np.cos(u * 7 + i) * 0.010 * s + 0.012 * np.sin(v * 9 + u * 2 + i)
        p = np.stack([A + 0.085 + 0.050 * s * np.cos(u * 1.5) ** 1.5 + 0.035 * v + grinza, y + np.sin(u * 1.45) * (0.022 + 0.075 * v ** 0.8) + 0.012 * v, Z + 1.80 - (0.30 - 0.07 * np.abs(u) ** 2) * v], 1)
        p += onda(p, 40 + i, 0.09)[:, None] * (0.006, 0.004, 0.003)
        stoffa(c, p, n, m, (0.5, 0.35), col * 0.97, rovescia=True)
        anello(c, np.zeros(3), 0.018, 0.004, lambda p, y=y: p + (A + 0.095, y, Z + 1.785), "panno", col * 0.8, 12, 5)
    # vaschetta scavata in una lastra, con il beccuccio verso le pietre
    x1, y0, y1 = A + 0.36, 28.12, 29.60
    n, m = 14, 40
    for a, b, g, h in ((A + 0.0, A + 0.045, y0, y1), (x1 - 0.045, x1, y0, y1), (A + 0.045, x1 - 0.045, y0, y0 + 0.05), (A + 0.045, x1 - 0.045, y1 - 0.05, y1)):
        blocco(c, "pietra", (b - a, h - g, 0.095), (a, g, Z - 0.01), 0.014, 0.07, 0.003, 0.004, tinta_pietra(c, 0.72))
    blocco(c, "pietra", (x1 - A - 0.08, y1 - y0 - 0.09, 0.05), (A + 0.04, y0 + 0.045, Z - 0.01), 0.006, 0.07, 0.003, 0.004, (0.55, 0.52, 0.48))


def sporca(o):
    """Fuliggine, cenere, umido e unto secondo il posto; nell'alfa del colore va il bagnato (0 = fradicio, 1 = asciutto)."""
    m = o.data
    n = len(m.vertices)
    p = np.empty(n * 3)
    m.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    c = np.empty(n * 4)
    tinta = m.color_attributes["Color"]
    tinta.data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    macchia = onda(p, 91, 0.45) * 0.5 + onda(p, 92, 0.16) * 0.3
    mat = np.zeros(n, int)
    for f in m.polygons:
        for i in f.vertices:
            mat[i] = f.material_index
    nomi = np.array([q.name.split(".")[0] for q in m.materials])[mat]
    # fuliggine: dentro il focolare, più fitta sopra la fiamma e sul fondo
    v = p - SPIGOLO
    dentro = (v[:, 0] > 19.17) & (v[:, 0] < np.where(v[:, 1] > 30.82, 20.6, 20.28)) & (v[:, 1] > 30.56) & (p[:, 2] > Z + 0.36) & (p[:, 2] < Z + 1.70)
    d = p - FUOCO
    sale = np.exp(-(np.hypot(d[:, 0], np.maximum(0, -d[:, 1]) * 0.6) / (0.62 + 0.25 * np.clip(d[:, 2], 0, 2))) ** 2)
    nero = np.where(dentro & np.isin(nomi, ("pietra", "calce")), np.clip(0.30 + sale * 0.72 + macchia * np.where(nomi == "calce", 0.07, 0.30), 0, 0.975), 0)
    # fuoco pulito: subito dietro la fiamma la pietra brucia chiara
    nero *= 1 - 0.40 * np.exp(-(np.hypot(d[:, 0], d[:, 2] - 0.18) / 0.16) ** 2)
    # sbuffo scuro sul bordo della cappa e sulla trave
    bordo = (v[:, 1] < 30.62) & (v[:, 1] > 30.3) & (np.abs(v[:, 0] - 19.75) < 0.75) & (p[:, 2] > Z + 1.45) & (p[:, 2] < Z + 2.6)
    nero = np.maximum(nero, np.where(bordo & np.isin(nomi, ("calce", "legno")), np.exp(-((v[:, 0] - 19.72) / 0.34) ** 2) * liscia(0, 1, 1 - (p[:, 2] - Z - 1.55) / 0.85) * np.clip(0.20 + 0.25 * macchia, 0, 1), 0))
    nero = np.clip(nero, 0, 0.975)[:, None]
    c[:, :3] = c[:, :3] * (1 - nero) + np.array([0.012, 0.0095, 0.008]) * nero
    # i ceppi nel fuoco: carbone dove le punte si incrociano, legno ancora bruno verso le teste
    arde = np.where(np.isin(nomi, ("corteccia", "legno", "tavole", "testa")) & (p[:, 2] > Z + 0.40) & (p[:, 2] < Z + 0.56) & dentro,
                    np.clip(1.25 - np.hypot(d[:, 0], d[:, 1]) / 0.36 + macchia * 0.35, 0, 1), 0)[:, None]
    c[:, :3] = c[:, :3] * (1 - 0.985 * arde) + np.array([0.006, 0.005, 0.0045]) * arde
    # il fondo del paiolo è nero di fumo: non fa da specchio alla fiamma
    fondo = np.where((nomi == "ferro") & (np.hypot(d[:, 0], d[:, 1]) < 0.17), 1 - liscia(Z + 0.89, Z + 0.97, p[:, 2]), 0)[:, None]
    c[:, :3] *= 1 - 0.25 * fondo
    # cenere chiara sul piano attorno ai ceppi
    cenere = np.where((nomi == "pietra") & (p[:, 2] > Z + 0.38) & (p[:, 2] < Z + 0.42), np.exp(-(np.hypot(d[:, 0], d[:, 1]) / (0.26 + 0.06 * macchia)) ** 4), 0)[:, None] * 0.75
    c[:, :3] = c[:, :3] * (1 - cenere) + np.array([0.42, 0.39, 0.36]) * cenere
    # bagnato: le lastre fra la porta e le assi, la vaschetta
    lastre = (nomi == "pietra") & (p[:, 2] < Z + 0.03) & (p[:, 1] < PIETRE)
    porta = np.exp(-(((p[:, 0] - 17.4) / 1.5) ** 2 + ((p[:, 1] - 26.3) / 1.3) ** 2))
    umido = np.where(lastre, np.clip(porta * 1.3 + macchia * 0.55 - 0.25, 0, 1), 0)
    vasca = (nomi == "pietra") & (p[:, 0] < A + 0.33) & (np.abs(p[:, 1] - 29.21) < 0.70) & (p[:, 2] < Z + 0.07)
    umido = np.maximum(umido, np.where(vasca, 0.9, 0))
    c[:, :3] *= (1 - 0.42 * umido)[:, None]
    # assi: più chiare e lisce dove si cammina, grigie contro i muri
    if True:
        assi = (nomi == "assi") & (p[:, 2] < Z + 0.004) & (p[:, 1] > PIETRE)
        passi = usura(p) / 0.006
        c[:, :3] *= np.where(assi, 0.80 + 0.26 * passi + 0.08 * macchia, 1)[:, None]
        umido = np.maximum(umido, np.where(assi, 0.25 * passi, 0))
    c[:, 3] = 1 - umido
    tinta.data.foreach_set("color", np.clip(c, 0, 1).ravel())


PARTI = {"Struttura": (pavimento, soffitto, muri, infissi, scala), "Focolare": (lambda c: al_suo_posto(c, focolare, SPIGOLO, alza=True),),
         "Arredo": (posto_rete, lambda c: al_suo_posto(c, letto, (-0.15, 1.5, 0)), culla, tavolo, lambda c: al_suo_posto(c, parete_est, (0.15, 0.55, 0)),
                    lambda c: al_suo_posto(c, mantelle, (-0.15, 0.35, 0)))}


def fuori():
    """La terrazza e il muro di facciata: non si esportano, ma la luce che entra ci ha già rimbalzato sopra."""
    c = Cantiere(1)
    for p in ([(6, 19.4, Z - 0.03), (30, 19.4, Z - 0.03), (30, Y0 + 0.1, Z - 0.03), (6, Y0 + 0.1, Z - 0.03)],):
        c.aggiungi("pietra", p, [[0, 1, 2, 3]], np.array([p])[:, :, :2], (0.95, 0.92, 0.88), False)
    return c.finisci("Fuori")


def costruisci(solo=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fatti = []
    for i, (nome, pezzi) in enumerate(PARTI.items()):
        if solo and nome not in solo:
            continue
        c = Cantiere(500 + i)
        for f in pezzi:
            f(c)
        raddrizza(c)
        o = c.finisci("Casa" + nome)
        pesa_normali(o)
        sporca(o)
        fatti.append(o)
        print(f"{o.name}: {len(o.data.vertices)} punti, {sum(len(p.vertices) - 2 for p in o.data.polygons)} triangoli", flush=True)
    return fatti


if __name__ == "__main__":
    costruisci()
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
    if len(sys.argv) > 2:
        bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
