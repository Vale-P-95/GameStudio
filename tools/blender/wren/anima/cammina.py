"""Porta una falcata catturata dal vero sullo scheletro di Wren e la chiude in un ciclo.

    python3 cammina.py cattura.bvh inizio fine rig.blend uscita.blend [cammina|corre]

La cattura decide tempi e pesi; l'appoggio e' ricostruito sullo scarpone vero: tallone, pianta, avampiede, punta.
Ogni segnale diventa una somma di poche onde, quindi il ciclo si chiude senza scatto a qualunque frequenza.
Coordinate di Blender: Wren guarda verso -Y, la sua sinistra e' +X.
"""

import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bvh  # noqa: E402
import mani as M  # noqa: E402
import scheletro as S  # noqa: E402
import tocca_corpo  # noqa: E402
from mani import giro_su_osso, ruota_su  # noqa: E402

CMU = 0.05644  # metri per unita' nei BVH della raccolta CMU
FPS = 60
CAMBIO = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)  # Y in alto -> Z in alto, avanti = -Y

MANI = M.Mani()

# Rifinitura a mano sopra la cattura. Gradi e metri per Wren alto 1,80 m.
REGOLE = {
    "falcata": 0.90,  # l'attore cammina a ginocchia piegate: passo un poco piu' corto e bacino piu' alto
    "bacino_verticale": 0.45,  # della cattura; il resto e' l'arco del bacino sopra il piede d'appoggio
    "bacino_arco": 0.014,  # mezza corsa: basso nel doppio appoggio, alto a gamba tesa
    "bacino_giro": 1.25,
    "bacino_laterale": 1.8,  # il peso passa davvero da una gamba all'altra
    "bacino_avanti": 1.0,
    "inclina_bacino": 3.0,
    "inclina_petto": 1.5,
    "petto_giro": 1.7,  # spalle contro bacino
    "testa": 0.45,  # quanto la testa segue il busto: lo sguardo resta fermo
    "clavicola": 0.5,
    "braccia": 0.80,  # ampiezza dell'oscillazione
    "gomito": 0.72,  # quanto il gomito si chiude in piu' del minimo
    "apri_braccia": 5.0,  # la giacca e' piu' larga della maglia dell'attore
    "braccia_avanti": 0.0,  # gradi: sposta in avanti tutta l'oscillazione, se l'attore tiene i gomiti troppo dietro
    "gomito_minimo": 16.0,
    "larghezza_passo": 0.075,  # distanza dei talloni dalla mezzeria, l'uno dall'altro 15 cm
    "punta_fuori": 6.0,
    "distesa": 0.998,  # la gamba non arriva mai alla lunghezza piena
    "cede": 0.012,  # su quanta parte della gamba si smorza l'arrivo alla distensione
    "luce_punta": 0.022,  # aria sotto la punta quando il piede passa
    "palmo_indietro": 10.0,  # gradi: 0 = palmo dritto alla coscia, 90 = palmo all'indietro
    "polso_pende": 0.18,
    "piega_punta": 42.0,  # quanto si flette la suola prima di alzarsi sulla punta
    "raccordo": 12,  # fotogrammi in cui il tallone comincia ad alzarsi
    "stacco": -52.0,  # inclinazione del piede quando lascia il terreno
    "chiude_dita": 0.0,
    "dentro_braccia": 1.0,  # quanto resta del movimento degli avambracci verso il mezzo del corpo
    "pareggia": 0.4,  # 1 = passo destro e sinistro identici
    "lembi": 1.0,  # quanto l'aria e il passo muovono la giacca
    # di tre quarti: gradi di bacino, petto e testa attorno alla verticale; negativi = petto verso la sua destra, sinistra avanti
    "volta_bacino": 0.0,
    "volta_petto": 0.0,
    "volta_testa": 0.0,
    "piega_bacino": 0.0,  # gradi di lato, verso la sua destra se negativi
    "piega_petto": 0.0,
    "bacino_fianco": 0.0,  # metri: il bacino sta verso la sua sinistra e il busto pende a destra, cosi' il peso resta sui piedi
}
# Corsa: appoggio breve, tutti e due i piedi in aria, il bacino segue la cattura.
CORSA = REGOLE | {
    "falcata": 1.0,
    "corsa": True,
    "bacino_verticale": 0.9,
    "bacino_arco": 0.0,
    "bacino_giro": 1.1,
    "bacino_laterale": 1.0,
    "inclina_bacino": 6.0,
    "inclina_petto": 9.0,
    "petto_giro": 1.25,
    "testa": 0.4,
    "braccia": 1.15,
    "gomito": 1.0,
    "gomito_minimo": 12.0,
    "apri_braccia": 7.0,
    "distesa": 0.985,
    "larghezza_passo": 0.045,  # correndo i piedi cadono quasi sulla mezzeria
    "raccordo": 5,
    "stacco": -44.0,
    "palmo_indietro": 0.0,
    "polso_pende": 0.0,
    "chiude_dita": 0.5,
    "pareggia": 0.85,
    "lembi": 1.3,
}
# Corsa di gioco: 6 m/s da una cattura gia' veloce (4,85), con falcata piu' lunga dell'8% e ritmo piu' svelto del 12%.
VELOCE = CORSA | {"inclina_bacino": 9.0, "inclina_petto": 14.0, "dentro_braccia": 0.45, "falcata": 1.08, "ritmo": 0.88, "stacco": -38.0, "cede": 0.06, "braccia": 0.95, "gomito": 0.88, "braccia_avanti": 32.0}
ANDATURE = {"cammina": REGOLE, "trotta": CORSA, "corre": VELOCE}


# ------------------------------------------------------------------ segnali periodici
def periodico(x, onde):
    """Toglie la differenza tra inizio e fine e tiene le prime onde, sfumando le ultime."""
    x = np.asarray(x, float)
    t = len(x) - 1
    u = np.arange(t) / t
    y = x[:-1] - (x[-1] - x[0]) * (u - 0.5).reshape(-1, *([1] * (x.ndim - 1)))
    f = np.fft.rfft(y, axis=0)
    k = np.arange(len(f))
    peso = np.clip((onde + 3 - k) / 3, 0, 1)
    return f * peso.reshape(-1, *([1] * (x.ndim - 1))), t


def campiona(onde, n):
    """Ricampiona su n fotogrammi."""
    f, t = onde
    g = np.zeros((n // 2 + 1, *f.shape[1:]), complex)
    m = min(len(f), len(g))
    g[:m] = f[:m]
    return np.fft.irfft(g, n, axis=0) * n / t


def in_vettore(m):
    return np.array([(lambda q: np.array(q.axis) * q.angle)(_vicino(Matrix(x).to_quaternion())) for x in m])


def _vicino(q):
    return q if q.w >= 0 else -q


def da_vettore(w):
    a = np.linalg.norm(w)
    return np.array(Quaternion(Vector(w / a), a).to_matrix()) if a > 1e-9 else np.eye(3)


def giro(asse, gradi):
    return np.array(Matrix.Rotation(math.radians(gradi), 3, asse))


def liscio(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def verso(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


# ------------------------------------------------------------------ cattura
def leggi_falcata(percorso, inizio, fine):
    nomi, dt, rot, pos = bvh.cinematica(percorso)
    j = {n: i for i, n in enumerate(nomi)}
    pos = pos * CMU
    d = pos[fine, 0] - pos[inizio, 0]
    m = CAMBIO @ np.array(Matrix.Rotation(-math.atan2(d[0], d[2]), 3, "Y"))
    pos = np.einsum("ab,tjb->tja", m, pos[inizio:fine + 1])
    rot = np.einsum("ab,tjbc,dc->tjad", m, rot[inizio:fine + 1], CAMBIO)
    return j, dt, rot, pos


def falcata(percorso, inizio, fine, gamba, regole):
    """Segnali del ciclo, gia' in metri di Wren. gamba = lunghezza della gamba di Wren."""
    return segnali(*leggi_falcata(percorso, inizio, fine), gamba, regole)


def segnali(j, dt, rot, pos, gamba, regole):
    """Dalle ossa di un ciclo (Z in alto, avanti = -Y) ai segnali periodici."""
    q = lambda a, b: np.linalg.norm(pos[0, j[a]] - pos[0, j[b]])  # noqa: E731
    scala = gamba / (q("LeftUpLeg", "LeftLeg") + q("LeftLeg", "LeftFoot"))
    pos = pos * scala
    pos[:, :, 1] *= regole["falcata"]
    dt = dt * regole.get("ritmo", 1.0)  # sotto 1 la falcata e' piu' svelta di quella catturata
    t = len(pos)
    n = round((t - 1) * dt * FPS)
    bacino = pos[:, 0]
    passo = -(bacino[-1, 1] - bacino[0, 1])
    vel = passo / ((t - 1) * dt)
    tempo = np.arange(t) * dt
    c = {"n": n, "velocita": vel, "passo": passo, "durata": n / FPS}
    osc = bacino - bacino.mean(0)
    osc[:, 1] += vel * (tempo - tempo.mean())
    c["bacino"] = campiona(periodico(osc, 5), n)
    c["bacino"] -= c["bacino"].mean(0)
    for nome, osso, onde in (("r_bacino", "Hips", 5), ("r_petto", "Spine1", 5), ("r_testa", "Head", 4)):
        w = in_vettore(rot[:, j[osso]])
        w = campiona(periodico(w, onde), n)
        c[nome] = w - w.mean(0)
    for lato, src in (("L", "Left"), ("R", "Right")):
        p = lambda k, src=src: pos[:, j[src + k]]  # noqa: E731
        quanto = regole["braccia"]
        c["braccio" + lato] = verso(campiona(periodico(verso(p("ForeArm") - p("Arm")), 6), n))
        c["avambraccio" + lato] = verso(campiona(periodico(verso(p("Hand") - p("ForeArm")), 6), n))
        for k in ("braccio", "avambraccio"):
            m = c[k + lato].mean(0)
            c[k + lato] = verso(m + quanto * (c[k + lato] - m))
        collo = pos[:, j["Neck"]]
        w = campiona(periodico(np.einsum("tba,tb->ta", rot[:, j["Spine1"]], verso(p("Arm") - collo)), 4), n)
        c["clavicola" + lato] = w
        punta = p("ToeBase") - p("Foot")
        beccheggio = np.degrees(np.unwrap(np.arctan2(punta[:, 2], -punta[:, 1])))
        av = p("Foot") - np.array([bacino[:, 0].mean(), 0, 0])
        av[:, 1] += vel * (tempo - tempo.mean()) - bacino[:, 1].mean()  # tappeto: il bacino resta fermo
        c["caviglia" + lato] = campiona(periodico(av, 12), n)
        c["beccheggio" + lato] = campiona(periodico(beccheggio, 14), n)
        # ginocchio: quanto esce dal piano anca-caviglia, in media
        gi = p("Leg") - p("UpLeg")
        ca = verso(p("Foot") - p("UpLeg"))
        fuori = verso(gi - (gi * ca).sum(1)[:, None] * ca)
        c["ginocchio" + lato] = verso(campiona(periodico(fuori, 3), n))
    pareggia(c, regole["pareggia"], regole.get("braccia_uguali", True))
    return c


def mezzo_ciclo(x):
    """Lo stesso segnale mezzo ciclo dopo, anche con un numero dispari di fotogrammi."""
    n = len(x)
    f = np.fft.rfft(x, axis=0)
    f *= np.exp(1j * np.pi * np.arange(len(f))).reshape(-1, *([1] * (x.ndim - 1)))
    return np.fft.irfft(f, n, axis=0)


def pareggia(c, quanto, braccia=True):
    """Avvicina passo destro e sinistro: l'attore zoppica un poco, e in un ciclo che si ripete si nota.

    Con braccia=False le braccia restano come sono: di tre quarti fanno due cose diverse.
    """
    specchio = np.array([-1.0, 1, 1])
    for k in (("braccio", "avambraccio", "clavicola") if braccia else ()) + ("caviglia", "ginocchio", "beccheggio"):
        a, b = c[k + "L"], c[k + "R"]
        g = specchio if a.ndim > 1 else 1.0
        c[k + "L"], c[k + "R"] = (x + (0.5 * quanto) * (mezzo_ciclo(y) * g - x) for x, y in ((a, b), (b, a)))
        if k in ("braccio", "avambraccio", "ginocchio"):
            c[k + "L"], c[k + "R"] = verso(c[k + "L"]), verso(c[k + "R"])
    for k, g in (("bacino", specchio), *((r, -specchio) for r in ("r_bacino", "r_petto", "r_testa"))):
        c[k] = c[k] + (0.5 * quanto) * (mezzo_ciclo(c[k]) * g - c[k])


# ------------------------------------------------------------------ piede
def trova_appoggio(beccheggio, caviglia, vel, stacca=-52.0):
    """Fotogrammi di tallone, pianta piatta, alzata e stacco, letti dalla cattura."""
    n = len(beccheggio)
    dt = 1 / FPS
    v = (np.roll(caviglia, -1, 0) - np.roll(caviglia, 1, 0)) / (2 * dt)
    fermo = np.abs(v[:, 1] - vel)  # sul terreno il piede arretra alla velocita' del passo
    piatto = np.where((fermo < 0.25) & (np.abs(np.roll(beccheggio, 1) - np.roll(beccheggio, -1)) < 3.0))[0]
    # l'intervallo continuo piu' lungo, sul cerchio
    segno = np.zeros(n, bool)
    segno[piatto] = True
    doppio, meglio, corsa = np.r_[segno, segno], (0, 0), 0
    for i, s in enumerate(doppio):
        corsa = corsa + 1 if s else 0
        if corsa > meglio[0] and corsa <= n:
            meglio = (corsa, i)
    lung, ultimo = meglio
    primo = ultimo - lung + 1
    zero = np.median([beccheggio[i % n] for i in range(primo, primo + lung // 2 + 1)])
    b = np.array([beccheggio[i % n] - zero for i in range(primo - n // 2, primo + n)])
    base = primo - n // 2
    i = primo
    while b[i - base] < 4 and i > base + 1:
        i -= 1
    piano = i + 1
    while b[i - base - 1] > b[i - base]:
        i -= 1
    tallone = i  # la punta e' al massimo: il tallone tocca
    k = primo
    while b[k - base] > -5:
        k += 1
    alzata = k
    while b[k - base] > stacca:
        k += 1
    stacco = k
    return zero, tallone, piano, alzata, stacco


def trova_appoggio_corsa(beccheggio, caviglia, vel, stacca):
    """Correndo il piede e' piatto per pochi fotogrammi: si parte da quando arretra col terreno ed e' basso."""
    n = len(beccheggio)
    v = (np.roll(caviglia, -1, 0) - np.roll(caviglia, 1, 0)) * FPS / 2
    basso = caviglia[:, 2] < caviglia[:, 2].min() + 0.03
    fermo = (v[:, 1] > 0.80 * vel) & basso
    primo = next(k for k in range(n) if fermo[k] and not fermo[k - 1])
    zero = float(np.median([beccheggio[(primo + i) % n] for i in range(4)]))
    b = lambda i: beccheggio[i % n] - zero  # noqa: E731
    alzata = primo + 1
    while b(alzata) > -4:
        alzata += 1
    stacco = alzata
    while b(stacco) > stacca:
        stacco += 1
    return zero, primo - 1, primo + 1, alzata, stacco


def piede(lato, c, forma, regole):
    """Caviglia, beccheggio del piede e della punta per ogni fotogramma, con l'appoggio inchiodato al terreno."""
    n, vel, dt = c["n"], c["velocita"], 1 / FPS
    corsa = regole.get("corsa", False)
    if "fasi" in c:  # gia' letti a mano dal video
        trovato = c["fasi"][lato]
    elif corsa:
        trovato = trova_appoggio_corsa(c["beccheggio" + lato], c["caviglia" + lato], vel, regole["stacco"])
    else:
        trovato = trova_appoggio(c["beccheggio" + lato], c["caviglia" + lato], vel, regole["stacco"])
    zero, tallone, piano, alzata, stacco = trovato
    molle = 0.55 if corsa else 1.0  # i raccordi durano meno
    segno = 1 if lato == "L" else -1
    th0 = c["beccheggio" + lato] - zero
    src = c["caviglia" + lato]
    # angolo pulito: colpo di tallone, pianta davvero piatta, alzata progressiva
    th = th0.copy()
    for i in range(tallone, stacco + 1):
        k = i % n
        if i < piano + 2:
            u = (i - tallone) / (piano + 2 - tallone)
            th[k] = th0[tallone % n] * (1 - liscio(u))
        else:
            th[k] = min(0.0, th0[k]) * liscio((i - (alzata - 3)) / regole["raccordo"])
    caviglia, tacco, pianta, punta = (np.array(forma[k]) for k in ("caviglia", "tacco", "pianta", "punta"))
    # dove sta il piede piatto nel mondo: media della cattura, riportata indietro del terreno percorso
    piatti = range(piano, alzata) if corsa else range(piano + 3, alzata - 2)
    y0 = np.mean([src[i % n, 1] - vel * dt * i for i in piatti])
    x0 = segno * regole["larghezza_passo"]
    fuori = (regole.get("punta_fuori_" + lato, regole["punta_fuori"]) - 5.0) * segno  # a riposo il piede e' gia' aperto di 5 gradi
    ruota_z = giro("Z", fuori)
    pos = np.zeros((n, 3))
    ang_punta = np.zeros(n)
    appoggio = np.zeros(n, bool)
    for i in range(tallone, stacco + 1):
        k = i % n
        a = th[k]
        base = np.array([x0, y0 + vel * dt * i, 0.0])  # posto della caviglia a piede piatto
        rx = giro("X", -a)  # punta in su = positivo
        perno = tacco if a > 0 else pianta
        quota = np.zeros(3)
        piega = max(0.0, -a)
        if a <= 0:
            # la suola non si piega oltre: anche l'avampiede ruota, attorno alla punta (ginocchio morbido, niente scatto)
            alzata_punta = 0.8 * 5 * math.log1p(math.exp((piega - regole["piega_punta"]) / 5))
            ang_punta[k] = -alzata_punta
            quota = giro("X", alzata_punta) @ (pianta - punta) + punta - pianta
        p = rx @ (caviglia - perno) + perno + quota - caviglia
        pos[k] = base + ruota_z @ p + [0, 0, caviglia[2]]
        appoggio[k] = True
    # volo: la cattura, corretta ai due estremi perche' lasci e ritrovi il terreno senza scatto
    voli = [i for i in range(stacco + 1, tallone + n)]
    prima, dopo = stacco % n, tallone % n
    guida = np.array([src[i % n] for i in range(n)])
    guida[:, 0] = segno * abs(guida[:, 0])
    e0, e1 = pos[prima] - guida[prima], pos[dopo] - guida[dopo]
    e0v = (pos[prima] - pos[(prima - 1) % n]) - (guida[prima] - guida[(prima - 1) % n])
    e1v = (pos[(dopo + 1) % n] - pos[dopo]) - (guida[(dopo + 1) % n] - guida[dopo])
    m = tallone + n - stacco
    for i in voli:
        u = (i - stacco) / m
        h00, h10 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u
        h01, h11 = -2 * u**3 + 3 * u**2, u**3 - u**2
        pos[i % n] = guida[i % n] + h00 * e0 + h10 * m * e0v + h01 * e1 + h11 * m * e1v
        # la punta si raddrizza subito e si prepara al tallone
        ang_punta[i % n] = th[i % n]
        resto = (ang_punta[prima] - th[prima]) * (1 - liscio(u / 0.45))
        ang_punta[i % n] += max(0.0, resto) + 6 * liscio((u - 0.3) / 0.35) * liscio((1 - u) / 0.3)
        if "punta_prima" in regole:  # le dita arrivano gia' distese sul terreno, mentre il tallone e' ancora su
            piatta = liscio((u - 0.55) / 0.4)
            ang_punta[i % n] = ang_punta[i % n] * (1 - piatta) + 4 * piatta * (1 - u) / 0.45
    for i in range(tallone, stacco + 1):
        k = i % n
        if th[k] > 0:
            ang_punta[k] = th[k]
    # lo scarpone vero decide la quota: tocca in appoggio, ha aria in volo
    def basso(k):
        rx, rp = giro("X", -th[k]), giro("X", -ang_punta[k])
        dietro = ((forma["suola_piede"] - caviglia) @ rx.T)[:, 2].min()
        davanti = ((forma["suola_punta"] - pianta) @ rp.T + rx @ (pianta - caviglia))[:, 2].min()
        return min(dietro, davanti) + pos[k, 2]

    for i in range(tallone, stacco + 1):
        pos[i % n, 2] -= basso(i % n)
    alza = np.zeros(n)
    for i in voli:
        u = (i - stacco) / m
        arco = math.sin(math.pi * u)
        alza[i % n] = max(0.0, regole["luce_punta"] * arco**0.8 - basso(i % n))
    largo = np.array([np.exp(-0.5 * (min(d, n - d) / 3.0) ** 2) for d in range(n)])
    alza = np.max([[alza[(k + d) % n] * largo[d] for d in range(n)] for k in range(n)], axis=1)
    for i in voli:
        u = (i - stacco) / m
        pos[i % n, 2] += alza[i % n] * liscio(min(u, 1 - u) / 0.2)
    # dove le regole si incontrano si raccorda su pochi fotogrammi: stacco, colpo di tallone, e tutto il volo
    lontano = lambda k, f: min((k - f) % n, (f - k) % n)  # noqa: E731
    vicino = np.array([max(math.exp(-0.5 * (lontano(k, stacco) / (3.0 * molle)) ** 2),
                           0.8 * math.exp(-0.5 * (lontano(k, tallone) / (1.6 * molle)) ** 2),
                           0.0 if appoggio[k] else 0.9) for k in range(n)])
    for x in (pos, th, ang_punta):
        for _ in range(3):
            medio = 0.25 * np.roll(x, 1, 0) + 0.5 * x + 0.25 * np.roll(x, -1, 0)
            x += (medio - x) * (vicino if x.ndim == 1 else vicino[:, None])
    sotto = np.array([max(0.0, -basso(k)) for k in range(n)])  # il raccordo non deve far entrare la punta
    pos[:, 2] += np.max([np.roll(sotto, d) for d in (-1, 0, 1)], axis=0)
    fasi = {"tallone": tallone % n, "piano": piano % n, "alzata": alzata % n, "stacco": stacco % n}
    return pos, th, ang_punta, fuori, appoggio, fasi


# ------------------------------------------------------------------ posa
def cornice(asse, piano):
    """Base ortonormale: Y lungo l'osso, X normale al piano di piega."""
    y = verso(np.asarray(asse, float))
    x = verso(np.asarray(piano, float) - np.dot(piano, y) * y)
    return np.column_stack([x, y, np.cross(x, y)])


class Posa:
    """Rotazioni nel mondo dalla posa di riposo; scrive le rotazioni locali delle ossa."""

    def __init__(self, ob):
        self.ob = ob
        self.riposo = {b.name: np.array(b.matrix_local.to_3x3()) for b in ob.data.bones}
        self.testa = {b.name: np.array(b.head_local) for b in ob.data.bones}
        self.coda = {b.name: np.array(b.tail_local) for b in ob.data.bones}
        self.padre = {b.name: b.parent.name if b.parent else None for b in ob.data.bones}

    def inizia(self, bacino):
        self.d, self.p = {"root": np.eye(3)}, {"root": np.zeros(3)}
        self.scosta = bacino

    def _padre(self, nome):
        p = self.padre[nome]
        if p not in self.d:
            self.d[p] = self._padre(p)
            self.posto(p)
        return self.d[p]

    def posto(self, nome):
        """Dove finisce la testa dell'osso, dato il padre."""
        p = self.padre[nome]
        dp = self._padre(nome)
        self.p[nome] = self.p[p] + dp @ (self.testa[nome] - self.testa[p])
        if nome == "DEF-hips":
            self.p[nome] = self.p[nome] + self.scosta
        return self.p[nome]

    def metti(self, nome, rot):
        self.posto(nome)
        self.d[nome] = rot

    def scrivi(self):
        for nome, d in self.d.items():
            if nome == "root":
                continue
            r = self.riposo[nome]
            pb = self.ob.pose.bones[nome]
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Matrix(r.T @ self.d[self.padre[nome]].T @ d @ r).to_quaternion()
        h = self.ob.pose.bones["DEF-hips"]
        h.location = Vector(self.riposo["DEF-hips"].T @ self.scosta)


def due_ossa(anca, caviglia, a, b, verso_ginocchio, distesa, cede=0.012):
    """Ginocchio dato il bersaglio. Vicino alla gamba tesa la distanza si comprime, cosi' non scatta."""
    v = caviglia - anca
    d = np.linalg.norm(v)
    tutto = a + b
    morbido = cede * tutto
    limite = distesa * tutto
    if d > limite - morbido:
        d2 = limite - morbido * math.exp(-(d - limite + morbido) / morbido)
    else:
        d2 = d
    u = v / d
    ang = math.acos(np.clip((a * a + d2 * d2 - b * b) / (2 * a * d2), -1, 1))
    f = verso(verso_ginocchio - np.dot(verso_ginocchio, u) * u)
    gi = anca + a * (math.cos(ang) * u + math.sin(ang) * f)
    return gi, anca + u * d2, d / tutto


def accorcia_volo(piedi, anche, massimo):
    """In volo la gamba che va incontro al terreno non si tende di colpo.

    Il piede resta piu' vicino all'anca di quanto serve, con una campana larga nel tempo che si annulla all'appoggio.
    """
    n = len(anche)
    for q in "LR":
        cav, appoggio = piedi[q][0], piedi[q][4]
        d = np.array([cav[k] - anche[k][q] for k in range(n)])
        lontana = np.linalg.norm(d, axis=1)
        fermi = np.where(appoggio)[0]
        dista = np.array([min(min((k - f) % n, (f - k) % n) for f in fermi) for k in range(n)])
        porta = liscio(dista / 5.0)
        troppo = np.maximum(0, lontana - massimo * 0.985) * (dista > 0)
        campana = np.exp(-0.5 * (np.minimum(np.arange(n), n - np.arange(n)) / 3.0) ** 2)
        tira = np.max([np.roll(troppo * campana[i], i) for i in range(-9, 10)], axis=0)
        for _ in range(4):
            tira = 0.25 * np.roll(tira, 1) + 0.5 * tira + 0.25 * np.roll(tira, -1)
        cav -= (d / lontana[:, None]) * (tira * porta)[:, None]


def anima(ob, c, regole, forma, scosta=None):
    """Calcola il ciclo e lo restituisce come elenco di pose da applicare.

    scosta: per lato, vettori di rotazione che allontanano il braccio dal corpo (tocca_corpo.py).
    """
    n = c["n"]
    P = Posa(ob)
    piedi = {q: piede(q, c, forma[q], regole) for q in "LR"}
    a = np.linalg.norm(P.coda["DEF-thigh.L"] - P.testa["DEF-thigh.L"])
    b = np.linalg.norm(P.coda["DEF-shin.L"] - P.testa["DEF-shin.L"])
    fattori = np.array([regole["bacino_laterale"], regole["bacino_avanti"], regole["bacino_verticale"]])
    oscilla = c["bacino"] * fattori + np.array([regole["bacino_fianco"], 0.0, 0.0])
    doppio = piedi["L"][5]["tallone"] + 0.055 * n  # meta' del doppio appoggio
    oscilla[:, 2] -= regole["bacino_arco"] * np.cos(4 * np.pi * (np.arange(n) - doppio) / n)
    piu_giro = np.array([1, 1, regole["bacino_giro"]])
    r_bac = [giro("Y", regole["piega_bacino"]) @ giro("X", regole["inclina_bacino"]) @ giro("Z", regole["volta_bacino"]) @ da_vettore(w * piu_giro) for w in c["r_bacino"]]
    r_pet = [giro("Y", regole["piega_petto"]) @ giro("X", regole["inclina_petto"]) @ giro("Z", regole["volta_petto"]) @ da_vettore(w * [1, 1, regole["petto_giro"]]) for w in c["r_petto"]]
    r_tes = [da_vettore(w * regole["testa"]) for w in c["r_testa"]]
    bac0 = P.testa["DEF-hips"]

    def anche(quota, k):
        centro = np.array([oscilla[k, 0], oscilla[k, 1], quota + oscilla[k, 2]])
        return centro, {q: centro + bac0 + r_bac[k] @ (P.testa[f"DEF-thigh.{q}"] - bac0) for q in "LR"}

    # quota del bacino: quella voluta, ma mai piu' in alto di dove la gamba d'appoggio arriva
    lungo = regole["distesa"] * (a + b)
    tetto = np.full(n, 9.0)
    for k in range(n):
        _, an = anche(0.0, k)
        for q in "LR":
            if piedi[q][4][k]:
                d = piedi[q][0][k] - an[q]
                tetto[k] = min(tetto[k], d[2] + math.sqrt(lungo**2 - d[0] ** 2 - d[1] ** 2))
    quota = float(np.sort(tetto)[n // 8])  # un ottavo dei fotogrammi si adatta, gli altri seguono l'arco
    quota = min(quota, regole.get("quota", quota))  # da accovacciati l'altezza si sceglie, non la decide la gamba tesa
    adatta = -0.006 * np.log(np.exp(-quota / 0.006) + np.exp(-tetto / 0.006)) - quota
    adatta = campiona(periodico(np.r_[adatta, adatta[0]], 5), n)
    adatta -= max(0.0, float((quota + adatta - tetto).max()))
    oscilla[:, 2] += adatta
    if regole.get("corsa"):
        accorcia_volo(piedi, [anche(quota, k)[1] for k in range(n)], regole["distesa"] * (a + b))
    pose, misure = [], {"quota": quota, "allungo": []}
    for k in range(n):
        centro, an = anche(quota, k)
        P.inizia(centro)
        P.metti("DEF-hips", r_bac[k])
        qb, qp = Matrix(r_bac[k]).to_quaternion(), Matrix(r_pet[k]).to_quaternion()
        for i, nome in enumerate(("DEF-spine.001", "DEF-spine.002", "DEF-spine.003"), 1):
            P.metti(nome, np.array(qb.slerp(qp, (0.3, 0.65, 1.0)[i - 1]).to_matrix()))
        qt = Matrix(giro("X", regole.get("inclina_testa", 0.0)) @ giro("Z", regole["volta_testa"]) @ r_tes[k]).to_quaternion()
        P.metti("DEF-neck", np.array(qp.slerp(qt, 0.5).to_matrix()))
        P.metti("DEF-head", np.array(qt.to_matrix()))
        for q in "LR":
            s = 1 if q == "L" else -1
            # clavicola: solo l'oscillazione attorno alla media
            cl = c["clavicola" + q]
            z = Vector(verso(cl.mean(0))).rotation_difference(Vector(verso(cl[k])))
            z = Quaternion().slerp(z, regole["clavicola"])
            P.metti(f"DEF-shoulder.{q}", r_pet[k] @ np.array(z.to_matrix()))
            # braccio e avambraccio: direzioni della cattura, gomito mai teso
            apri = giro("Y", -s * regole["apri_braccia"]) @ giro("X", -regole["braccia_avanti"])
            u, f = apri @ c["braccio" + q][k], apri @ c["avambraccio" + q][k]
            if regole["dentro_braccia"] < 1:  # la mano va verso il mezzo del corpo, ma non lo attraversa
                petto = da_vettore(np.array([0, 0, 1]) * c["r_petto"][k][2])
                f = petto.T @ f
                f[0] *= regole["dentro_braccia"] if f[0] * s < 0 else 1
                f = verso(petto @ f)
            norma = np.cross(u, f)
            ang = math.degrees(math.atan2(np.linalg.norm(norma), np.dot(u, f)))  # correndo il gomito passa i 90
            norma = verso(norma + np.array([-1, 0, 0]) * 0.25)
            piega = regole["gomito_minimo"] + regole["gomito"] * max(0, ang - 10)
            u = verso(u)
            norma = verso(norma - np.dot(norma, u) * u)
            f = np.array(Matrix.Rotation(math.radians(piega), 3, Vector(norma))) @ u
            if scosta:
                via = da_vettore(scosta[q][k])
                u, f, norma = via @ u, via @ f, via @ norma
            u0 = P.coda[f"DEF-upper_arm.{q}"] - P.testa[f"DEF-upper_arm.{q}"]
            f0 = P.coda[f"DEF-forearm.{q}"] - P.testa[f"DEF-forearm.{q}"]
            n0 = np.cross(u0, f0)
            P.metti(f"DEF-upper_arm.{q}", cornice(u, norma) @ cornice(u0, n0).T)
            av = cornice(f, norma) @ cornice(f0, n0).T
            # il palmo guarda la coscia, girato un poco indietro; con il braccio avanti si chiude verso il corpo
            alto = math.degrees(math.atan2(-f[1], -f[2]))
            indietro = math.radians(regole["palmo_indietro"] + 0.25 * alto)
            palmo = r_bac[k] @ np.array([-s * math.cos(indietro), math.sin(indietro), 0.0])
            if "palmo" + q in c:  # letto dalla cattura
                palmo = c["palmo" + q][k]
            mano = MANI.orienta(q, f, palmo, regole["polso_pende"])
            # parte del giro la fa l'avambraccio intero, il resto le ossa di torsione: il bracciale non si strizza
            tw = giro_su_osso(av, mano, f0)
            misure.setdefault("giro" + q, []).append(tw)
            P.metti(f"DEF-forearm.{q}", ruota_su(av, f, tw * 0.4))
            P.metti(f"DEF-hand.{q}", mano)
            # gamba
            cav, th, pun, fuori, _, _ = piedi[q]
            gin = c["ginocchio" + q].mean(0) * 0.3 + np.array([regole.get("ginocchio_fuori", 0.10) * s, -1, 0])
            g, caviglia, tesa = due_ossa(an[q], cav[k], a, b, gin, regole["distesa"], regole["cede"])
            misure["allungo"].append(tesa)
            asse_g = np.cross(verso(g - an[q]), verso(gin))
            t0 = P.coda[f"DEF-thigh.{q}"] - P.testa[f"DEF-thigh.{q}"]
            h0 = P.coda[f"DEF-shin.{q}"] - P.testa[f"DEF-shin.{q}"]
            lat = np.cross(t0, np.array([0.05 * s, -1, 0]))
            P.metti(f"DEF-thigh.{q}", cornice(g - an[q], asse_g) @ cornice(t0, lat).T)
            P.metti(f"DEF-shin.{q}", cornice(caviglia - g, asse_g) @ cornice(h0, lat).T)
            rz = giro("Z", fuori)
            P.metti(f"DEF-foot.{q}", rz @ giro("X", -th[k]))
            P.metti(f"DEF-toe.{q}", rz @ giro("X", -pun[k]))
        pose.append((dict(P.d), dict(P.p), centro))
    return P, pose, piedi, misure


# ------------------------------------------------------------------ mani, giacca, borsa
LEMBI = {"FL": 35, "SL": 95, "B": 180, "SR": -95, "FR": -35}
CAPELLI = {"F": 0, "L": 90, "B": 180, "R": -90}


def seguiti(c, pose, giri=6):
    """Molle smorzate per lembi, borsa e polsi.

    In un ciclo gira piu' volte, cosi' l'ultimo si richiude sul primo; in un'azione parte ferma e finisce dove finisce.
    """
    n, passi = c["n"], 8
    ciclo = c.get("ciclo", True)

    def vicini(x):
        prima, dopo = np.roll(x, 1, 0), np.roll(x, -1, 0)
        if not ciclo:
            prima[0], dopo[-1] = x[0], x[-1]
        return prima, dopo

    def velocita(x):
        prima, dopo = vicini(x)
        return (dopo - prima) * FPS / 2

    def accelera(x):
        prima, dopo = vicini(x)
        a = (dopo - 2 * x + prima) * FPS**2
        if not ciclo:
            a[0], a[-1] = a[1], a[-2]
        return a

    dt = 1 / FPS / passi
    centro = np.array([p[2] for p in pose])
    acc = accelera(centro)
    if not ciclo:  # nei colpi e nei salti le spinte sono dieci volte quelle del passo: stoffa e pendagli si fermano prima
        acc = 9.0 * np.tanh(acc / 9.0)
    petto = np.array([Matrix(p[0]["DEF-spine.003"]).to_euler("ZXY")[:] for p in pose])
    bac = np.array([Matrix(p[0]["DEF-hips"]).to_euler("ZXY")[:] for p in pose])
    v_petto, v_bac = velocita(np.unwrap(petto, axis=0)), velocita(np.unwrap(bac, axis=0))
    coscia = {}
    for q in "LR":
        v = np.array([p[1][f"DEF-shin.{q}"] - p[1][f"DEF-thigh.{q}"] for p in pose])
        coscia[q] = np.degrees(np.arctan2(-v[:, 1], -v[:, 2]))

    def gira(nome):
        """Velocita' angolare di un osso nei propri assi, rad/s: regge anche a testa in giu'."""
        r = np.array([p[0][nome] for p in pose])
        prima, dopo = vicini(r)
        w = np.array([Matrix(x.T @ y).to_quaternion().to_exponential_map() for x, y in zip(prima, dopo)])
        return w * FPS / 2

    if not ciclo:  # gli angoli nel mondo saltano di un giro quando ci si capovolge: qui tutto e' relativo al corpo
        v_petto, v_bac = (5.0 * np.tanh(gira(x) / 5.0) for x in ("DEF-spine.003", "DEF-hips"))
        for q in "LR":
            v = np.array([p[0]["DEF-hips"].T @ (p[1][f"DEF-shin.{q}"] - p[1][f"DEF-thigh.{q}"]) for p in pose])
            coscia[q] = np.clip(np.degrees(np.arctan2(-v[:, 1], np.maximum(-v[:, 2], 1e-3))), -40, 90)
    esce = {}

    def molla(spinta, w, z, minimo=-90.0):
        x = v = 0.0
        fuori = np.zeros(n)
        for i in range((giri * n if ciclo else n + FPS) * passi):
            k = i // passi % n if ciclo else max(0, i // passi - FPS)
            s = spinta[k]
            v += (w * w * (s - x) - 2 * z * w * v) * dt
            x += v * dt
            if x < minimo:
                x, v = minimo, -0.2 * v
            if i % passi == 0:
                fuori[k] = x
        return fuori

    for nome, ang in LEMBI.items():
        a = math.radians(ang)
        lato = math.sin(a)
        avanti = math.cos(a)
        giro_z = np.degrees(v_petto[:, 2])
        spinta = 2.0 + 1.6 * avanti * 1.0 - 0.055 * lato * giro_z * 1.0  # aria del passo e giro del busto
        spinta = spinta - 1.0 * acc[:, 2] + 0.6 * avanti * acc[:, 1]
        if nome in ("FL", "SL"):
            spinta = spinta + 0.09 * np.maximum(0, coscia["L"] - 6)
        elif nome in ("FR", "SR"):
            spinta = spinta + 0.09 * np.maximum(0, coscia["R"] - 6)
        else:
            spinta = spinta + 0.14 * np.maximum(0, -np.minimum(coscia["L"], coscia["R"]) - 4) + 1.0
        su = molla(spinta, 11.0, 0.32, -1.5)
        giu = molla(su * 1.15, 14.0, 0.28, -3.0)
        esce["giacca", nome] = su * c["lembi"], giu * 0.6 * c["lembi"]
    for nome, w, z in (("borsa", 13.0, 0.35), ("pendente_1", 15.0, 0.22), ("pendente_2", 15.5, 0.22)):
        avanti = molla(-1.4 * acc[:, 1] - np.degrees(v_bac[:, 0]) * 0.05, w, z)
        fuori = molla(1.6 * acc[:, 0] * (1 if "pend" in nome else -1) - 0.5 * acc[:, 2], w, z, -1.0)
        gamba = coscia["R" if nome == "borsa" else "L"]
        esce["cintura", nome] = avanti + 0.10 * np.maximum(0, gamba), fuori
    # capelli: tirati dall'accelerazione della testa, si alzano quando scende e si posano quando risale
    cima = np.array([p[1]["DEF-head"] + p[0]["DEF-head"] @ np.array([0, 0, 0.15]) for p in pose])
    a_testa = accelera(cima)
    if not ciclo:
        a_testa = 12.0 * np.tanh(a_testa / 12.0)
    for nome, ang in CAPELLI.items():
        a = math.radians(ang)
        spinta = -0.7 * a_testa[:, 2] - 0.8 * (a_testa[:, 0] * math.sin(a) - a_testa[:, 1] * math.cos(a))
        spinta += {"F": -1.5, "B": 1.5}.get(nome, 0.5)  # aria del passo
        esce["capelli", nome] = np.clip(molla(spinta, 15.0, 0.30, -4.0), -4, 9)
    for q in "LR":
        if not ciclo:
            rit = molla(0.041 * np.degrees(gira(f"DEF-forearm.{q}")[:, 0]), 22.0, 0.8)
            esce["polso", q] = 9.0 * np.tanh(rit / 9.0)
            continue
        av = np.array([Matrix(p[0][f"DEF-forearm.{q}"]).to_quaternion() @ Vector((0, 0, -1)) for p in pose])
        g = np.degrees(np.arctan2(-av[:, 1], -av[:, 2]))
        rit = molla(g - g.mean(), 16.0, 0.6)
        esce["polso", q] = (rit - (g - g.mean())) * 0.55  # la mano arriva in ritardo sull'avambraccio
    return esce


def scrivi(ob, c, P, pose, nome):
    """Mette le chiavi, un fotogramma per volta, con gli aiuti di torsione e volume."""
    import atti

    if c.get("impugna"):
        import prova_presa
    seg = seguiti(c, pose)
    n = c["n"]
    az = bpy.data.actions.new(nome)
    az.use_fake_user = True
    ob.animation_data_create().action = az
    sc = bpy.context.scene
    sc.render.fps, sc.frame_start, sc.frame_end = FPS, 0, n - 1
    prima = {}
    chiude = c["chiude_dita"] if isinstance(c["chiude_dita"], dict) else {q: c["chiude_dita"] for q in "LR"}
    dita = {q: np.broadcast_to(np.asarray(chiude[q], float), n) for q in "LR"}
    for f in range(n + 1 if c.get("ciclo", True) else n):  # un ciclo ripete il primo fotogramma in fondo
        k = f % n
        S.azzera(ob)
        P.d, P.p, P.scosta = pose[k]
        P.scrivi()
        for q in "LR":
            if q in c.get("impugna", ""):
                prova_presa.stringi(ob, q)  # le dita stanno sul manico, il polso lo decide la lama
                continue
            MANI.dita(ob, S.ruota, q, float(dita[q][k]), float(np.clip(-seg["polso", q][k], -9, 9)),
                      c["vivo"][q][k] if "vivo" in c else (0, 0, 0, 0, 0))
            S.ruota(ob, f"DEF-hand.{q}", (1, 0, 0), -float(np.clip(seg["polso", q][k], -9, 9)))
        for lembo in LEMBI:
            su, giu = (x[k] for x in seg["giacca", lembo])
            tira = float(c["tira_giacca"][lembo][k]) if "tira_giacca" in c else 0.0  # le mani che la muovono
            atti.giacca(ob, lembo, float(su) + tira, float(giu) + 0.5 * tira)
        for lato, ang in CAPELLI.items():
            a = math.radians(ang)
            asse = Vector((0, 0, -1)).cross(Vector((math.sin(a), -math.cos(a), 0)))
            S.ruota(ob, f"DEF-capelli.{lato}", asse, float(seg["capelli", lato][k]))
        S.aiuti(ob)
        for cosa in ("borsa", "pendente_1", "pendente_2"):
            avanti, fuori = (float(x[k]) for x in seg["cintura", cosa])
            S.ruota(ob, f"DEF-{cosa}", (1, 0, 0), -avanti)
            S.ruota(ob, f"DEF-{cosa}", (0, 1, 0), (1 if "pend" in cosa else -1) * -max(0.0, fuori))
        for pb in ob.pose.bones:
            q = pb.rotation_quaternion
            if pb.name in prima and prima[pb.name].dot(q) < 0:
                q = -q
                pb.rotation_quaternion = q
            prima[pb.name] = q.copy()
            pb.keyframe_insert("rotation_quaternion", frame=f)
            if pb.name == "DEF-hips" or pb.location.length > 1e-6:
                pb.keyframe_insert("location", frame=f)
    print("molle, da-a in gradi:", {" ".join(k): [round(float(x), 1) for y in (v if isinstance(v, tuple) else (v,))
                                                    for x in (y.min(), y.max())] for k, v in seg.items()})
    return az


def forma_scarpone(ob):
    """Punti che toccano terra, dalla posa di riposo."""
    b = ob.data.bones
    f = {}
    o = bpy.data.objects["w_stivali"]
    co = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    for q in "LR":
        s = 1 if q == "L" else -1
        suola = co[(co[:, 0] * s > 0) & (co[:, 2] < 0.03)]
        f[q] = {
            "caviglia": tuple(b[f"DEF-foot.{q}"].head_local),
            "tacco": (0.137 * s, 0.128, 0.0),
            "pianta": tuple(b[f"DEF-toe.{q}"].head_local),
            "punta": (0.165 * s, -0.150, 0.0),
            "suola_piede": suola[suola[:, 1] > -0.09],
            "suola_punta": suola[suola[:, 1] <= -0.09],
        }
    return f


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../corpo"))
    percorso, inizio, fine, rig, uscita = sys.argv[1:6]
    nome = sys.argv[6] if len(sys.argv) > 6 else "cammina"
    regole = ANDATURE[nome]
    bpy.ops.wm.open_mainfile(filepath=rig)
    ob = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ossa = ob.data.bones
    gamba = ossa["DEF-thigh.L"].length + ossa["DEF-shin.L"].length
    ciclo = falcata(percorso, int(inizio), int(fine), gamba, regole)
    ciclo |= {k: regole[k] for k in ("chiude_dita", "lembi")}
    P, pose, piedi, misure = anima(ob, ciclo, regole, forma_scarpone(ob))
    for q in "LR":
        print(q, piedi[q][5], "gamba piu' distesa", round(max(misure["allungo"]["LR".index(q)::2]), 3))
    print("durata %.3f s, velocita' %.2f m/s, falcata %.2f m, bacino %.3f m"
          % (ciclo["durata"], ciclo["velocita"], ciclo["passo"], misure["quota"]))
    print("giro della mano sull'avambraccio:", {q: [round(f(misure["giro" + q])) for f in (min, max)] for q in "LR"})
    azione = scrivi(ob, ciclo, P, pose, nome)
    corpo, scosta = tocca_corpo.Corpo(), {q: np.zeros((ciclo["n"], 3)) for q in "LR"}
    for _ in range(6):  # le braccia si scostano finche' sfiorano i vestiti senza entrarci
        spinte, peggio = corpo.spinte(ciclo["n"], True)
        print("mani e avambracci nel corpo, mm:", round(1000 * peggio))
        if peggio < 0.005:
            break
        scosta = {q: scosta[q] + spinte[q] for q in "LR"}
        P, pose, piedi, misure = anima(ob, ciclo, regole, forma_scarpone(ob), scosta)
        bpy.data.actions.remove(azione)
        azione = scrivi(ob, ciclo, P, pose, nome)
    print("braccia scostate al massimo di gradi:", {q: round(math.degrees(np.linalg.norm(scosta[q], axis=1).max())) for q in "LR"})
    azione["velocita"] = ciclo["velocita"]
    bpy.ops.wm.save_as_mainfile(filepath=uscita, compress=True)
