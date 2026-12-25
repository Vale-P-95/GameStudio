"""Motore di posa per le clip delle creature a quattro zampe: curve morbide, corpo in FK, piedi piantati in IK.

Solo numpy, nessuna dipendenza da Blender: lo usano sia l'esportatore (`esporta_clip.py`, dentro Blender) sia i
controlli (`controlla_clip.py`). Convenzioni dello scheletro di `rig_quadruped.py`: metri, Z in alto, muso verso -Y,
lato sinistro (.L) verso +X. Le rotazioni sono date sugli assi del mondo a riposo, in gradi:
  pitch (X) positivo = il muso scende, la coda sale, la zampa va indietro;
  yaw (Z) positivo = il muso gira verso la sua sinistra; roll (Y).
"""
import math

import numpy as np

LEGS = ("hind.L", "front.L", "hind.R", "front.R")


# ---------------------------------------------------------------- curve
def smooth(x, a=0.0, b=1.0):
    """Passaggio 0-1 fra a e b, con velocità e accelerazione nulle agli estremi."""
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * t * (t * (6 * t - 15) + 10)


class Curve:
    """Curva cubica C1 per punti (tempo, valore). Le tangenti sono monotòne: niente rimbalzi non voluti.

    I rimbalzi (superamento e assestamento) si scrivono come punti, così restano una scelta.
    """

    def __init__(self, keys, period=None):
        keys = sorted((float(t), float(v)) for t, v in keys)
        self.period = period
        if period:
            keys = ([(t - period, v) for t, v in keys] + keys + [(t + period, v) for t, v in keys])
        self.t = np.array([k[0] for k in keys])
        self.v = np.array([k[1] for k in keys])
        n = len(keys)
        self.m = np.zeros(n)
        if n > 2:
            h, d = np.diff(self.t), np.diff(self.v) / np.diff(self.t)
            for i in range(1, n - 1):
                if d[i - 1] * d[i] > 0:
                    w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                    self.m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def __call__(self, t):
        if self.period:
            t = t % self.period
        if len(self.t) == 1 or t <= self.t[0]:
            return float(self.v[0])
        if t >= self.t[-1]:
            return float(self.v[-1])
        i = int(np.searchsorted(self.t, t, side="right")) - 1
        h = self.t[i + 1] - self.t[i]
        s = (t - self.t[i]) / h
        s2, s3 = s * s, s * s * s
        return float((2 * s3 - 3 * s2 + 1) * self.v[i] + (s3 - 2 * s2 + s) * h * self.m[i]
                     + (3 * s2 - 2 * s3) * self.v[i + 1] + (s3 - s2) * h * self.m[i + 1])


# ---------------------------------------------------------------- rotazioni
def rot(pitch=0.0, yaw=0.0, roll=0.0):
    p, y, r = (math.radians(a) for a in (pitch, yaw, roll))
    cx, sx, cz, sz, cy, sy = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    return rz @ rx @ ry


def unit(v):
    return v / (np.linalg.norm(v) + 1e-12)


def frame_of(along, pole):
    e1 = unit(along)
    e3 = unit(np.cross(e1, pole))
    return np.stack([e1, np.cross(e3, e1), e3], axis=1)


def bone_frame(along, normal):
    """Terna di un segmento che sta nel piano di normale `normal`: non si ribalta quando l'avambraccio si ripiega oltre i 90 gradi."""
    e1 = unit(along)
    return np.stack([e1, np.cross(normal, e1), normal], axis=1)


class Skeleton:
    def __init__(self, names, rest_rot, heads, tails, parents, probes=None):
        self.names = [str(n) for n in names]
        self.i = {n: k for k, n in enumerate(self.names)}
        self.R, self.H, self.T, self.P = (np.asarray(a) for a in (rest_rot, heads, tails, parents))
        self.probes = probes or {}  # punti estremi della pelle per osso: servono a vedere se il corpo entra nel terreno
        self.height = float(max(self.H[:, 2].max(), self.T[:, 2].max()))
        self.tails = sorted(n for n in self.names if n.startswith("tail_"))
        self.necks = sorted(n for n in self.names if n.startswith("neck_"))
        self.spines = sorted(n for n in self.names if n.startswith("spine_")) + ["chest"]
        self.ball = {leg: self.H[self.i[self._n(leg, "toe")]].copy() for leg in LEGS}

    @classmethod
    def load(cls, path):
        z = np.load(path)
        names = [str(n) for n in z["names"]]
        main = z["W"].argmax(1)
        dirs = np.array([[0, 0, -1], [0, -1, -1], [0, 1, -1], [1, 0, -1], [-1, 0, -1], [0, -1, 0], [0, 1, 0]], float)
        probes = {}
        for k, n in enumerate(names):
            pts = z["V"][main == k]
            if len(pts) > 20 and not n.startswith(("front_", "hind_")):
                probes[n] = pts[(pts @ dirs.T).argmax(0)]
        return cls(names, z["R"], z["H"], z["T"], z["P"], probes)

    def lowest(self, D, X, only=None):
        """Punto più basso del corpo, zampe escluse: (quota, osso). `only`: prefissi delle ossa da guardare."""
        best = (9.0, "")
        for n, pts in self.probes.items():
            if only and not n.startswith(only):
                continue
            k = self.i[n]
            z = float((X[k][2] + (pts - self.H[k]) @ D[k][2]).min())
            best = min(best, (z, n))
        return best

    @staticmethod
    def _n(leg, part):
        limb, side = leg.split(".")
        return f"{limb}_{part}.{side}"

    def solve(self, pose):
        """pose -> (delta globali, posizioni delle teste, misure dell'IK).

        pose["rot"][osso] = (pitch, yaw, roll); pose["hips"] = spostamento del bacino;
        pose["slide"][zampa] = avanzamento della spalla o dell'anca (la scapola scorre sul torace);
        pose["foot"][zampa] = dict(pos=base del piede a terra, phi=tallone alzato, yaw=, toe=).
        """
        n = len(self.names)
        D, X = np.tile(np.eye(3), (n, 1, 1)), self.H.copy()
        info = {}
        leg_bones = {self._n(leg, p) for leg in LEGS for p in ("upper", "lower", "foot", "toe")}
        for k, name in enumerate(self.names):
            if name in leg_bones:
                continue
            par = self.P[k]
            Dp = D[par] if par >= 0 else np.eye(3)
            Xp = X[par] if par >= 0 else np.zeros(3)
            Hp = self.H[par] if par >= 0 else np.zeros(3)
            X[k] = Xp + Dp @ (self.H[k] - Hp)
            if name == "hips":
                X[k] = X[k] + np.asarray(pose.get("hips", (0, 0, 0)))
            D[k] = Dp @ rot(*pose["rot"].get(name, (0, 0, 0)))
        for leg in LEGS:
            u, lo, ft, toe = (self.i[self._n(leg, p)] for p in ("upper", "lower", "foot", "toe"))
            par = self.P[u]
            hip = X[par] + D[par] @ (self.H[u] - self.H[par] + np.array([0, pose.get("slide", {}).get(leg, 0.0), 0]))
            f = pose["foot"][leg]
            yaw = rot(0, f.get("yaw", 0.0), 0)
            ball = np.asarray(f["pos"], float)
            tuck, off = f.get("tuck", (0.0, (0, 0, 0)))
            if tuck > 0:  # zampa staccata da terra: segue il torace invece del terreno
                held = X[par] + D[par] @ (self.H[toe] + np.asarray(off) - self.H[par])
                ball = (1 - tuck) * ball + tuck * held
                ball[2] = max(ball[2], self.ball[leg][2])  # mentre si stacca, con il petto basso, non scava nel terreno
            a = np.linalg.norm(self.H[lo] - self.H[u])
            b = np.linalg.norm(self.H[ft] - self.H[lo])
            reach = pose.get("reach", 0.985) * (a + b)

            def leg_at(phi):
                turn = yaw @ rot(phi, 0, f.get("roll", 0.0))
                ank = ball - turn @ (self.H[toe] - self.H[ft])
                return turn, ank, np.linalg.norm(ank - hip)

            phi = f["phi"]
            Df, ankle, d = leg_at(phi)
            if d > reach:  # come un animale vero, prima di staccarsi il piede alza il tallone
                lo_p, hi_p = phi, min(phi + 60.0, 80.0)
                tries = [(leg_at(q)[2], q) for q in np.linspace(lo_p, hi_p, 25)]
                ok = [q for dist, q in tries if dist <= reach]
                if ok:
                    hi_p, lo_p = ok[0], max(phi, ok[0] - (hi_p - phi) / 24)
                    for _ in range(12):
                        mid = 0.5 * (lo_p + hi_p)
                        lo_p, hi_p = (lo_p, mid) if leg_at(mid)[2] <= reach else (mid, hi_p)
                    phi = hi_p
                else:
                    phi = min(tries)[1]
                Df, ankle, d = leg_at(phi)
            soft = f.get("soft", 0.0)
            if soft > 0:  # in volo la zampa non è mai una stecca tesa: vicino al limite cede a poco a poco e il ginocchio resta piegato
                near, far = 0.80 * (a + b), 0.95 * (a + b)
                if d > near:
                    bent = near + (far - near) * (1 - math.exp((near - d) / (far - near)))
                    ankle = hip + (ankle - hip) * ((1 - soft) + soft * bent / d)
                    d = np.linalg.norm(ankle - hip)
            line = ankle - hip
            over = max(0.0, d - reach)
            pull = line * (over / d) if over > 0 else np.zeros(3)
            if over > 0:  # la zampa non arriva: si tende e il piede la segue, l'errore finisce nelle misure
                ankle = hip + line / d * reach
                line, d = ankle - hip, reach
            # gomito indietro (+Y), ginocchio in avanti (-Y), girati con il corpo
            sgn = 1.0 if leg.startswith("front") else -1.0
            side = 1.0 if leg.endswith("L") else -1.0
            pole0 = np.array([side * f.get("splay", 0.25), sgn, 0.0])
            pole1 = 0.5 * (D[par] + yaw) @ pole0
            line0 = self.H[ft] - self.H[u]
            F0, F1 = frame_of(line0, pole0), frame_of(line, pole1)
            ca = np.clip((a * a + d * d - b * b) / (2 * a * d), -1, 1)
            knee = hip + a * (F1[:, 0] * ca + F1[:, 1] * math.sqrt(1 - ca * ca))
            D[u] = bone_frame(knee - hip, F1[:, 2]) @ frame_of(self.H[lo] - self.H[u], F0[:, 1]).T
            D[lo] = bone_frame(ankle - knee, F1[:, 2]) @ frame_of(self.H[ft] - self.H[lo], F0[:, 1]).T
            D[ft] = Df
            D[toe] = yaw @ rot(f.get("toe", 0.0))
            X[u], X[lo], X[ft] = hip, knee, ankle
            X[toe] = ankle + Df @ (self.H[toe] - self.H[ft])
            info[leg] = {"over": over, "phi": phi, "pull": pull, "ball": X[toe].copy(), "stance": f.get("stance", False),
                         "ground": f.get("ground", 0.0)}
        return D, X, info

    def basis(self, D, X):
        """Rotazioni e spostamenti locali (pose bone `matrix_basis`) dalle posizioni globali."""
        n = len(self.names)
        rots, locs = np.empty((n, 3, 3)), np.empty((n, 3))
        for k in range(n):
            par = self.P[k]
            Dp = D[par] if par >= 0 else np.eye(3)
            Xp = X[par] if par >= 0 else np.zeros(3)
            Hp = self.H[par] if par >= 0 else np.zeros(3)
            rots[k] = self.R[k].T @ (Dp.T @ D[k]) @ self.R[k]
            locs[k] = self.R[k].T @ (Dp.T @ (X[k] - Xp) - (self.H[k] - Hp))
        return rots, locs


# ---------------------------------------------------------------- passo
class Gait:
    """Traiettoria dei piedi sul posto: in appoggio il piede scorre indietro alla velocità del terreno, senza scivolare.

    period, duty (quota in appoggio), stride (metri coperti in appoggio), lift, phases per zampa.
    """

    def __init__(self, sk, period, duty, stride, lift, phases, narrow=1.0, heel=45.0, curl=70.0, bias=None):
        self.sk, self.period, self.duty, self.stride, self.lift = sk, period, duty, stride, lift
        self.phases, self.narrow, self.heel, self.curl = phases, narrow, heel, curl
        self.bias = bias or {}
        self.speed = stride / (duty * period)

    def foot(self, leg, t):
        u = (t / self.period - self.phases[leg]) % 1.0
        x, y, z = self.sk.ball[leg]
        limb = leg.split(".")[0]
        y += self.bias.get(limb, 0.0)
        half = self.stride / 2
        if u < self.duty:
            s = u / self.duty
            phi = self.heel * smooth(s, 0.62, 1.12)
            return {"pos": (x * self.narrow, y - half + self.stride * s, z + 0.0), "phi": phi, "toe": 0.0,
                    "stance": True, "ground": self.speed}
        s = (u - self.duty) / (1 - self.duty)
        v = self.stride / self.duty * (1 - self.duty)  # stessa velocità del terreno a inizio e fine volo
        s2, s3 = s * s, s ** 3
        yy = ((2 * s3 - 3 * s2 + 1) * half + (s3 - 2 * s2 + s) * v + (3 * s2 - 2 * s3) * -half + (s3 - s2) * v)
        up = math.sin(math.pi * s ** 0.8) ** 2
        phi0 = self.heel * smooth(1.0, 0.62, 1.12)
        phi = Curve([(0, phi0), (0.35, self.curl), (0.8, -6), (1, 0)])(s)
        return {"pos": (x * self.narrow, y + yy, z + self.lift * up), "phi": phi, "toe": (phi * 0.55 * (1 - s)) * smooth(s, 0, 0.4) + 6 * up,
                "stance": False}


def blend_feet(a, b, w):
    if w <= 0:
        return a
    if w >= 1:
        return b
    out = {"pos": tuple((1 - w) * p + w * q for p, q in zip(a["pos"], b["pos"])), "stance": False}
    for k in ("phi", "toe", "yaw", "roll"):
        out[k] = (1 - w) * a.get(k, 0.0) + w * b.get(k, 0.0)
    return out


# ---------------------------------------------------------------- assestamento
class Settle:
    """Corregge una clip già scritta come farebbe la fisica: i piedi piantati trattengono il corpo, il suolo la testa.

    Per ogni fotogramma misura quanto il bacino va spostato perché le zampe in appoggio arrivino a terra e quanto collo
    e coda vanno alzati per non entrare nel terreno; poi ammorbidisce le correzioni nel tempo e le riapplica.
    `clearance` e `arm` (braccio minimo e margine) sono in metri: per creature piccole vanno rimpiccioliti.
    """

    FPS = 60

    def __init__(self, sk, clip, rounds=9, clearance=0.02, width=2.2, arm=(0.5, 0.4)):
        self.inner, self.clip = clip.pose, clip
        self.n = clip.frames(self.FPS) + 1
        self.hips = np.zeros((self.n, 3))
        self.lift = {"neck": np.zeros(self.n), "tail": np.zeros(self.n)}
        self.sk = sk
        for r in range(rounds):
            pull, up = np.zeros_like(self.hips), {k: np.zeros(self.n) for k in self.lift}
            for f in range(self.n):
                D, X, info = sk.solve(self.pose(f / self.FPS))
                for leg in LEGS:
                    if info[leg]["stance"] and info[leg]["over"] > 0:
                        pull[f] += info[leg]["pull"] * 0.8
                z, _ = sk.lowest(D, X, ("spine", "chest", "hips"))
                pull[f, 2] += max(0.0, clearance - z) * 0.8  # la pancia si appoggia, non affonda
                for part, start in (("neck", ("neck", "head")), ("tail", ("tail",))):
                    z, bone = sk.lowest(D, X, start)
                    if z < clearance:
                        k = sk.i[bone]
                        root = X[sk.i[sk.necks[0] if part == "neck" else sk.tails[0]]]
                        reach = max(arm[0], float(np.linalg.norm((X[k] - root)[:2])) + arm[1])
                        up[part][f] = math.degrees((clearance - z) / reach) * 0.8
            self.hips += self._soft(pull, width, spread=2)
            for k in up:
                self.lift[k] += self._soft(up[k][:, None], width, spread=2)[:, 0]
        clip.pose = self.pose

    def _soft(self, a, sigma, spread):
        """Allarga il picco di qualche fotogramma e lo sfuma: la correzione arriva prima del bisogno e senza scatti."""
        loop, n = self.clip.loop, self.n - 1 if self.clip.loop else self.n
        pad = 12
        ix = np.arange(-pad, n + pad)
        b = a[:n][ix % n] if loop else np.where(((ix >= 0) & (ix < n))[:, None], a[np.clip(ix, 0, n - 1)], 0.0)
        mag = np.linalg.norm(b, axis=1)
        wide = np.array([b[max(0, i - spread):i + spread + 1][mag[max(0, i - spread):i + spread + 1].argmax()] for i in range(len(b))])
        k = np.exp(-0.5 * (np.arange(-8, 9) / sigma) ** 2)
        k /= k.sum()
        out = np.stack([np.convolve(wide[:, c], k, mode="same") for c in range(a.shape[1])], axis=1)[pad:pad + n]
        if loop:
            return np.concatenate([out, out[:1]])
        fade = np.array([smooth(i, 0, 5) * (1 if self.clip.hold_end else smooth(n - 1 - i, 0, 8)) for i in range(n)])
        return out * fade[:, None]

    def pose(self, t):
        p = self.inner(t)
        x = min(max(t * self.FPS, 0.0), self.n - 1.0)
        i = min(int(x), self.n - 2)
        w = x - i
        at = lambda a: (1 - w) * a[i] + w * a[i + 1]  # noqa: E731
        p["hips"] = np.asarray(p["hips"]) + at(self.hips)
        for part, sign, bones in (("neck", -1, self.sk.necks), ("tail", 1, self.sk.tails)):
            d = sign * at(self.lift[part]) / len(bones)
            for b in bones:
                r = p["rot"].get(b, (0, 0, 0))
                p["rot"][b] = (r[0] + d, r[1], r[2])
        return p


class Fluida:
    """Toglie gli scatti ai piedi: il tallone che si alza per arrivare a terra parte prima e segue una curva morbida.

    `Skeleton.solve` cerca fotogramma per fotogramma il tallone minimo con cui la zampa arriva: con la gamba quasi tesa
    quel minimo cambia di colpo, e caviglia e dita scattano a ogni passo. Qui la ricerca si fa una volta su tutta la clip,
    si allarga e si sfuma nel tempo, e `solve` riceve angoli già morbidi. Va applicata dopo `Settle`.
    `tesa` è la quota di gamba tesa a cui il tallone comincia a cedere: sotto 0,985 il ginocchio non arriva mai allo schiocco.
    """

    FPS = 60

    def __init__(self, sk, clip, sigma=2.0, spread=3, tesa=0.95):
        self.inner, self.loop, self.n = clip.pose, clip.loop, clip.frames(self.FPS) + 1
        self.angles = {leg: {} for leg in LEGS}
        given = {leg: {"phi": np.zeros(self.n), "toe": np.zeros(self.n), "need": np.zeros(self.n), "air": np.zeros(self.n)}
                 for leg in LEGS}
        walks = any(not foot.get("stance", False) for f in range(self.n) for foot in self.inner(f / self.FPS)["foot"].values())
        for f in range(self.n):
            pose = self.inner(f / self.FPS)
            pose["reach"] = tesa if walks else 0.985  # da fermo il tallone non deve lavorare a ogni respiro
            info = sk.solve(pose)[2]
            for leg in LEGS:
                foot, g = pose["foot"][leg], given[leg]
                g["phi"][f], g["toe"][f] = foot["phi"], foot.get("toe", 0.0)
                g["need"][f] = info[leg]["phi"] - foot["phi"]
                g["air"][f] = not foot.get("stance", False)
        for leg, g in given.items():
            need = self._padded(g["need"], spread + 12)
            wide = np.array([need[max(0, i - spread):i + spread + 1].max() for i in range(len(need))])[spread + 12:-(spread + 12)]
            self.angles[leg]["phi"] = self._smooth(g["phi"], sigma) + self._smooth(wide, sigma)
            self.angles[leg]["toe"] = self._smooth(g["toe"], sigma)
            self.angles[leg]["soft"] = self._airborne(g["air"])
        clip.pose = self.pose

    def _airborne(self, air, ramp=6):
        """0 con il piede a terra, 1 da `ramp` fotogrammi dopo lo stacco a `ramp` prima dell'appoggio, con passaggi morbidi."""
        a = self._padded(air, ramp)
        near = [min((abs(k) for k in range(-ramp, ramp + 1) if not a[i + ramp + k]), default=ramp) for i in range(self.n)]
        return np.array([smooth(d, 0, ramp) for d in near])

    def _padded(self, a, pad):
        ix = np.arange(-pad, self.n + pad)
        return a[ix % (self.n - 1)] if self.loop else a[np.clip(ix, 0, self.n - 1)]

    def _smooth(self, a, sigma):
        k = np.exp(-0.5 * (np.arange(-10, 11) / sigma) ** 2)
        return np.convolve(self._padded(a, 10), k / k.sum(), mode="valid")

    def pose(self, t):
        p = self.inner(t)
        x = min(max(t * self.FPS, 0.0), self.n - 1.0)
        for leg in LEGS:
            for part, curve in self.angles[leg].items():
                p["foot"][leg][part] = float(np.interp(x, np.arange(self.n), curve))
        return p


# ---------------------------------------------------------------- misure
def foot_snap(sk, frames):
    """Cambio di velocità angolare più brusco fra due fotogrammi, nelle ossa delle zampe: (gradi per fotogramma, osso, fotogramma)."""
    best = (0.0, "", 0)
    for k, name in enumerate(sk.names):
        if not name.startswith(("front_", "hind_")):
            continue
        D = np.array([f[0][k] for f in frames])
        rel = np.einsum("fji,fjk->fik", D[:-1], D[1:])
        w = np.degrees(np.stack([rel[:, 2, 1] - rel[:, 1, 2], rel[:, 0, 2] - rel[:, 2, 0], rel[:, 1, 0] - rel[:, 0, 1]], axis=1) / 2)
        w = np.einsum("fij,fj->fi", D[:-1], w)
        a = np.linalg.norm(np.diff(w, axis=0), axis=1)
        if len(a) and a.max() > best[0]:
            best = (float(a.max()), name, int(a.argmax()) + 1)
    return best


def measure(sk, clip, fps):
    """Difetti misurabili di una clip: strappi, scatti, piedi che scivolano o entrano nel terreno, IK corta, chiusura."""
    frames = [sk.solve(clip.pose(i / fps)) for i in range(clip.frames(fps) + 1)]
    basis = [sk.basis(D, X) for D, X, _ in frames]
    worst, jerk = (0.0, ""), (0.0, "")
    vel = np.zeros((len(frames) - 1, len(sk.names), 3))
    for f in range(len(frames) - 1):
        rel = np.einsum("bji,bjk->bik", basis[f][0], basis[f + 1][0])
        ang = np.degrees(np.arccos(np.clip((np.trace(rel, axis1=1, axis2=2) - 1) / 2, -1, 1)))
        k = int(ang.argmax())
        worst = max(worst, (float(ang[k]) * fps / 60, f"{sk.names[k]} @{f / fps:.2f}s"))
        vel[f] = (frames[f + 1][1] - frames[f][1]) * fps
    acc = np.linalg.norm(np.diff(vel, axis=0), axis=2)  # salto di velocità fra due fotogrammi, m/s
    if len(acc):
        f, k = np.unravel_index(acc.argmax(), acc.shape)
        jerk = (float(acc[f, k]), f"{sk.names[k]} @{f / fps:.2f}s")
    snap = foot_snap(sk, frames)
    slip = over = 0.0
    low = 1.0
    for f in range(len(frames)):
        for leg in LEGS:
            a = frames[f][2][leg]
            if a["stance"]:  # in volo la zampa può restare tesa
                over = max(over, a["over"])
            low = min(low, a["ball"][2] - sk.ball[leg][2])
            if f and a["stance"] and frames[f - 1][2][leg]["stance"]:
                step = (a["ball"] - frames[f - 1][2][leg]["ball"])[:2] * fps - np.array([0, a["ground"]])
                slip = max(slip, float(np.linalg.norm(step)))
    belly = min((sk.lowest(D, X) + (f / fps,) for f, (D, X, _) in enumerate(frames)), default=(0, "", 0))
    close = 0.0
    if clip.loop:
        close = float(np.abs(frames[0][1] - frames[-1][1]).max())
    return {"clip": clip.name, "durata": round(clip.length, 3), "velocita": round(clip.speed, 3),
            "gradi_per_60esimo": [round(worst[0], 1), worst[1]], "salto_velocita": [round(jerk[0], 2), jerk[1]],
            "scatto_piedi": [round(snap[0], 1), f"{snap[1]} @{snap[2] / fps:.2f}s"], "scivolamento_m_s": round(slip, 3), "ik_corta_m": round(over, 3), "sotto_terra_m": round(-min(0, low), 3),
            "chiusura_m": round(close, 4),
            "corpo_in_terra_m": [round(max(0.0, -belly[0]), 3), f"{belly[1]} @{belly[2]:.2f}s"]}
