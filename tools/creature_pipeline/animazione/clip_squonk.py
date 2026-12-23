"""Clip dello squonk (Cedar Deep): un animaletto che piange, si vergogna e scappa. Nessun attacco.

Usa il motore di `motore.py` e gli strati di `clip_quadrupede.py`, con uno strato in più per il volto: sguardo,
palpebre, sopracciglia, orecchie, mento che trema e pelle molle della pancia. Le palpebre girano attorno all'asse del
taglio dell'occhio, `asse_palpebra` in `[clips]` del toml.
"""
import math

import numpy as np

from clip_quadrupede import TAU, WALK_PHASES, Channels, Clip, Rig, Steps
from motore import LEGS, Curve, Gait, Settle, smooth

TROT = {"hind.L": 0.0, "front.R": 0.06, "hind.R": 0.5, "front.L": 0.56}


def about(axis, deg):
    """Rotazione attorno a un asse qualunque, scritta come (pitch, yaw, roll) del motore."""
    x, y, z = axis
    a = math.radians(deg)
    c, s, t = math.cos(a), math.sin(a), 1 - math.cos(a)
    m = np.array([[t * x * x + c, t * x * y - s * z, t * x * z + s * y],
                  [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
                  [t * x * z - s * y, t * y * z + s * x, t * z * z + c]])
    return (math.degrees(math.asin(max(-1, min(1, m[2, 1])))), math.degrees(math.atan2(-m[0, 1], m[1, 1])),
            math.degrees(math.atan2(-m[2, 0], m[2, 2])))


def blink(t, at, half=0.09, hold=0.03):
    """0-1-0: chiusura svelta, apertura più lenta."""
    return smooth(t, at - half, at) * (1 - smooth(t, at + hold, at + hold + 1.9 * half))


class Face:
    """Strato del volto. Ogni canale è una funzione del tempo; quelli non scritti valgono zero.

    shut 0-1 palpebre chiuse, wide 0-1 occhi sgranati, gx/gy sguardo in gradi (gy positivo = in basso), brow gradi
    (positivo = sopracciglio su al centro, più triste), ears gradi all'indietro, flop gradi in fuori, chin tremito.
    """

    def __init__(self, eyes, **ch):
        self.eyes, self.ch = eyes, ch

    def get(self, name, t):
        f = self.ch.get(name)
        return f(t) if f else 0.0

    def __call__(self, pose, t):
        r = pose["rot"]
        shut, wide = self.get("shut", t), self.get("wide", t)
        for side, s in (("L", 1), ("R", -1)):
            ax = self.eyes[side]
            r["lid_up." + side] = about(ax, 41 * shut - 13 * wide)
            r["lid_low." + side] = about(ax, -13 * shut + 5 * wide)
            r["eye." + side] = (self.get("gy", t), self.get("gx", t), 0)
            b = self.get("brow", t)
            r["brow." + side] = (-0.55 * b, 0, s * 0.8 * b)
            e, fl = self.get("ears", t - 0.03), self.get("flop", t - 0.03)
            whip = 34 * self.get("fling", t - 0.05)  # le due orecchie volano dalla stessa parte
            r["ear_01." + side] = (0.35 * e, s * 0.6 * e, -s * fl + whip)
            e, fl = self.get("ears", t - 0.09), self.get("flop", t - 0.09)
            r["ear_02." + side] = (0.35 * e, s * 0.5 * e, -s * 1.3 * fl + 1.1 * self.get("fling", t - 0.10) * 34)
        r["chin"] = (self.get("chin", t), 0, 0.5 * self.get("chin", t + 0.02))
        r["belly"] = (self.get("bpitch", t), 0, self.get("broll", t))


def clip(rig, name, n, ch, face, feet, loop=True, speed=0.0, slide=None, hold_end=False):
    def pose(t):
        p = rig.body(ch, t)
        face(p, t)
        for leg in LEGS:
            p["foot"][leg] = feet(leg, t)
            if slide:
                p["slide"][leg] = slide * (p["foot"][leg]["pos"][1] - rig.sk.ball[leg][1])
        return p
    return Clip(name, n, pose, loop=loop, speed=speed, hold_end=hold_end)


def pulses(t, times, up=0.10, down=0.30):
    """Singhiozzi: salita secca, discesa morbida."""
    return sum(smooth(t, a, a + up) * (1 - smooth(t, a + up, a + up + down)) for a in times)


def loop_noise(t, n, seed, k=(2, 3, 5)):
    """Rumore lento che si chiude su `n` secondi."""
    return sum(math.sin(TAU * q * t / n + seed * (i + 1.7)) / (i + 1.5) for i, q in enumerate(k))


def shiver(t, amp, hz=13.0):
    return amp * (math.sin(TAU * hz * t) + 0.5 * math.sin(TAU * hz * 1.5 * t + 1.0))


# ---------------------------------------------------------------- vita quotidiana
def idle(rig, eyes):
    """Sta in piedi a testa bassa, tira su col naso due volte, sbatte le palpebre, sposta il peso."""
    n = 6.0
    sniff = (2.30, 2.62, 4.95)

    def ch(c, t):
        a, sn = TAU * t / n, pulses(t, sniff, 0.09, 0.22)
        b = math.sin(4 * a)
        return {"x": .020 * math.sin(a), "z": .008 * b, "roll": 1.6 * math.sin(a), "spine": 5 - 1.6 * b, "bend": 2 * math.sin(a + .5),
                "twist": -1.2 * math.sin(a), "neck": 13 + 1.8 * b - 7 * sn, "head": 9 + 1.5 * math.sin(2 * a + 1) - 8 * sn,
                "nyaw": 5 * math.sin(a - .5), "hyaw": 4 * math.sin(a - .9) + 2 * math.sin(3 * a), "hroll": 3.5 * math.sin(2 * a - .3),
                "tail": -14 + 3 * math.sin(2 * a), "sway": 12 * math.sin(2 * a - .4)}.get(c, 0.0)
    face = Face(eyes, shut=lambda t: .22 + .78 * max(blink(t, 1.2), blink(t, 3.55), blink(t, 3.95), .55 * blink(t, 2.4, .1, .3)),
                gy=lambda t: 9 + 3 * loop_noise(t, n, 1), gx=lambda t: 7 * smooth(t, 1.1, 1.3) * (1 - smooth(t, 3.5, 3.65)) - 5 * smooth(t, 3.9, 4.05) * (1 - smooth(t, 5.5, 5.8)),
                brow=lambda t: 5 + 5 * pulses(t, sniff, .1, .5), ears=lambda t: 4 * math.sin(TAU * t / n) + 6 * pulses(t, sniff, .08, .3),
                flop=lambda t: 2 * math.sin(2 * TAU * t / n), chin=lambda t: 2.2 * math.sin(TAU * 7 * t) * (.3 + pulses(t, sniff, .1, .6)),
                bpitch=lambda t: 1.5 * math.sin(4 * TAU * t / n - .6), broll=lambda t: 3 * math.sin(TAU * t / n - .4))
    return clip(rig, "Idle", n, ch, face, lambda leg, t: rig.planted(leg))


SIT = {"y": .06, "z": -.25, "pitch": -18.0, "spine": 13.0, "neck": 30.0, "head": 20.0, "tail": 26.0}


def weep(rig, eyes):
    """Seduto, muso basso: singhiozza, alza il muso in un lungo lamento, poi scrolla via le lacrime come un cane bagnato."""
    n = 7.0
    sobs = (.25, .72, 1.12, 1.95, 2.35, 6.05, 6.50)
    howl = Curve([(0, 0), (2.75, 0), (2.95, -.12), (3.45, 1), (4.15, 1.06), (4.75, 0), (n, 0)])
    s0, s1 = 4.85, 5.70   # la scrollata

    def shake(t, lag=0.0):
        t = t - lag
        return math.sin(TAU * 5.9 * (t - s0)) * smooth(t, s0, s0 + .22) * (1 - smooth(t, s1 - .38, s1))

    def ch(c, t):
        a, s, k = TAU * t / n, pulses(t, sobs, .11, .30), howl(t)
        b, w = math.sin(3 * a), shiver(t, .5, 7) * smooth(k, .4, .9)
        v = {"y": SIT["y"], "z": SIT["z"] + .022 * s + .006 * b - .035 * k, "roll": .8 * math.sin(a) + 1.2 * shake(t), "pitch": SIT["pitch"] - 1.5 * s + 3 * k,
             "spine": SIT["spine"] - 5.5 * s - b - 6 * k, "neck": SIT["neck"] - 6.5 * s + 2 * b - 30 * k, "head": SIT["head"] - 4.5 * s - 25 * k + w,
             "nyaw": 3 * math.sin(a), "hyaw": 3 * math.sin(a + .6), "hroll": 3 * math.sin(a + 1) + 13 * shake(t), "nroll": 7 * shake(t, -.02),
             "tail": SIT["tail"], "sway": 14 * math.sin(a) + 20 * shake(t, .08)}
        return v.get(c, 0.0)
    face = Face(eyes, shut=lambda t: min(1.0, max(0.0, .42 + .10 * loop_noise(t, n, 2) + .55 * min(1, pulses(t, sobs, .12, .42)) + .5 * smooth(howl(t), .3, .9)
                                                 + .6 * smooth(t, s0 - .1, s0 + .1) * (1 - smooth(t, s1 - .1, s1 + .2)))),
                gy=lambda t: 13 - 8 * howl(t), gx=lambda t: 4 * math.sin(TAU * t / n), brow=lambda t: 9 + 6 * pulses(t, sobs, .1, .4) + 7 * howl(t),
                ears=lambda t: 7 + 9 * pulses(t, sobs, .09, .34) + 12 * howl(t), flop=lambda t: 5 * pulses(t, sobs, .07, .30),
                fling=shake, chin=lambda t: math.sin(TAU * 8 * t) * (1.0 + 2.6 * pulses(t, sobs, .15, .5) + 1.6 * howl(t)) + 5 * howl(t),
                bpitch=lambda t: 7 * pulses(t - .05, sobs, .1, .35), broll=lambda t: 3 * math.sin(TAU * t / n) + 6 * shake(t, .06))

    def feet(leg, t):
        if leg.startswith("front"):
            return rig.planted(leg)
        s = 1 if leg.endswith("L") else -1
        x, y, z = rig.sk.ball[leg]
        return rig.planted(leg, pos=(x + .014 * s, y - .040, z), yaw=22 * s, splay=.7)
    return clip(rig, "Weep", n, ch, face, feet)


def walk(rig, eyes):
    """Passetti corti e strascicati, testa a terra, la pelle che dondola in ritardo."""
    g = Gait(rig.sk, .80, .66, .40 * rig.h, .075 * rig.h, WALK_PHASES, narrow=.90, heel=30, curl=48)

    def ch(c, t):
        a = TAU * t / g.period
        return {"x": .038 * math.cos(a - .9), "z": -.03 - .014 * math.cos(2 * a - .7), "roll": 5.5 * math.cos(a - .9), "yaw": 5 * math.cos(a),
                "pitch": 1.4 * math.cos(2 * a - .2), "bend": -8 * math.cos(a - .3), "twist": -6 * math.cos(a - .7), "spine": 6 + 2 * math.sin(2 * a),
                "neck": 17 + 3.5 * math.cos(2 * a - 1.5), "nyaw": 5 * math.cos(a - .3), "head": 7 - 3.5 * math.cos(2 * a - 1.2),
                "hyaw": 2.5 * math.cos(a - .6), "hroll": 4 * math.cos(a - .4), "tail": -16 + 4 * math.cos(2 * a), "sway": -26 * math.cos(a - .2)}.get(c, 0.0)
    w = TAU / g.period
    face = Face(eyes, shut=lambda t: .30, gy=lambda t: 8, gx=lambda t: 5 * math.cos(w * t), brow=lambda t: 6,
                ears=lambda t: 5 * math.cos(2 * w * t - 1.8), flop=lambda t: 7 * math.cos(2 * w * t - 1.2), chin=lambda t: 1.2 * math.cos(2 * w * t - 1),
                bpitch=lambda t: 3.5 * math.cos(2 * w * t - 1.7), broll=lambda t: 9 * math.cos(w * t - 1.9))
    return clip(rig, "Walk", g.period, ch, face, lambda leg, t: g.foot(leg, t), speed=g.speed, slide=.16)


def run(rig, eyes):
    """Fuga: trotto precipitoso con saltelli, orecchie all'indietro, pancia che sobbalza."""
    g = Gait(rig.sk, .3333, .40, .50 * rig.h, .13 * rig.h, TROT, narrow=.86, heel=40, curl=70)

    def ch(c, t):
        a = TAU * t / g.period
        return {"x": .018 * math.cos(a - .5), "z": -.01 + .038 * math.sin(2 * a - 2.0), "roll": 4 * math.cos(a - .5), "yaw": 5 * math.cos(a),
                "pitch": 3.2 * math.sin(2 * a - .4), "spine": 2 + 4 * math.cos(2 * a - .5), "bend": -7 * math.cos(a), "twist": -5 * math.cos(a - .4),
                "neck": 4 - 5 * math.sin(2 * a - 1.4), "head": -4 + 4 * math.sin(2 * a - 1.0), "nyaw": 4 * math.cos(a), "hroll": 3 * math.cos(a - .3),
                "tail": 16 + 9 * math.sin(2 * a - 1.2), "sway": -13 * math.cos(a - .3)}.get(c, 0.0)
    w = TAU / g.period
    face = Face(eyes, shut=lambda t: 0, wide=lambda t: .7, gy=lambda t: 2, gx=lambda t: 0, brow=lambda t: 11,
                ears=lambda t: 26 + 9 * math.sin(2 * w * t - 2.2), flop=lambda t: 12 + 10 * math.sin(2 * w * t - 1.5), chin=lambda t: 2 * math.sin(2 * w * t),
                bpitch=lambda t: 7 * math.sin(2 * w * t - 2.0), broll=lambda t: 6 * math.cos(w * t - 1.5))
    return clip(rig, "Run", g.period, ch, face, lambda leg, t: g.foot(leg, t), speed=g.speed, slide=.2)


# ---------------------------------------------------------------- paura
CRINGE = {"y": .085, "z": -.115, "pitch": -3.0, "spine": 13.0, "neck": -6.0, "head": 11.0, "tail": -34.0}


def notice(rig, eyes):
    """Si accorge di qualcuno: testa su di scatto, occhi sgranati, un passo indietro e si rattrappisce."""
    n = 1.30

    def hit(a, b, over):
        return [(0, a), (.10, a - .06 * (over - a)), (.24, over), (.42, over * .9 + b * .1), (.95, b), (n, b)]
    c0 = Channels(y=[(0, 0), (.10, -.01), (.30, .05), (.62, .10), (n, CRINGE["y"])], z=[(0, 0), (.10, -.03), (.25, .035), (.55, -.13), (n, CRINGE["z"])],
                  pitch=[(0, 0), (.10, 1), (.26, -6), (.60, -1), (n, CRINGE["pitch"])], spine=hit(5, CRINGE["spine"], -7), neck=hit(13, CRINGE["neck"], -24),
                  head=hit(9, CRINGE["head"], -13), tail=hit(-14, CRINGE["tail"], 12), hroll=[(0, 0), (.26, -5), (.7, 4), (n, 0)])

    def ch(c, t):
        v = c0(c, t)
        if c in ("hroll", "twist", "roll"):
            v += shiver(t, {"hroll": .8, "twist": .7, "roll": .45}[c]) * smooth(t, .5, 1.1)
        return v
    face = Face(eyes, shut=lambda t: .22 * (1 - smooth(t, .08, .16)), wide=lambda t: smooth(t, .10, .19), gy=lambda t: 9 * (1 - smooth(t, .1, .2)) - 5 * smooth(t, .6, .9),
                brow=lambda t: 5 + 9 * smooth(t, .10, .25), ears=lambda t: Curve([(0, 0), (.12, -8), (.28, 20), (.6, 30), (n, 28)])(t),
                flop=lambda t: Curve([(0, 0), (.22, 24), (.42, -6), (.65, 8), (n, 4)])(t), chin=lambda t: 2.4 * math.sin(TAU * 9 * t) * smooth(t, .3, .8),
                bpitch=lambda t: Curve([(0, 0), (.30, -8), (.5, 7), (.75, -3), (n, 0)])(t))
    back = {"front.L": [(.22, .42, 0, .10, 0)], "front.R": [(.38, .58, 0, .10, 0)], "hind.R": [(.18, .36, 0, .10, 0)], "hind.L": [(.34, .52, 0, .10, 0)]}
    steps = {leg: Steps(rig, leg, s, lift=.08) for leg, s in back.items()}
    return clip(rig, "Notice", n, ch, face, lambda leg, t: steps[leg](t), loop=False, hold_end=True)


def tremble(rig, eyes):
    """Rattrappito e fermo: trema, distoglie lo sguardo, sbircia, lo distoglie ancora."""
    n = 4.0
    peek = Curve([(0, 0), (.9, 0), (1.15, 1), (1.95, 1), (2.15, 0), (n, 0)])

    def ch(c, t):
        a, p = TAU * t / n, peek(t)
        amp = .75 + .35 * math.sin(2 * a)
        v = dict(CRINGE, x=.008 * math.sin(a), nyaw=17 - 15 * p, hyaw=13 - 13 * p, hroll=7 - 6 * p + shiver(t, .8 * amp), twist=shiver(t + .03, .7 * amp),
                 roll=shiver(t + .05, .45 * amp), bend=6 - 3 * p)
        v["neck"] += 9 * (1 - p) + 1.2 * math.sin(3 * a)
        v["head"] += 7 * (1 - p)
        v["z"] += .006 * math.sin(3 * a)
        return v.get(c, 0.0)
    face = Face(eyes, shut=lambda t: min(1, .38 * (1 - peek(t)) + .9 * max(blink(t, .95), blink(t, 2.1), blink(t, 3.2))), wide=lambda t: .9 * peek(t),
                gx=lambda t: 13 * (1 - peek(t)) - 9 * peek(t), gy=lambda t: 8 * (1 - peek(t)) - 4 * peek(t), brow=lambda t: 14, ears=lambda t: 28 + shiver(t, 1.1),
                flop=lambda t: 4 + shiver(t + .02, 1.0), chin=lambda t: 2.6 * math.sin(TAU * 9 * t), bpitch=lambda t: shiver(t, .9), broll=lambda t: shiver(t + .04, .8))
    shift = {leg: rig.sk.ball[leg] + np.array([0, .10 * rig.h, 0]) for leg in LEGS}
    return clip(rig, "Tremble", n, ch, face, lambda leg, t: rig.planted(leg, pos=shift[leg]))


def melt(rig, eyes):
    """Si scioglie: un ultimo singhiozzo a testa alta, poi cede, le zampe si aprono e il corpo si affloscia a terra."""
    n = 2.8
    c0 = Channels(y=[(0, .085), (.45, .06), (n, .0)], z=[(0, -.115), (.22, -.15), (.52, -.03), (1.05, -.19), (1.7, -.28), (n, -.31)],
                  pitch=[(0, -3), (.5, -8), (1.1, -2), (n, 1)], spine=[(0, 13), (.24, 17), (.52, -9), (1.2, 10), (n, 3)],
                  neck=[(0, -6), (.24, 5), (.54, -25), (.80, -22), (1.45, 10), (n, 13)], head=[(0, 11), (.24, 16), (.54, -19), (.80, -16), (1.5, 8), (n, 4)],
                  hroll=[(0, 0), (.55, -6), (.8, 5), (1.5, 12), (n, 16)], roll=[(0, 0), (.8, 2), (1.6, -5), (n, -7)], nyaw=[(0, 0), (.8, 4), (1.6, 12), (n, 16)],
                  tail=[(0, -34), (.5, 14), (1.3, -10), (n, -14)], sway=[(0, 0), (.6, 18), (1.4, -22), (n, -30)])

    def ch(c, t):
        v = c0(c, t)
        if c in ("hroll", "twist", "roll"):
            v += shiver(t, .8) * (1 - smooth(t, .9, 1.5))
        return v
    face = Face(eyes, shut=lambda t: smooth(t, .20, .45), brow=lambda t: 14 + 5 * smooth(t, .3, .6) - 12 * smooth(t, 1.2, 2), gy=lambda t: 5,
                ears=lambda t: 28 - 20 * smooth(t, .9, 1.8), flop=lambda t: Curve([(0, 4), (.55, 22), (1.0, -6), (1.6, 16), (n, 20)])(t),
                chin=lambda t: 3.2 * math.sin(TAU * 8 * t) * (1 - smooth(t, .9, 1.5)), bpitch=lambda t: Curve([(0, 0), (.5, -8), (1.1, 9), (1.7, 0), (n, 0)])(t))
    rest = {leg: rig.sk.ball[leg] + np.array([0, .10 * rig.h, 0]) for leg in LEGS}

    def feet(leg, t):
        s, k = (1 if leg.endswith("L") else -1), smooth(t, .70, 1.75)
        d = np.array([.040 * s, -.056 if leg.startswith("front") else .024, 0]) * k
        return rig.planted(leg, pos=rest[leg] + d, yaw=30 * s * k, splay=.25 + 1.2 * k, stance=k < .02)
    return clip(rig, "Melt", n, ch, face, feet, loop=False, hold_end=True)


def clips(sk, cfg):
    x, y, z = cfg["asse_palpebra"]
    eyes = {"L": (x, y, z), "R": (x, -y, -z)}  # speculare: lo stesso angolo chiude tutti e due gli occhi
    rig = Rig(sk, cfg)
    out = [f(rig, eyes) for f in (idle, weep, walk, run, notice, tremble, melt)]
    for c in out:
        Settle(sk, c, rounds=6, clearance=.0015, arm=(.03, .02))
    return out
