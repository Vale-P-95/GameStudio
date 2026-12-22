"""Motore di posa per creature a molti colli e molte code (Orochi): niente zampe, colli a lunghezza costante, code a terra.

Stesse convenzioni di `motore.py`: metri, Z in alto, muso verso -Y. Ogni collo è descritto da dove va la testa, non da
angoli osso per osso: la curva parte dalla forma a riposo, si raddrizza quando la testa si allunga e si piega a S quando
si ritrae, sempre con la stessa lunghezza. Le ossa seguono la curva con rotazioni minime, e la torsione che serve alla
testa si distribuisce lungo il collo, così la pelle non si strozza.

Posa: {"body": {osso: (pitch, yaw, roll)}, "hips": (x, y, z), "neck": {n: Neck}, "tail": {n: (yaw[k], lift[k])}}
"""

import math

import numpy as np
from motore import rot, unit

DENSE = 4  # punti della curva per osso
TONGUE_OUT = "tongue_1"


def about(axis, deg):
    """Rotazione di `deg` gradi attorno a un asse unitario."""
    a, (x, y, z) = math.radians(deg), axis
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(a) * k + (1 - math.cos(a)) * (k @ k)


def least(a, b):
    """Rotazione minima che porta il versore a su b."""
    v, c = np.cross(a, b), float(a @ b)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


class Neck:
    """Posa di un collo. `move`: spostamento della testa (avanti, a sinistra, in alto) in frazioni della lunghezza del collo."""

    __slots__ = ("move", "pitch", "yaw", "roll", "jaw", "wave", "tongue", "lick")

    def __init__(self, move=(0, 0, 0), pitch=0.0, yaw=0.0, roll=0.0, jaw=0.0, wave=None, tongue=0.0, lick=(0.0, 0.0)):
        self.move, self.pitch, self.yaw, self.roll = move, pitch, yaw, roll
        self.jaw, self.wave, self.tongue, self.lick = jaw, wave, tongue, lick


class ChainSkeleton:
    def __init__(self, names, rest_rot, heads, tails, parents, probes=None):
        self.names = [str(n) for n in names]
        self.i = {n: k for k, n in enumerate(self.names)}
        self.R, self.H, self.T, self.P = (np.asarray(a, float) for a in (rest_rot, heads, tails, parents))
        self.P = self.P.astype(int)
        self.probes = probes or {}
        self.necks, self.tails = {}, {}
        for name in self.names:
            kind, *rest = name.split("_")
            if kind in ("neck", "tail") and len(rest) == 2 and rest[1].isdigit():  # non le ossa di testa e lingua
                (self.necks if kind == "neck" else self.tails).setdefault(int(rest[0]), []).append(self.i[name])
        self.rest = {n: self._rest_neck(n, idx) for n, idx in self.necks.items()}
        self.tail_side = {}
        for n, idx in self.tails.items():  # ruotare in positivo attorno a questi assi alza la coda
            d = self.T[idx] - self.H[idx]
            self.tail_side[n] = [unit(np.array([v[1], -v[0], 0.0])) for v in d]

    @classmethod
    def load(cls, path):
        z = np.load(path)
        names = [str(n) for n in z["names"]]
        main = z["W"].argmax(1)
        rng = np.random.default_rng(0)
        probes = {}
        for k, n in enumerate(names):
            pts = z["V"][main == k]
            if len(pts) > 20:
                probes[n] = pts[rng.choice(len(pts), min(60, len(pts)), replace=False)]
                probes[n] = np.vstack([probes[n], pts[pts[:, 2].argmin()]])
        return cls(names, z["R"], z["H"], z["T"], z["P"], probes)

    def _rest_neck(self, n, idx):
        head, jaw = self.i[f"neck_{n}_head"], self.i[f"neck_{n}_jaw"]
        joints = np.vstack([self.H[idx], self.H[head]])
        ln = np.linalg.norm(np.diff(joints, axis=0), axis=1)
        t = np.linspace(0, len(idx), DENSE * len(idx) + 1)
        k = np.minimum(t.astype(int), len(idx) - 1)
        dense = joints[k] + (t - k)[:, None] * (joints[k + 1] - joints[k])
        fwd = unit(self.T[head] - self.H[head])
        side = unit(np.cross(fwd, unit(self.T[jaw] - self.H[jaw])))  # rotazione positiva = muso giù, mandibola aperta
        flat = unit(np.array([fwd[0], fwd[1], 0.0]))
        s = np.r_[0, np.cumsum(ln)] / ln.sum()
        return {
            "joints": joints,
            "ln": ln,
            "L": float(ln.sum()),
            "dense": dense,
            "s": np.interp(t, np.arange(len(s)), s),
            "at": s,
            "fwd": fwd,
            "side": side,
            "flat": flat,
            "left": np.array([-flat[1], flat[0], 0.0]),
            "d0": unit(joints[1] - joints[0]),
            "d1": unit(joints[-1] - joints[-2]),
        }

    # ------------------------------------------------------------ collo
    @staticmethod
    def _hermite(p0, p1, m0, m1, s):
        s = s[:, None]
        s2, s3 = s * s, s**3
        return (2 * s3 - 3 * s2 + 1) * p0 + (s3 - 2 * s2 + s) * m0 + (3 * s2 - 2 * s3) * p1 + (s3 - s2) * m1

    @staticmethod
    def _lean(tangent, chord, w):
        """Tangente piegata verso la corda quanto più le è contraria: evita i tornanti alla radice e sotto la testa."""
        c = unit(chord)
        return unit(tangent + w * (1 - float(tangent @ c)) * c)

    def _soft_curve(self, p0, p1, d0, d1, L, s):
        c = p1 - p0
        return self._hermite(p0, p1, self._lean(d0, c, 0.35) * L * 0.7, self._lean(d1, c, 0.9) * L * 0.5, s)

    def _shape(self, r, base, Db, target, turn, wave):
        """Curva a lunghezza costante dalla radice alla testa; torna i punti delle ossa e quanto manca per arrivare."""
        s, L = r["s"], r["L"]
        j0, j1 = r["joints"][0], r["joints"][-1]
        # oltre la distanza di riposo la testa rallenta fino a collo teso, senza urtare contro il limite
        away = target - base
        far, near = float(np.linalg.norm(away)), max(0.9 * L, float(np.linalg.norm(j1 - j0)))
        lack, most = 0.0, 0.998 * L
        if far > near:
            stop = near + (most - near) * math.tanh((far - near) / (most - near))
            lack, target = far - stop, base + away * stop / far
        # forma piena = curva morbida verso la testa + forma a riposo + onda + piega a S se la testa si è ritratta
        rest_curve = self._soft_curve(j0, j1, r["d0"], r["d1"], L, s)
        full = self._soft_curve(base, target, Db @ r["d0"], turn @ r["d1"], L, s) + (r["dense"] - rest_curve) @ Db.T
        if wave is not None:
            full = full + wave(s) * L
        chord = target - base
        back = -(Db @ r["flat"])
        back = back - unit(chord) * (back @ unit(chord))
        short = max(0.0, 1 - np.linalg.norm(chord) / np.linalg.norm(j1 - j0))
        full = full + (short * short / (short + 0.06) * L * 0.9 * np.sin(2 * np.pi * s) * np.sin(np.pi * s))[:, None] * back
        # quanto scostarsi dalla retta radice-testa: la lunghezza cresce sempre con k, quindi la soluzione è una sola e non salta
        line = base + s[:, None] * chord
        lo, hi = 0.0, 4.0
        for _ in range(30):
            k = (lo + hi) / 2
            ln = float(np.linalg.norm(np.diff(line + k * (full - line), axis=0), axis=1).sum())
            lo, hi = (k, hi) if ln < L else (lo, k)
        q = line + (lo + hi) / 2 * (full - line)
        a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        pts = np.stack([np.interp(r["at"] * a[-1], a, q[:, c]) for c in range(3)], 1)
        # le ossa prendono la direzione della curva; quel poco che manca alla testa si spalma su tutte, senza spigoli
        step = np.diff(pts, axis=0)
        for _ in range(4):
            way = r["ln"][:, None] * step / np.linalg.norm(step, axis=1, keepdims=True)
            step = way + 0.8 * (target - base - way.sum(0)) * (r["ln"] / L)[:, None]
        way = r["ln"][:, None] * step / np.linalg.norm(step, axis=1, keepdims=True)
        pts = base + np.vstack([np.zeros(3), np.cumsum(way, axis=0)])
        return pts, lack

    def _neck(self, n, p, D, X, ways=None, dry=False):
        idx, r = self.necks[n], self.rest[n]
        par = self.P[idx[0]]
        Db = D[par]
        base = X[par] + Db @ (self.H[idx[0]] - self.H[par])
        axes = np.stack([r["flat"], r["left"], [0, 0, 1.0]])
        target = base + Db @ (r["joints"][-1] - r["joints"][0]) + (np.asarray(p.move) @ axes) * r["L"]
        aim = rot(0, p.yaw, 0) @ about(r["side"], p.pitch) @ about(r["fwd"], p.roll)
        half = rot(0, p.yaw * 0.7, 0) @ about(r["side"], p.pitch * 0.9)
        pts, lack = self._shape(r, base, Db, target, half, p.wave)
        if dry:
            return np.diff(pts, axis=0)
        if ways is not None:  # collo ammorbidito nel tempo: vedi `solve_at`
            pts = base + np.vstack([np.zeros(3), np.cumsum(ways * (r["ln"] / np.linalg.norm(ways, axis=1))[:, None], axis=0)])
        Dk, seq = Db, []
        for k in range(len(idx)):
            rest = unit(r["joints"][k + 1] - r["joints"][k])
            Dk = least(unit(Dk @ rest), unit(pts[k + 1] - pts[k])) @ Dk
            seq.append(Dk)
        # torsione residua fra l'ultimo osso e la testa, distribuita verso la punta
        axis = unit(pts[-1] - pts[-2])
        rel = aim @ seq[-1].T
        curl = np.array([rel[2, 1] - rel[1, 2], rel[0, 2] - rel[2, 0], rel[1, 0] - rel[0, 1]])
        twist = 2 * math.degrees(math.atan2(float(curl @ axis), 1 + float(np.trace(rel))))
        for k, i in enumerate(idx):
            w = ((k + 1) / len(idx)) ** 1.5
            D[i] = about(unit(pts[k + 1] - pts[k]), twist * w) @ seq[k]
            X[i] = pts[k]
        h, j = self.i[f"neck_{n}_head"], self.i[f"neck_{n}_jaw"]
        t1, t2 = self.i[f"neck_{n}_tongue_1"], self.i[f"neck_{n}_tongue_2"]
        D[h], X[h] = aim, pts[-1]
        D[j], X[j] = aim @ about(r["side"], p.jaw), X[h] + aim @ (self.H[j] - self.H[h])
        up, sideways = p.lick
        D[t1] = aim @ about(r["side"], p.jaw * 0.72 - up * 0.4) @ rot(0, sideways * 0.4, 0)
        X[t1] = X[j] + D[j] @ (self.H[t1] - self.H[j]) + D[t1] @ r["fwd"] * p.tongue
        D[t2] = D[t1] @ about(r["side"], -up) @ rot(0, sideways, 0)
        X[t2] = X[t1] + D[t1] @ (self.H[t2] - self.H[t1])
        return lack

    # ------------------------------------------------------------ tutto il corpo
    def solve_at(self, clip, t, spread=0.028):
        """Posa della clip al tempo t con i colli mediati su cinque istanti vicini: una frustata resta veloce ma non strappa."""
        near = []
        for k, w in zip((-2, -1, 0, 1, 2), (0.12, 0.23, 0.30, 0.23, 0.12)):
            q = t + k * spread
            q = q % clip.length if clip.loop else min(clip.length, max(0.0, q))
            near.append((w, self.solve(clip.pose(q), dry=True)))
        ways = {n: sum(w * a[n] for w, a in near) for n in self.necks}
        return self.solve(clip.pose(t), ways)

    def solve(self, pose, ways=None, dry=False):
        n = len(self.names)
        D, X = np.tile(np.eye(3), (n, 1, 1)), self.H.copy()
        for name in ("hips", "spine_01", "chest"):
            i, par = self.i[name], self.P[self.i[name]]
            D[i] = D[par] @ rot(*pose["body"].get(name, (0, 0, 0)))
            X[i] = X[par] + D[par] @ (self.H[i] - self.H[par])
            if name == "hips":
                X[i] = X[i] + np.asarray(pose.get("hips", (0, 0, 0)), float)
        lack = {k: self._neck(k, pose["neck"].get(k) or Neck(), D, X, ways and ways[k], dry) for k in self.necks}
        if dry:
            return lack
        for k, idx in self.tails.items():
            yaw, lift = pose["tail"].get(k, (np.zeros(len(idx)), np.zeros(len(idx))))
            for j, i in enumerate(idx):
                par = self.P[i]
                X[i] = X[par] + D[par] @ (self.H[i] - self.H[par])
                D[i] = D[self.P[idx[0]]] @ rot(0, yaw[j], 0) @ about(self.tail_side[k][j], lift[j])
        return D, X, {"lack": lack, "ground": pose.get("ground", 0.0)}

    def basis(self, D, X):
        """Rotazioni e spostamenti locali di ogni osso rispetto al padre."""
        par = self.P
        up = par >= 0
        Dp = np.where(up[:, None, None], D[par], np.eye(3))
        Xp, Hp = np.where(up[:, None], X[par], 0), np.where(up[:, None], self.H[par], 0)
        Rt = self.R.transpose(0, 2, 1)
        rots = Rt @ Dp.transpose(0, 2, 1) @ D @ self.R
        local = np.einsum("nji,nj->ni", Dp, X - Xp) - (self.H - Hp)
        return rots, np.einsum("nij,nj->ni", Rt, local)

    def moves(self, name):
        """Ossa che hanno anche chiavi di posizione."""
        return name == "hips" or name.endswith(TONGUE_OUT)

    def skin(self, D, X, name):
        i = self.i[name]
        return (self.probes[name] - self.H[i]) @ D[i].T + X[i] if name in self.probes else None


def measure(sk, clip, fps):
    """Difetti misurabili: strappi, scatti, pelle sotto terra, colli che si incrociano, testa che non arriva, chiusura."""
    frames = [sk.solve_at(clip, i / fps) for i in range(clip.frames(fps) + 1)]
    names = np.array(sk.names)
    basis = np.array([sk.basis(D, X)[0] for D, X, _ in frames])
    rel = np.einsum("fbji,fbjk->fbik", basis[:-1], basis[1:])
    ang = np.degrees(np.arccos(np.clip((np.trace(rel, axis1=2, axis2=3) - 1) / 2, -1, 1))) * fps / 60
    f, k = np.unravel_index(ang.argmax(), ang.shape)
    worst = [round(float(ang[f, k]), 1), f"{names[k]} @{f / fps:.2f}s"]
    pos = np.array([X for _, X, _ in frames])
    acc = np.linalg.norm(np.diff(pos, 2, axis=0), axis=2) * fps * np.array(["tongue" not in n for n in names])  # la lingua guizza
    f, k = np.unravel_index(acc.argmax(), acc.shape)
    jerk = [round(float(acc[f, k]), 2), f"{names[k]} @{f / fps:.2f}s"]
    bend = np.degrees(np.arccos(np.clip((np.trace(basis, axis1=2, axis2=3) - 1) / 2, -1, 1)))
    neck = np.array(["neck_" in n and n[-2:].isdigit() or n.endswith("head") for n in names])
    f, k = np.unravel_index((bend * neck).argmax(), bend.shape)
    fold = [round(float(bend[f, k]), 1), f"{names[k]} @{f / fps:.2f}s"]
    low, near = (9.0, "", 0), (99.0, "", 0)
    rest_low = {n: float(p[:, 2].min()) for n, p in sk.probes.items()}
    for f in range(0, len(frames), 3):
        D, X, _ = frames[f]
        for n in sk.probes:
            z = float(sk.skin(D, X, n)[:, 2].min()) - min(0.0, rest_low[n])
            low = min(low, (z, n, f / fps))
        for a in sk.necks:
            for b in sk.necks:
                if a < b:
                    pa = np.vstack([X[sk.necks[a][4:]], X[[sk.i[f"neck_{a}_head"]]]])
                    pb = np.vstack([X[sk.necks[b][4:]], X[[sk.i[f"neck_{b}_head"]]]])
                    near = min(near, (float(np.linalg.norm(pa[:, None] - pb[None], axis=2).min()), f"{a}-{b}", f / fps))
    rest = {}
    for a in sk.necks:
        for b in sk.necks:
            if a < b:
                pa, pb = (np.vstack([sk.H[sk.necks[c][4:]], sk.H[[sk.i[f"neck_{c}_head"]]]]) for c in (a, b))
                rest[f"{a}-{b}"] = float(np.linalg.norm(pa[:, None] - pb[None], axis=2).min())
    lack = max(max(i["lack"].values()) for _, _, i in frames)
    close = float(np.abs(basis[0] - basis[-1]).max()) if clip.loop else 0.0
    return {
        "clip": clip.name,
        "durata": round(clip.length, 2),
        "gradi_per_60esimo": worst,
        "salto_velocita": jerk,
        "piega": fold,
        "sotto_terra_m": [round(max(0, -low[0]), 2), f"{low[1]} @{low[2]:.2f}s"],
        "colli_distanza_m": [round(near[0], 2), f"{near[1]} @{near[2]:.2f}s (a riposo {rest[near[1]]:.1f})"],
        "non_arriva_m": round(lack, 2),
        "chiusura": round(close, 4),
    }


LIMITS = {"gradi_per_60esimo": 25.0, "salto_velocita": 6.0, "piega": 75.0, "sotto_terra_m": 0.6, "non_arriva_m": 2.0, "chiusura": 0.002}
