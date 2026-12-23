"""Motore delle clip per creature a due gambe: riadatta un movimento catturato a un corpo diverso e aggiunge peso, appoggi e parti molli.

Ogni posa è descritta da una rotazione rispetto al riposo per osso, in coordinate del mondo (D), più la posizione del bacino. Così copiare un
movimento tra corpi diversi, sommare un'inclinazione o girare un braccio con tutto quello che gli sta attaccato è una moltiplicazione.

Passi tipici: `riadatta` (Wren -> creatura), `aggiungi` (stile: dondolio, schiena curva), `gambe` (appoggi fermi a terra con due ossa), `molle`
(barba, gonna, zaino, orecchie: molla smorzata con urti contro gambe e busto), `anello` (chiusura del ciclo). Solo numpy e scipy, niente Blender.
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot

FPS = 60
X, Y, Z = np.eye(3)                                                  # x sua sinistra, -y avanti, z alto
AVANTI = -Y


def rot(asse, gradi):
    """Rotazioni (T, 3, 3) attorno a un asse fisso; gradi scalare o serie."""
    g = np.atleast_1d(np.asarray(gradi, float))
    return Rot.from_rotvec(np.radians(g)[:, None] * np.asarray(asse, float)).as_matrix()


def allinea(a, b):
    """Rotazione minima che porta la direzione a sulla direzione b (serie ammesse)."""
    a, b = np.broadcast_arrays(np.atleast_2d(a).astype(float), np.atleast_2d(b).astype(float))
    a = a / np.linalg.norm(a, axis=1, keepdims=True)
    b = b / np.linalg.norm(b, axis=1, keepdims=True)
    v, c = np.cross(a, b), (a * b).sum(1)
    s = np.linalg.norm(v, axis=1)
    ang = np.arctan2(s, c)
    return Rot.from_rotvec(v / np.maximum(s, 1e-9)[:, None] * ang[:, None]).as_matrix()


def frazione(M, k):
    """Potenza di una rotazione: k = 0 identità, 1 intera, oltre 1 esagerata."""
    return Rot.from_rotvec(Rot.from_matrix(M).as_rotvec() * np.asarray(k)).as_matrix()


def media_rot(M):
    return Rot.from_matrix(M).mean().as_matrix()


class Corpo:
    def __init__(self, ossa):
        """ossa: lista (nome, padre, testa, coda) nel mondo, padri prima dei figli."""
        self.nomi = [o[0] for o in ossa]
        self.padre = {o[0]: o[1] for o in ossa}
        self.testa = {o[0]: np.array(o[2], float) for o in ossa}
        self.coda = {o[0]: np.array(o[3], float) for o in ossa}
        self.figli = {n: [m for m in self.nomi if self.padre[m] == n] for n in self.nomi}

    def dir(self, n):
        d = self.coda[n] - self.testa[n]
        return d / np.linalg.norm(d)

    def sotto(self, n):
        r = [n]
        for f in self.figli[n]:
            r += self.sotto(f)
        return r

    def catena(self, prefisso, lato=""):
        return [n for n in self.nomi if n.startswith(prefisso + "_") and n.endswith(lato) and n[len(prefisso) + 1 : len(prefisso) + 3].isdigit()]


class Moto:
    def __init__(self, corpo, T):
        self.c, self.T = corpo, T
        self.D = {n: np.repeat(np.eye(3)[None], T, 0) for n in corpo.nomi}
        self.bacino = np.repeat(corpo.testa["hips"][None], T, 0).astype(float)
        self.v = 0.0                                                 # velocità di marcia (m/s) che tiene fermi i piedi

    @property
    def t(self):
        return np.arange(self.T) / FPS

    def copia(self):
        m = Moto(self.c, self.T)
        m.D = {k: v.copy() for k, v in self.D.items()}
        m.bacino, m.v, m.a_terra = self.bacino.copy(), self.v, getattr(self, "a_terra", False)
        return m

    def pos(self, n, locale=None):
        """Posizione nel tempo della testa dell'osso n (o di un punto del riposo legato a n)."""
        p = self.c.testa[n] if locale is None else np.asarray(locale, float)
        catena = [n]
        while catena[-1] not in ("hips", "root") and self.c.padre[catena[-1]]:
            catena.append(self.c.padre[catena[-1]])
        r = catena[-1]
        base = self.bacino.copy() if r == "hips" else np.repeat(self.c.testa[r][None], self.T, 0)
        for a, b in zip(catena[::-1][:-1], catena[::-1][1:]):
            base += self.D[a] @ (self.c.testa[b] - self.c.testa[a])
        return base + self.D[n] @ (p - self.c.testa[n])

    def aggiungi(self, n, asse, gradi, dietro=()):
        """Ruota l'osso n e tutto quello che gli sta attaccato. `dietro`: ossa (con i figli) che restano com'erano."""
        Q = rot(asse, gradi)
        if n == "hips" and getattr(self, "a_terra", False):          # piedi poggiati: il bacino gira, la suola no
            dietro = (*dietro, "foot.L", "foot.R")
        fermi = {m for d in dietro if d in self.c.nomi for m in self.c.sotto(d)}
        for m in self.c.sotto(n):
            if m not in fermi:
                self.D[m] = Q @ self.D[m]

    def aggiungi_locale(self, n, asse, gradi):
        """Come aggiungi, ma l'asse segue l'osso (asse dato nella posa di riposo)."""
        Q = self.D[n] @ rot(asse, gradi) @ np.swapaxes(self.D[n], 1, 2)
        for m in self.c.sotto(n):
            self.D[m] = Q @ self.D[m]

    def liscia(self, s, ossa=None, ciclo=True):
        for n in ossa or self.c.nomi:
            q = Rot.from_matrix(self.D[n]).as_quat()
            for i in range(1, len(q)):
                if q[i] @ q[i - 1] < 0:
                    q[i] *= -1
            if ciclo and q[0] @ q[-1] < 0:
                continue
            q = gaussian_filter1d(q, s, axis=0, mode="wrap" if ciclo else "nearest")
            self.D[n] = Rot.from_quat(q).as_matrix()


MAPPA = {"hips": "DEF-hips", "spine": "DEF-spine.002", "chest": "DEF-spine.003", "neck": "DEF-neck", "head": "DEF-head"}
for _l in "LR":
    for _a, _b in (("shoulder", "shoulder"), ("upper_arm", "upper_arm"), ("forearm", "forearm"), ("hand", "hand"), ("fingers", "f_middle.01"), ("thigh", "thigh"), ("shin", "shin"), ("foot", "foot"), ("toe", "toe")):
        MAPPA[f"{_a}.{_l}"] = f"DEF-{_b}.{_l}"
ARTI_DIR = ("upper_arm", "forearm", "hand", "thigh", "shin")          # qui conta la direzione dell'osso, non lo scarto dal riposo


class Sorgente:
    def __init__(self, percorso):
        d = np.load(percorso)
        self.ossa = [str(o) for o in d["ossa"]]
        self.riposo, self.code = d["riposo"], d["code"]
        self.clip = {k[5:]: d[k].astype(float) for k in d.files if k.startswith("clip_")}

    def durata(self, nome):
        return len(self.clip[nome]) - 1

    def leggi(self, nome, ciclo=True, dal=None, al=None):
        """Rotazioni rispetto al riposo e posizioni; se è un ciclo l'ultimo fotogramma (uguale al primo) si toglie."""
        M = self.clip[nome][dal:al]
        if ciclo and dal is None and al is None:
            M = M[:-1]
        R = self.riposo[:, :3, :3]
        R = R / np.linalg.norm(R, axis=1, keepdims=True)
        A = M[:, :, :3, :3]
        A = A / np.linalg.norm(A, axis=2, keepdims=True)
        return {n: A[:, i] @ R[i].T for i, n in enumerate(self.ossa)}, {n: M[:, i, :3, 3] for i, n in enumerate(self.ossa)}

    def testa(self, n):
        return self.riposo[self.ossa.index(n), :3, 3]

    def dir(self, n):
        i = self.ossa.index(n)
        d = self.code[i] - self.riposo[i, :3, 3]
        return d / np.linalg.norm(d)


def ricampiona(D, P, T, ciclo=True):
    """Stessa durata in fotogrammi per tutto: interpola rotazioni e posizioni su T fotogrammi."""
    n = len(next(iter(P.values())))
    t = np.arange(T) * n / T if ciclo else np.linspace(0, n - 1, T)
    i = np.floor(t).astype(int)
    j = (i + 1) % n if ciclo else np.minimum(i + 1, n - 1)
    k = t - i
    D2 = {}
    for b, M in D.items():
        a = Rot.from_matrix(M[i])
        D2[b] = (a * Rot.from_rotvec((a.inv() * Rot.from_matrix(M[j])).as_rotvec() * k[:, None])).as_matrix()
    return D2, {b: p[i] * (1 - k[:, None]) + p[j] * k[:, None] for b, p in P.items()}


def riadatta(corpo, sorg, nome, T=None, ciclo=True, dal=None, al=None, braccia=1.0, busto=1.0):
    """Porta una clip di Wren sul corpo. Le gambe si rifanno dopo con `gambe`, che usa i piedi salvati in m.piedi."""
    D, P = sorg.leggi(nome, ciclo, dal, al)
    T = T or len(next(iter(P.values())))
    D, P = ricampiona(D, P, T, ciclo)
    m = Moto(corpo, T)
    for n, s in MAPPA.items():
        if n not in corpo.nomi or s not in D:
            continue
        base = n.split(".")[0]
        d = D[s]
        if base in ("hips", "spine", "chest", "neck", "head") and busto != 1:
            d = frazione(d, busto)
        if base in ARTI_DIR:
            A = allinea(corpo.dir(n), sorg.dir(s))[0]
            if base in ("upper_arm", "forearm", "hand") and braccia != 1:
                A = frazione(A[None], braccia)[0]
            d = d @ A
        elif base == "fingers":
            h = MAPPA[n.replace("fingers", "hand")]
            d = m.D[n.replace("fingers", "hand")] @ np.swapaxes(D[h], 1, 2) @ d
        m.D[n] = d
    for n in corpo.nomi:                                             # le ossa in più seguono il padre
        if n not in MAPPA and corpo.padre[n]:
            m.D[n] = m.D[corpo.padre[n]].copy()
    gw = sorg.testa("DEF-thigh.L")[2] - sorg.testa("DEF-foot.L")[2]
    gc = corpo.testa["thigh.L"][2] - corpo.testa["foot.L"][2]
    m.scala = gc / gw
    m.bacino = corpo.testa["hips"] + (P["DEF-hips"] - sorg.testa("DEF-hips")) * m.scala
    m.piedi = {}
    for lato in "LR":
        s = sorg.testa(f"DEF-foot.{lato}")
        m.piedi[lato] = corpo.testa[f"foot.{lato}"] + (P[f"DEF-foot.{lato}"] - s) * m.scala
        m.piedi["D" + lato] = D[f"DEF-foot.{lato}"]
    return m


def suola(corpo, lato):
    """Punti d'appoggio al riposo: tallone, avampiede, punta (a terra)."""
    a, b, c = corpo.testa[f"foot.{lato}"], corpo.testa[f"toe.{lato}"], corpo.coda[f"toe.{lato}"]
    tallone = np.array([a[0], a[1] + 0.35 * abs(a[1] - b[1]), 0.0])
    return tallone, np.array([b[0], b[1], 0.0]), np.array([c[0], c[1], 0.0])


def altezze(m, lato, piede):
    """Quota dei tre punti della suola con la caviglia in `piede` e le rotazioni attuali di piede e dita."""
    c = m.c
    a, b = c.testa[f"foot.{lato}"], c.testa[f"toe.{lato}"]
    t, p, q = suola(c, lato)
    F, D = m.D[f"foot.{lato}"], m.D[f"toe.{lato}"]
    av = piede + F @ (b - a)
    return np.stack([piede + F @ (t - a), av + D @ (p - b), av + D @ (q - b)], 1)[..., 2]


def tratti(b, ciclo):
    """Intervalli continui di vero: lista di array di indici (nei cicli possono scavalcare la fine)."""
    n = len(b)
    if b.all():
        return [np.arange(n)]
    k = int(np.argmin(b)) if ciclo else 0
    idx = (np.arange(n) + k) % n if ciclo else np.arange(n)
    r, cor = [], []
    for i in idx:
        if b[i]:
            cor.append(i)
        elif cor:
            r.append(np.array(cor))
            cor = []
    if cor:
        r.append(np.array(cor))
    return r


def marcia(m, passo=1.0, alza=1.0, largo=0.0, ciclo=True, soglia=0.20, sfuma=4):
    """Piedi di una clip sul posto: appoggi che scorrono all'indietro a velocità costante, senza scivolare né affondare.

    passo e alza scalano la falcata e l'altezza del piede in volo; largo apre i piedi (metri). Scrive m.v."""
    c = m.c
    gamba = c.testa["thigh.L"][2] - c.testa["foot.L"][2]
    app, vel = {}, []
    for lato, s in (("L", 1), ("R", -1)):
        r = c.testa[f"foot.{lato}"]
        p = m.piedi[lato].copy()
        p[:, 0] = r[0] + (p[:, 0] - r[0]) * 0.8 + s * largo
        p[:, 1] = r[1] + (p[:, 1] - r[1]) * passo
        p[:, 2] = r[2] + (p[:, 2] - r[2]) * alza
        m.D[f"foot.{lato}"] = frazione(m.piedi["D" + lato], min(1.0, 0.55 + 0.45 * passo))
        F, dita_ = m.D[f"foot.{lato}"], m.D[f"toe.{lato}"]
        m.D[f"toe.{lato}"] = F @ frazione(np.swapaxes(F, 1, 2) @ dita_, 0.6)      # le scarpe lunghe si piegano meno di un piede nudo
        vy = np.gradient(np.r_[p[-3:, 1], p[:, 1], p[:3, 1]])[3:-3] if ciclo else np.gradient(p[:, 1])
        basso = m.piedi[lato][:, 2] - np.percentile(m.piedi[lato][:, 2], 10)      # l'appoggio si legge dal movimento d'origine: arretra e sta basso
        a = (vy > 0.35 * np.percentile(vy, 85)) & (basso < soglia * gamba)
        a = np.isin(np.arange(m.T), np.concatenate([t for t in tratti(a, ciclo) if len(t) > 0.12 * m.T] or [np.array([], int)]))
        app[lato] = a
        if a.any():
            vel.append(np.median(vy[a]))
            p[:, 2] -= np.median(altezze(m, lato, p).min(1)[a])
        m.piedi[lato] = p
    v = float(np.mean(vel)) if vel else 0.0
    m.v = v * FPS
    for lato in "LR":
        p = m.piedi[lato]
        h = altezze(m, lato, p).min(1)
        dz, dy = np.where(h < 0, -h, 0.0), np.zeros(m.T)
        dx = np.zeros(m.T)
        for t in tratti(app[lato], ciclo):
            i = np.arange(len(t))
            dy[t] = np.mean(p[t, 1] - v * i) + v * i - p[t, 1]
            dx[t] = np.mean(p[t, 0]) - p[t, 0]
            dz[t] = -h[t]
        # il volo raccorda due appoggi: correzione interpolata, mai a scatti
        for d in (dy, dx, dz):
            libero = ~app[lato]
            if app[lato].any():
                k = np.where(app[lato])[0]
                kk, dd = (np.r_[k - m.T, k, k + m.T], np.r_[d[k], d[k], d[k]]) if ciclo else (k, d[k])
                d[libero] = np.interp(np.where(libero)[0], kk, dd)
        md = "wrap" if ciclo else "nearest"
        for a, d in ((1, dy), (0, dx), (2, dz)):
            dol = gaussian_filter1d(d, sfuma / 2, mode=md)
            peso = gaussian_filter1d(app[lato].astype(float), sfuma / 2, mode=md)
            p[:, a] += dol * (1 - peso) + d * peso
        h = altezze(m, lato, p).min(1)
        p[:, 2] += np.where(h < 0, -h, 0)
        m.piedi[lato] = p
    m.appoggi, m.a_terra = app, True
    return m


def pianta(m, largo=0.0, avanti=0.0):
    """Piedi fermi a terra nella posa di riposo (idle e gesti)."""
    for lato, s in (("L", 1), ("R", -1)):
        r = m.c.testa[f"foot.{lato}"]
        m.piedi[lato] = np.repeat((r + [s * largo, -s * avanti, 0])[None], m.T, 0)
        m.D[f"foot.{lato}"][:] = np.eye(3)
        m.D[f"toe.{lato}"][:] = np.eye(3)
    m.appoggi, m.a_terra = {k: np.ones(m.T, bool) for k in "LR"}, True
    return m


def gambe(m, ginocchia=0.0, ciclo=True, margine=0.985):
    """Coscia e stinco con due ossa: caviglia su m.piedi. Se la gamba non ci arriva scende il bacino. ginocchia: gradi verso l'esterno."""
    c = m.c
    md = "wrap" if ciclo else "nearest"
    for giro in range(3):
        manca = np.zeros(m.T)
        for lato in "LR":
            anca = m.pos(f"thigh.{lato}")
            L = np.linalg.norm(c.testa[f"shin.{lato}"] - c.testa[f"thigh.{lato}"]) + np.linalg.norm(c.testa[f"foot.{lato}"] - c.testa[f"shin.{lato}"])
            d = m.piedi[lato] - anca
            oriz = np.hypot(d[:, 0], d[:, 1]).clip(0, L * margine * 0.98)
            manca = np.maximum(manca, -d[:, 2] - np.sqrt((L * margine) ** 2 - oriz**2))
        if manca.max() <= 1e-5:
            break
        giu = np.maximum(gaussian_filter1d(manca.clip(0), 3, mode=md), manca.clip(0) * (giro == 2))
        m.bacino[:, 2] -= giu * (1.15 if giro < 2 else 1)
    for lato, s in (("L", 1), ("R", -1)):
        t, k, f = c.testa[f"thigh.{lato}"], c.testa[f"shin.{lato}"], c.testa[f"foot.{lato}"]
        L1, L2 = np.linalg.norm(k - t), np.linalg.norm(f - k)
        anca = m.pos(f"thigh.{lato}")
        d = m.piedi[lato] - anca
        n = np.linalg.norm(d, axis=1, keepdims=True)
        n2 = n.clip(abs(L1 - L2) * 1.02, (L1 + L2) * 0.9995)
        u = d / n
        polo = (rot(Z, s * ginocchia) @ (frazione(m.D["hips"], 0.7) @ AVANTI)[..., None])[..., 0]
        polo = polo * 0.6 + (m.D[f"foot.{lato}"] @ AVANTI) * 0.4
        polo = polo - (polo * u).sum(1, keepdims=True) * u
        # coscia alta e corta: il polo quasi coincide con la gamba e il ginocchio girerebbe di scatto; i vicini, più certi, lo tengono fermo
        polo = gaussian_filter1d(polo, 2.5, axis=0, mode=md)
        polo = polo - (polo * u).sum(1, keepdims=True) * u
        polo /= np.linalg.norm(polo, axis=1, keepdims=True)
        a = ((L1**2 - L2**2 + n2**2) / (2 * n2)).clip(-L1, L1)
        h = np.sqrt((L1**2 - a**2).clip(0))
        gin = anca + u * a + polo * h
        asse0 = np.cross((f - t) / np.linalg.norm(f - t), AVANTI)
        asse0 /= np.linalg.norm(asse0)
        asse = np.cross(u, polo)
        for nome, da, aa, r0 in ((f"thigh.{lato}", anca, gin, k - t), (f"shin.{lato}", gin, m.piedi[lato], f - k)):
            e1 = r0 / np.linalg.norm(r0)
            e3 = asse0 - (asse0 @ e1) * e1
            e3 /= np.linalg.norm(e3)
            A = np.stack([e1, np.cross(e3, e1), e3], 1)
            g1 = (aa - da) / np.linalg.norm(aa - da, axis=1, keepdims=True)
            g3 = asse - (asse * g1).sum(1, keepdims=True) * g1
            g3 /= np.linalg.norm(g3, axis=1, keepdims=True)
            m.D[nome] = np.stack([g1, np.cross(g3, g1), g3], -1) @ A.T
    return m


def capsule_corpo(m, raggi):
    """Capsule nel tempo (a, b, raggio) per gli urti delle parti molli. raggi: {osso: raggio}."""
    return [(m.pos(n), m.pos(n, m.c.coda[n]), r, m.c.testa[n], m.c.coda[n]) for n, r in raggi.items() if n in m.c.nomi]


def molle(m, voci, urti=(), ciclo=True, vento=0.0, giri=3):
    """Parti che seguono in ritardo. voci: {osso: dict(hz, smorza, eredita, limite, peso, urto)}, nell'ordine padre -> figlio.

    hz: quanto è rigida; smorza: 1 si ferma subito, 0.2 oscilla; eredita: quanto segue la velocità di chi la porta; limite: gradi massimi."""
    c = m.c
    dt, sub = 1 / FPS, 4
    h = dt / sub
    ordine = [n for n in c.nomi if n in voci]
    for n in ordine:
        v = voci[n]
        par = c.padre[n]
        r0 = c.coda[n] - c.testa[n]
        L = np.linalg.norm(r0)
        T0 = m.pos(n)                                                # testa: dipende dai padri già risolti
        Rp = m.D[par] if n not in m.__dict__.get("guida", {}) else m.guida[n]
        B = T0 + Rp @ r0                                             # punta senza molla
        w = 2 * np.pi * v.get("hz", 2.0)
        z, er, lim = v.get("smorza", 0.4), v.get("eredita", 0.5), np.radians(v.get("limite", 60))
        g = np.array([0, vento, -v.get("peso", 0.0)])
        vB = np.gradient(np.r_[B[-2:], B, B[:2]], dt, axis=0)[2:-2] if ciclo else np.gradient(B, dt, axis=0)
        p, vel = B[0].copy(), vB[0].copy()
        out = np.empty((m.T, 3))
        cap = []
        for a0, b0, rag, ra, rb in urti if v.get("urto") else ():    # mai più larga di quanto la parte disti a riposo: altrimenti trema
            x = c.coda[n]
            u = np.clip((x - ra) @ (rb - ra) / ((rb - ra) @ (rb - ra)), 0, 1)
            cap.append((a0, b0, min(rag + v["urto"], 0.96 * np.linalg.norm(x - ra - u * (rb - ra)))))
        N = m.T
        for k in range((giri if ciclo else 1) * N + (0 if ciclo else 1)):
            i = k % N if ciclo else min(k, N - 1)
            j = (i + 1) % N if ciclo else min(i + 1, N - 1)
            out[i] = p
            for q in range(sub):
                f = (q + 1) / sub
                b = B[i] + (B[j] - B[i]) * f
                vb = vB[i] + (vB[j] - vB[i]) * f
                t0 = T0[i] + (T0[j] - T0[i]) * f
                vel = (vel + h * (w * w * (b - p) + 2 * z * w * er * vb + g)) / (1 + h * 2 * z * w)
                p = p + h * vel
                for a0, b0, r in cap:                                # fuori dalle capsule (gambe, busto)
                    a = a0[i] + (a0[j] - a0[i]) * f
                    s = b0[i] + (b0[j] - b0[i]) * f - a
                    u = np.clip((p - a) @ s / (s @ s), 0, 1)
                    d = p - (a + u * s)
                    e = np.linalg.norm(d)
                    if 1e-9 < e < r:
                        sp = d / e * (r - e) * 0.5           # spinta morbida, si chiude in pochi passi
                        p = p + sp
                        vel = vel + sp / h * 0.10
                d = p - t0
                d = d / np.linalg.norm(d)
                e = (b - t0) / L
                ang = np.arccos(np.clip(d @ e, -1, 1))
                if ang > 1.6 * lim:                                  # fermo di sicurezza; il limite vero è morbido e si applica dopo
                    o = d - (d @ e) * e
                    o /= np.linalg.norm(o) + 1e-12
                    d = e * np.cos(1.6 * lim) + o * np.sin(1.6 * lim)
                    vel *= 0.9
                p2 = t0 + d * L
                p = p2
                vr = vel - vb
                vel = vel - d * (vr @ d)                             # niente velocità lungo l'osso
        Q = allinea(B - T0, out - T0)
        giro = Rot.from_matrix(Q).as_rotvec()
        ang = np.linalg.norm(giro, axis=1, keepdims=True).clip(1e-9)
        giro = gaussian_filter1d(giro * (lim * np.tanh(ang / lim) / ang), 1.2, axis=0, mode="wrap" if ciclo else "nearest")
        Q = Rot.from_rotvec(giro).as_matrix()
        if v.get("forza", 1) != 1:
            Q = frazione(Q, v["forza"])
        for x in c.sotto(n):
            m.D[x] = Q @ m.D[x] if x == n else m.D[x]
        m.D[n] = Q @ Rp
        for x in c.sotto(n)[1:]:                                     # i figli ripartono dal padre nuovo
            m.D[x] = Q @ m.D[x]
    return m


def anello(m, n=6):
    """Chiude il ciclo: gli ultimi n fotogrammi sfumano verso l'inizio."""
    for b in m.c.nomi:
        a = Rot.from_matrix(m.D[b])
        prima = a[0]
        prec = a[-1]
        salto = prec.inv() * prima
        w = (np.arange(1, n + 1) / (n + 1)) ** 2
        passo = np.linalg.norm(salto.as_rotvec())
        if passo < np.radians(1.5):
            continue
        q = a.as_matrix()
        for i in range(n):
            q[m.T - n + i] = (a[m.T - n + i] * Rot.from_rotvec(salto.as_rotvec() * w[i] * 0.5)).as_matrix()
        m.D[b] = q
    return m


def fondi(a, b, w):
    """Mescola due moti dello stesso corpo e durata; w (T,) da 0 (a) a 1 (b)."""
    m = a.copy()
    w = np.asarray(w, float)
    for n in m.c.nomi:
        r = Rot.from_matrix(a.D[n])
        m.D[n] = (r * Rot.from_rotvec((r.inv() * Rot.from_matrix(b.D[n])).as_rotvec() * w[:, None])).as_matrix()
    m.bacino = a.bacino * (1 - w[:, None]) + b.bacino * w[:, None]
    if hasattr(a, "piedi") and hasattr(b, "piedi"):
        m.piedi = {k: (a.piedi[k] * (1 - w[:, None]) + b.piedi[k] * w[:, None]) if len(k) == 1 else a.piedi[k] for k in a.piedi}
    return m


def controlla(m, ciclo=True):
    """Numeri di qualità: scivolamento in appoggio, piede sotto terra, scatto massimo tra fotogrammi, chiusura del ciclo."""
    r = {}
    if hasattr(m, "appoggi"):
        sl, giu = [], []
        for lato in "LR":
            h = altezze(m, lato, m.pos(f"foot.{lato}"))
            giu.append(h.min())
            p = m.pos(f"foot.{lato}")
            for t in tratti(m.appoggi[lato], ciclo):
                t = t[3:-3]
                if len(t) > 3:
                    y = p[t, 1] - m.v / FPS * np.arange(len(t))
                    sl.append(np.ptp(y))
        r["scivola_mm"] = round(1000 * max(sl, default=0), 1)
        r["sotto_terra_mm"] = round(1000 * -min(giu), 1)
    acc, ch = {}, 0
    for n in m.c.nomi:
        a = Rot.from_matrix(m.D[n])
        d = (a[:-1].inv() * a[1:]).magnitude()
        if len(d) > 4:
            acc[n] = np.degrees(np.abs(np.diff(d)).max())
        if ciclo:
            ch = max(ch, np.degrees((a[-1].inv() * a[0]).magnitude()) - np.degrees(d.max()))
    k = max(acc, key=acc.get)
    r["scatto_gradi"] = (k, round(float(acc[k]), 1))
    if ciclo:
        r["chiusura_gradi"] = round(float(max(ch, 0)), 1)
    r["velocita"] = round(m.v, 3)
    return r
