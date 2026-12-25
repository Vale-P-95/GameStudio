"""Coreografie delle clip di un quadrupede pesante (nato per l'Hodag), costruite sul motore di `motore.py`.

Ogni clip si scrive con tre strati: il corpo (curve per canale), i piedi (piantati, con passi veri) e il seguito
(collo, testa e coda arrivano in ritardo sul corpo). I tempi dei colpi sono quelli dei dati di gioco: la sezione
[clips.attacchi] del toml ripete preparazione, finestra attiva e recupero di `src/resources/attacks/*.tres`.
Le misure in metri sono frazioni dell'altezza del modello, così le clip valgono per taglie diverse.
"""
import math

import numpy as np

from motore import LEGS, Curve, Fluida, Gait, Settle, blend_feet, rot, smooth

TAU = 2 * math.pi
WALK_PHASES = {"hind.L": 0.0, "front.L": 0.25, "hind.R": 0.5, "front.R": 0.75}
# galoppo a quattro tempi: posteriori quasi insieme, spinta, anteriori, sospensione raccolta
RUN_PHASES = {"hind.L": 0.0, "hind.R": 0.12, "front.L": 0.46, "front.R": 0.60}
# corpo del galoppo: ampiezze e fasi cercate con `cerca_galoppo.py` perché ogni piede in appoggio arrivi a terra
RUN_BODY = {"z": 0.030, "z_ph": -2.3, "z0": 0.0, "pitch": 6.0, "pitch_ph": 0.35, "pitch0": 0.0,
            "spine": 12.0, "spine_ph": -0.5, "spine0": 2.0}
CHANNELS = ("x", "y", "z", "pitch", "yaw", "roll", "turn", "spine", "bend", "twist", "neck", "nyaw", "nroll",
            "head", "hyaw", "hroll", "tail", "sway", "curl")


class Clip:
    def __init__(self, name, length, pose, loop=False, speed=0.0, contact=None, hold_end=False):
        self.name, self.length, self.pose = name, length, pose
        self.loop, self.speed, self.contact, self.hold_end = loop, speed, contact, hold_end

    def frames(self, fps):
        return int(round(self.length * fps))


class Channels:
    """Curve per canale; un canale non scritto vale zero."""

    def __init__(self, period=None, **keys):
        unknown = set(keys) - set(CHANNELS)
        if unknown:
            raise KeyError(f"canali sconosciuti: {sorted(unknown)}")
        self.c = {k: Curve(v, period) for k, v in keys.items()}

    def __call__(self, name, t):
        return self.c[name](t) if name in self.c else 0.0


class Rig:
    def __init__(self, sk, cfg):
        self.sk, self.cfg, self.h = sk, cfg, sk.height
        self.crouch = cfg.get("crouch", 0.045) * self.h
        self.lag = cfg.get("lag", 0.045)
        self.pivot = np.array([0.0, sum(b[1] for b in sk.ball.values()) / 4, 0.0])

    def body(self, ch, t, extra=None):
        """ch(canale, tempo) -> pose senza piedi. Collo, testa e coda leggono le curve in ritardo."""
        sk, h, lag = self.sk, self.h, self.lag
        rots = {}
        turn = ch("turn", t)
        hips0 = sk.H[sk.i["hips"]]
        loc = self.pivot + rot(0, turn, 0) @ (hips0 - self.pivot) - hips0
        shift = rot(0, turn, 0) @ np.array([ch("x", t), ch("y", t), 0.0]) * h
        loc = loc + shift + np.array([0, 0, ch("z", t) * h - self.crouch])
        rots["hips"] = (ch("pitch", t), turn + ch("yaw", t), ch("roll", t))
        ns = len(sk.spines)
        for i, b in enumerate(sk.spines):
            tl = t - 0.25 * lag * i
            rots[b] = (ch("spine", tl) / ns, ch("bend", tl) / ns, ch("twist", tl) / ns)
        nn = len(sk.necks)
        for i, b in enumerate(sk.necks):
            tl = t - lag * (0.6 + 0.4 * i)
            rots[b] = (ch("neck", t - 0.3 * lag * i) / nn, ch("nyaw", tl) / nn, ch("nroll", tl) / nn)
        th = t - 0.6 * lag
        rots["head"] = (ch("head", th), ch("hyaw", th), ch("hroll", th))
        nt = len(sk.tails)
        for i, b in enumerate(sk.tails):
            tl = t - lag * (0.8 + 1.1 * i)
            grow = 0.6 + 0.8 * i / max(1, nt - 1)
            rots[b] = (ch("tail", tl) / nt * grow, ch("sway", tl) / nt * grow, ch("curl", tl) / nt)
        pose = {"rot": rots, "hips": loc, "slide": {}, "foot": {}}
        if extra:
            extra(pose, t)
        return pose

    def planted(self, leg, **kw):
        x, y, z = self.sk.ball[leg]
        f = {"pos": (x, y, z), "phi": 0.0, "toe": 0.0, "stance": True}
        f.update(kw)
        return f


class Steps:
    """Passi veri di una zampa: elenco di (stacco, appoggio, dx, dy, gradi); fra un passo e l'altro resta ferma.

    dx, dy in frazioni dell'altezza rispetto alla posizione a riposo; `gradi` gira il piede attorno al centro del corpo.
    """

    def __init__(self, rig, leg, steps=(), lift=0.07, heel=()):
        self.rig, self.leg, self.lift = rig, leg, lift
        self.steps = sorted(steps)
        self.heel = Curve(heel) if heel else None

    def spot(self, s):
        dx, dy, deg = s
        p = self.rig.sk.ball[self.leg] - self.rig.pivot
        q = rot(0, deg, 0) @ (p + np.array([dx, dy, 0]) * self.rig.h) + self.rig.pivot
        q[2] = self.rig.sk.ball[self.leg][2]
        return q

    def __call__(self, t):
        cur = (0.0, 0.0, 0.0)
        phi = self.heel(t) if self.heel else 0.0
        for off, on, dx, dy, deg in self.steps:
            new = (dx, dy, deg)
            if t >= on:
                cur = new
                continue
            if t > off:
                s = (t - off) / (on - off)
                w = smooth(s)
                p = (1 - w) * self.spot(cur) + w * self.spot(new)
                up = math.sin(math.pi * s) ** 2
                p[2] += self.lift * self.rig.h * up
                k = 55 * math.sin(math.pi * min(1.0, s * 1.15)) ** 2
                return {"pos": p, "phi": phi + k, "toe": 0.5 * k, "yaw": (1 - w) * cur[2] + w * deg, "stance": False}
            break
        return {"pos": self.spot(cur), "phi": phi, "toe": 0.0, "yaw": cur[2], "stance": phi < 1}


# ---------------------------------------------------------------- ciclo di vita
def idle(rig, cfg):
    """Attesa viva: respiro pesante, peso che passa sui due lati, fiuta il terreno, scrolla le corna, sposta le zampe.

    Parte e finisce nella posa neutra (la stessa del primo fotogramma di `Hit`), così le transizioni non saltano.
    """
    n = cfg.get("idle_len", 8.0)
    look = Channels(
        period=n,
        x=[(0, 0), (1.3, .030), (2.9, .032), (4.5, -.030), (6.6, -.027)],
        roll=[(0, 0), (1.4, 3.2), (2.9, 2.6), (4.6, -3.2), (6.6, -2.4)],
        yaw=[(0, 0), (1.3, 2.5), (2.6, 0), (3.5, -2.0), (4.8, -3.0), (6.4, 1.0)],
        y=[(0, 0), (2.7, -.012), (3.5, -.040), (4.3, -.030), (5.2, .012), (6.5, 0)],
        z=[(0, 0), (3.4, -.018), (4.3, -.016), (5.0, 0)],
        bend=[(0, 0), (1.2, 6), (2.4, 5), (3.6, -5), (4.6, -6), (6.6, 1)],
        # guarda a sinistra, torna, si china a fiutare a destra, scrolla il capo
        nyaw=[(0, 0), (.9, 22), (1.9, 25), (2.6, 2), (3.4, -14), (4.1, -4), (4.5, -18), (5.2, -2), (6.9, 9), (7.5, 4)],
        hyaw=[(0, 0), (.75, 12), (1.9, 9), (2.6, -2), (3.6, -8), (4.3, 4), (5.0, -3), (6.8, 6)],
        neck=[(0, 0), (.9, -7), (1.9, -6), (2.5, 1), (3.3, 19), (3.7, 15), (4.1, 21), (4.7, 17), (5.3, -5), (6.7, -2)],
        head=[(0, 0), (1.0, -5), (2.5, 0), (3.4, 9), (3.7, 3), (4.0, 12), (4.4, 4), (4.7, 10), (5.3, -9), (6.0, -3)],
        hroll=[(0, 0), (1.0, -8), (2.2, -5), (3.4, 5), (5.45, 0), (5.62, 14), (5.80, -14), (5.98, 11), (6.16, -8), (6.34, 4), (6.5, 0)],
        tail=[(0, 0), (1.5, 6), (3.4, -7), (5.3, 10), (6.8, -3)],
        sway=[(0, 0), (1.0, 30), (2.4, -28), (3.9, 34), (5.1, -30), (5.7, 22), (6.2, -14), (7.1, -8)])

    def ch(name, t):
        a = TAU * t / n
        b = math.sin(3 * a)  # tre respiri profondi per giro
        breath = {"z": 0.010 * b, "spine": -3.4 * b, "neck": 2.6 * math.sin(3 * a - 0.7), "head": -2.6 * math.sin(3 * a - 1.2),
                  "tail": 3.0 * math.sin(3 * a - 1.6), "twist": -1.5 * math.sin(a), "curl": 0.0}.get(name, 0.0)
        if name in ("nroll",):
            breath = 0.4 * look("hroll", t)
        return breath + look(name, t)

    feet = {
        "front.L": Steps(rig, "front.L", [(1.25, 1.75, .035, -.075, 0), (6.45, 6.95, 0, 0, 0)], lift=.075),
        "front.R": Steps(rig, "front.R", [(4.55, 5.05, -.03, -.05, 0), (7.15, 7.65, 0, 0, 0)], lift=.065),
    }

    def pose(t):
        t = t % n
        p = rig.body(ch, t)
        for leg in LEGS:
            p["foot"][leg] = feet[leg](t) if leg in feet else rig.planted(leg)
        return p
    return Clip("Idle", n, pose, loop=True)


def walk_channels(cfg, period, amp=1.0, droop=None):
    droop = droop or {}

    def ch(name, t):
        a = TAU * t / period
        base = {
            "x": 0.028 * math.cos(a - 0.9), "z": -0.020 * math.cos(2 * a - 0.7), "roll": 4.2 * math.cos(a - 0.9),
            "yaw": 5.0 * math.cos(a), "pitch": 1.2 * math.cos(2 * a - 0.2), "bend": -9.0 * math.cos(a - 0.3),
            "twist": -5.5 * math.cos(a - 0.7), "spine": 3.0 * math.sin(2 * a), "neck": 5.0 * math.cos(2 * a - 1.5),
            "nyaw": 4.0 * math.cos(a - 0.3), "head": -5.0 * math.cos(2 * a - 1.2), "hyaw": 2.5 * math.cos(a - 0.6),
            "hroll": 2.0 * math.cos(a - 0.4), "tail": 5.0 * math.cos(2 * a), "sway": -34.0 * math.cos(a - 0.2),
        }.get(name, 0.0) * amp
        return base + droop.get(name, 0.0)
    return ch


def walk(rig, cfg):
    """Passo pesante a sequenza laterale: spalle che scorrono, colonna a S, testa quasi ferma, coda a onda."""
    g = Gait(rig.sk, cfg.get("walk_period", 0.80), cfg.get("walk_duty", 0.56), cfg.get("walk_stride", 0.90) * rig.h,
             0.13 * rig.h, WALK_PHASES, narrow=0.82, heel=42, curl=72, bias={"hind": 0.13 * rig.h, "front": -0.02 * rig.h})
    ch = walk_channels(cfg, g.period, droop={"z": -0.042})

    def pose(t):
        p = rig.body(ch, t)
        for leg in LEGS:
            p["foot"][leg] = g.foot(leg, t)
            reach = p["foot"][leg]["pos"][1] - rig.sk.ball[leg][1]
            p["slide"][leg] = (0.22 if leg.startswith("front") else 0.10) * reach
        return p
    return Clip("Walk", g.period, pose, loop=True, speed=g.speed)


def run_gait(rig, cfg, period=None, stride=None, head=0.0):
    g = Gait(rig.sk, round((period or cfg.get("run_period", 0.4667)) * 60) / 60, 0.27, (stride or cfg.get("run_stride", 0.70)) * rig.h,
             0.17 * rig.h, RUN_PHASES, narrow=0.78, heel=50, curl=85, bias={"hind": 0.12 * rig.h, "front": -0.03 * rig.h})

    q = dict(RUN_BODY, **cfg.get("run_body", {}))

    def ch(name, t):
        # a = 0 all'appoggio dei posteriori: colonna chiusa; massima distensione a metà giro
        a = TAU * (t / g.period)
        return {
            "z": q["z"] * math.sin(a + q["z_ph"]) + q["z0"], "y": 0.02 * math.cos(a),
            "pitch": q["pitch"] * math.sin(a + q["pitch_ph"]) + q["pitch0"],
            "spine": q["spine"] * math.cos(a + q["spine_ph"]) + q["spine0"],
            "roll": 3.0 * math.sin(a), "bend": 4.0 * math.sin(a + 0.5), "twist": -3.0 * math.sin(a),
            "neck": -9.0 * math.cos(a - 0.9) + 2.0 + head, "head": -6.0 * math.sin(a + 0.6) - 5.0 - 0.35 * head,
            "nyaw": -2.0 * math.sin(a + 0.5), "hroll": 2.0 * math.sin(a),
            "tail": 20.0 * math.sin(a - 0.6) + 14.0, "sway": 9.0 * math.sin(a),
        }.get(name, 0.0)
    return g, ch


def run_slide(rig, p, leg):
    reach = p["foot"][leg]["pos"][1] - rig.sk.ball[leg][1]
    p["slide"][leg] = (0.24 if leg.startswith("front") else 0.14) * reach


def run(rig, cfg):
    """Galoppo: la colonna si chiude e si distende, sospensione raccolta, coda in contrappeso."""
    g, ch = run_gait(rig, cfg)

    def pose(t):
        p = rig.body(ch, t)
        for leg in LEGS:
            p["foot"][leg] = g.foot(leg, t)
            run_slide(rig, p, leg)
        return p
    return Clip("Run", g.period, pose, loop=True, speed=g.speed)


# ---------------------------------------------------------------- colpi
def stamp(rig, name, length, ch, feet, contact=None, tremble=()):
    """Clip una volta sola: canali scritti a mano, piedi con passi, fremito facoltativo (inizio, fine, gradi)."""
    def value(c, t):
        v = ch(c, t)
        for a, b, deg in tremble:
            w = smooth(t, a, a + 0.12) * (1 - smooth(t, b - 0.10, b))
            if w > 0 and c in ("hroll", "head", "twist"):
                v += w * deg * math.sin(TAU * 11 * t + {"hroll": 0, "head": 1.4, "twist": 2.6}[c])
        return v

    def pose(t):
        p = rig.body(value, t)
        for leg in LEGS:
            p["foot"][leg] = feet[leg](t) if leg in feet else rig.planted(leg)
        return p
    return Clip(name, length, pose, contact=contact)


def paw(rig, leg, t0, times):
    """La zampa raspa: si allunga in avanti, morde il terreno e lo tira indietro. Ritorna una funzione del tempo."""
    base = rig.sk.ball[leg]
    dur, h = 0.27, rig.h
    end = t0 + dur * times
    ys, zs, ph = [(t0, 0.0)], [(t0, 0.0)], [(t0, 0.0)]
    for k in range(times):
        a = t0 + dur * k
        ys += [(a + 0.10, -0.17), (a + 0.22, 0.09)]
        zs += [(a + 0.05, 0.09), (a + 0.12, 0.012), (a + 0.21, 0.0)]
        ph += [(a + 0.06, 50), (a + 0.12, -12), (a + 0.22, 38)]
    ys.append((end + 0.10, 0.0))
    zs += [(end + 0.05, 0.05), (end + 0.10, 0.0)]
    ph.append((end + 0.10, 0.0))
    cy, cz, cp = Curve(ys), Curve(zs), Curve(ph)

    def foot(t):
        if t >= end + 0.10:
            return rig.planted(leg)
        x, y, z = base
        return {"pos": (x, y + cy(t) * h, z + cz(t) * h), "phi": cp(t), "toe": 0.35 * cp(t), "stance": t < t0}
    return foot


def gore(rig, w, act, rec, name="Attack"):
    """Cornata (bianca, parabile): piega il capo di lato e raspa, si siede sui posteriori, affonda e uncina verso l'alto e di lato."""
    c, e = w + act * 0.35, w + act + rec
    ch = Channels(
        y=[(0, 0), (w * .45, .07), (w * .84, .12), (w, .13), (c + .05, -.27), (c + .16, -.30), (e - .45, -.03), (e, 0)],
        x=[(0, 0), (w * .7, -.045), (c + .14, .07), (c + .45, .03), (e, 0)],
        z=[(0, 0), (w * .5, -.04), (w * .85, -.085), (c - .04, -.07), (c + .12, .0), (c + .39, -.075), (e - .24, -.005), (e, 0)],
        pitch=[(0, 0), (w * .5, 2.5), (w * .9, 4), (c - .03, 2), (c + .12, -9), (c + .39, 3), (e - .3, -.8), (e, 0)],
        spine=[(0, 0), (w * .8, 9), (c - .05, 2), (c + .13, -10), (c + .34, 5), (e - .25, -1), (e, 0)],
        roll=[(0, 0), (w * .5, -4), (w * .85, -7), (c + .12, 11), (e - .4, -2), (e, 0)],
        bend=[(0, 0), (w * .75, -12), (c + .08, 11), (c + .25, 12), (c + .46, -3), (e, 0)],
        neck=[(0, 0), (w * .45, 16), (w * .84, 24), (w, 25), (c + .02, 14), (c + .12, -19), (c + .26, -22), (c + .52, 7), (e - .25, -3), (e, 0)],
        head=[(0, 0), (w * .5, 13), (w * .84, 18), (c - .01, 9), (c + .12, -17), (c + .26, -13), (c + .52, 7), (e - .2, -3), (e, 0)],
        nyaw=[(0, 0), (w * .7, -20), (w, -22), (c + .12, 17), (c + .27, 24), (c + .52, -5), (e, 0)],
        hyaw=[(0, 0), (w * .7, -10), (c + .14, 14), (c + .5, -3), (e, 0)],
        hroll=[(0, 0), (w * .8, -18), (c + .10, 14), (c + .26, 27), (c + .52, -8), (e, 0)],
        tail=[(0, 0), (w * .8, 34), (c + .05, -16), (c + .30, 20), (e - .2, -4), (e, 0)],
        sway=[(0, 0), (w * .3, 30), (w * .6, -30), (w * .9, 22), (c + .20, -40), (c + .55, 18), (e, 0)])
    # lo strappo stacca gli anteriori: le zampe pendono dal torace e ricadono di peso, più avanti
    off, on = w - .05, c + .32
    raspa = paw(rig, "front.R", 0.04, max(1, int((w - .20) / .27)))
    volo_r = reared(rig, "front.R", off, on, (-.02, -.05, .02), e - .34, land=-.15)
    volo_l = reared(rig, "front.L", off + .02, on - .04, (.02, -.12, .05), e - .22, land=-.10)
    feet = {
        "front.R": lambda t: raspa(t) if t < off else volo_r(t),
        "front.L": volo_l,
        "hind.L": Steps(rig, "hind.L", [(w - .02, c + .05, .02, -.13, 0), (e - .46, e - .24, 0, 0, 0)]),
        "hind.R": Steps(rig, "hind.R", [(e - .30, e - .29, 0, 0, 0)], heel=[(w - .04, 0), (c + .05, 26), (c + .30, 0)]),
    }
    return stamp(rig, name, e, ch, feet, contact=w, tremble=[(w * .45, w + .02, 1.3)])


def spine_sweep(rig, w, act, rec, name):
    """Spazzata di spine: si gira di fianco con quattro passi, si rannicchia, poi scaglia fianco e coda sul bersaglio."""
    c, e = w + act * 0.45, w + act + rec
    a = 52.0
    ch = Channels(
        turn=[(0, 0), (w * .82, a), (w, a + 4), (c, a - 16), (c + .16, a - 22), (e - .10, 0), (e, 0)],
        # dopo il giro il bersaglio sta sul fianco destro: x negativo lo raggiunge
        x=[(0, 0), (w * .85, .09), (c, -.17), (c + .12, -.18), (e - .22, 0), (e, 0)],
        y=[(0, 0), (w * .85, .02), (c, -.03), (e - .2, 0), (e, 0)],
        z=[(0, 0), (w * .35, .015), (w * .88, -.085), (c, .02), (c + .20, -.045), (e - .15, -.003), (e, 0)],
        roll=[(0, 0), (w * .88, 9), (c, -17), (c + .18, -12), (c + .40, 4), (e, 0)],
        yaw=[(0, 0), (w * .88, 8), (c + .04, -20), (c + .30, 5), (e, 0)],
        bend=[(0, 0), (w * .4, 10), (w * .88, -26), (c + .02, 26), (c + .32, -6), (e, 0)],
        spine=[(0, 0), (w * .88, 15), (c, -3), (c + .25, 5), (e, 0)],
        twist=[(0, 0), (w * .88, 6), (c, -8), (c + .3, 2), (e, 0)],
        # la testa continua a guardare il bersaglio mentre il corpo si gira
        nyaw=[(0, 0), (w * .8, -46), (c, -20), (c + .3, -18), (e - .12, 0), (e, 0)],
        neck=[(0, 0), (w * .85, 12), (c, -6), (c + .28, 6), (e, 0)],
        hyaw=[(0, 0), (w * .8, -18), (c + .1, -4), (e - .1, 0), (e, 0)],
        head=[(0, 0), (w * .85, 6), (c + .02, -10), (c + .3, 4), (e, 0)],
        tail=[(0, 0), (w * .85, 30), (c + .02, 12), (c + .3, -4), (e, 0)],
        sway=[(0, 0), (w * .3, 20), (w * .86, -66), (c + .06, 120), (c + .20, 128), (c + .46, -22), (e, 0)])
    feet = {
        "front.L": Steps(rig, "front.L", [(.0, w * .42, 0, 0, a), (w + .02, c + .06, -.12, 0, a - 18), (e - .42, e - .20, 0, 0, 0)]),
        "hind.R": Steps(rig, "hind.R", [(.02, w * .50, 0, 0, a), (w + .0, c + .04, -.13, 0, a - 18), (e - .38, e - .16, 0, 0, 0)]),
        "front.R": Steps(rig, "front.R", [(w * .26, w * .82, 0, 0, a), (w - .02, c + .01, -.15, 0, a - 18), (e - .28, e - .05, 0, 0, 0)]),
        "hind.L": Steps(rig, "hind.L", [(w * .32, w * .88, 0, 0, a), (w + .04, c + .08, -.10, 0, a - 18), (e - .25, e - .03, 0, 0, 0)]),
    }
    return stamp(rig, name, e, ch, feet, contact=w, tremble=[(w * .55, w + .03, 2.2)])


def charge(rig, cfg, w, act, rec, name):
    """Carica (rossa, da schivare): raspa due volte, si siede sui posteriori, galoppo a testa bassa, frenata lunga."""
    e = w + act + rec
    g, gch = run_gait(rig, cfg, period=cfg.get("charge_period", 0.35), stride=0.80, head=20.0)
    b0, b1 = w - .05, w + act
    ch = Channels(
        y=[(0, 0), (w * .35, .06), (w * .85, .12), (w + .04, -.10), (w + .22, 0), (b1, 0), (b1 + .18, .15), (b1 + .55, .06), (e, 0)],
        z=[(0, 0), (w * .35, -.035), (w * .85, -.10), (w + .06, .01), (w + .22, 0), (b1, 0), (b1 + .18, -.10), (b1 + .60, -.03), (e, 0)],
        pitch=[(0, 0), (w * .35, 2), (w * .85, 3), (w + .05, -7), (w + .22, 0), (b1, 0), (b1 + .17, -5), (b1 + .42, 2), (b1 + .75, -.5), (e, 0)],
        spine=[(0, 0), (w * .85, 7), (w + .05, -8), (w + .22, 0), (b1, 0), (b1 + .20, 9), (b1 + .65, 2), (e, 0)],
        roll=[(0, 0), (w * .3, 4), (w * .6, 1), (w * .8, 3), (w + .1, 0), (b1 + .2, -4), (b1 + .6, 1), (e, 0)],
        bend=[(0, 0), (w * .5, -6), (w + .1, 0), (b1, 0), (b1 + .25, 10), (b1 + .7, -2), (e, 0)],
        neck=[(0, 0), (w * .3, 17), (w * .6, 14), (w * .85, 24), (w + .08, 16), (w + .24, 0), (b1, 0), (b1 + .16, -20), (b1 + .45, 14), (b1 + .8, -2), (e, 0)],
        head=[(0, 0), (w * .35, 7), (w * .85, 12), (w + .08, 5), (w + .24, 0), (b1, 0), (b1 + .20, -12), (b1 + .5, 9), (e - .1, 0), (e, 0)],
        hroll=[(0, 0), (w * .4, -7), (w * .75, 6), (w + .1, 0), (b1 + .45, 0), (b1 + .56, 9), (b1 + .67, -9), (b1 + .78, 5), (b1 + .9, 0)],
        nyaw=[(0, 0), (w * .5, -8), (w + .1, 0), (b1 + .45, 0), (b1 + .56, 8), (b1 + .67, -8), (b1 + .78, 4), (b1 + .9, 0)],
        tail=[(0, 0), (w * .5, 24), (w * .85, 44), (w + .15, 0), (b1, 0), (b1 + .16, 38), (b1 + .5, -6), (e, 0)],
        sway=[(0, 0), (w * .25, 40), (w * .5, -40), (w * .75, 34), (w * .95, -10), (w + .2, 0), (b1 + .2, -26), (b1 + .55, 16), (e, 0)])

    def weight(t):
        return smooth(t, b0, b0 + .16) * (1 - smooth(t, b1 - .06, b1 + .12))

    def value(c, t):
        v = ch(c, t)
        k = weight(t)
        if k > 0:
            v += k * gch(c, t - b0)
        if c in ("hroll", "head") and t < w:
            v += 1.6 * smooth(t, .3 * w, .6 * w) * (1 - smooth(t, w - .08, w)) * math.sin(TAU * 12 * t + (c == "head"))
        return v

    raspa = paw(rig, "front.R", 0.06, 2)
    # frenata: i piedi arrivano avanti, puntano e poi tornano sotto il corpo uno per volta
    brake = {
        "front.L": Steps(rig, "front.L", [(-.2, -.1, .03, -.19, 0), (b1 + .46, b1 + .68, 0, 0, 0)]),
        "front.R": Steps(rig, "front.R", [(-.2, -.1, -.03, -.13, 0), (b1 + .62, b1 + .84, 0, 0, 0)]),
        "hind.L": Steps(rig, "hind.L", [(-.2, -.1, .02, -.14, 0), (b1 + .54, b1 + .76, 0, 0, 0)]),
        "hind.R": Steps(rig, "hind.R", [(-.2, -.1, -.02, -.14, 0), (b1 + .38, b1 + .60, 0, 0, 0)]),
    }

    def pose(t):
        p = rig.body(value, t)
        k = weight(t)
        for leg in LEGS:
            if t < w + act * .5:
                still = raspa(t) if leg == "front.R" else rig.planted(leg)
            else:
                still = brake[leg](t)
            p["foot"][leg] = blend_feet(still, g.foot(leg, t - b0), k)
            if k > 0:
                run_slide(rig, p, leg)
                p["slide"][leg] *= k
        return p
    return Clip(name, e, pose, contact=w)


def reared(rig, leg, off, on, hang, back, land=-.05):
    """Zampa anteriore che si stacca, pende raccolta sotto il torace e ricade di peso davanti; poi torna a posto."""
    after = Steps(rig, leg, [(off, on, 0, land, 0), (back, back + .18, 0, 0, 0)], lift=0.0)
    hang = np.array(hang) * rig.h

    def foot(t):
        f = after(t)
        if off < t < on:
            rise = min(.20, (on - off) * .4)
            w = smooth(t, off, off + rise) * (1 - smooth(t, on - rise, on))
            f = dict(f, tuck=(w, hang), phi=62 * w, toe=30 * w, stance=False)
        return f
    return foot


def bellow(rig, length=1.6, name="Roar"):
    """Muggito: inspira schiacciandosi, si impenna, spinge fuori il verso in due ondate scuotendo il capo, ricade di peso."""
    e = length
    ch = Channels(
        y=[(0, 0), (.26, .08), (.52, .10), (.95, .10), (1.18, -.04), (e, 0)],
        z=[(0, 0), (.28, -.08), (.52, .02), (.90, .025), (1.20, -.072), (1.40, .010), (e, 0)],
        pitch=[(0, 0), (.26, 4), (.60, -21), (.74, -18), (.90, -23), (1.24, 2.5), (1.40, -1.0), (e, 0)],
        spine=[(0, 0), (.28, 10), (.54, -14), (.72, -8), (.90, -16), (1.17, 8), (1.36, -2), (e, 0)],
        neck=[(0, 0), (.28, 21), (.56, -24), (.73, -12), (.89, -26), (1.04, -14), (1.19, 16), (1.40, -4), (e, 0)],
        head=[(0, 0), (.28, 13), (.58, -22), (.75, -8), (.91, -22), (1.05, -10), (1.19, 14), (1.40, -3), (e, 0)],
        nyaw=[(0, 0), (.28, -6), (.52, 0), (.66, 17), (.82, -17), (.98, 12), (1.12, -5), (1.28, 0)],
        hroll=[(0, 0), (.52, 0), (.64, -17), (.80, 17), (.96, -12), (1.10, 5), (1.24, 0)],
        bend=[(0, 0), (.66, 7), (.86, -7), (1.04, 3), (1.2, 0)],
        roll=[(0, 0), (.66, 4), (.84, -4), (1.04, 0)],
        tail=[(0, 0), (.28, -12), (.60, 36), (.95, 30), (1.18, -20), (1.4, 6), (e, 0)],
        sway=[(0, 0), (.3, 24), (.62, -34), (.82, 30), (1.02, -24), (1.24, 12), (e, 0)])
    feet = {
        "front.L": reared(rig, "front.L", .36, 1.10, (.03, -.10, .16), 1.32),
        "front.R": reared(rig, "front.R", .39, 1.13, (-.02, -.02, .10), 1.38),
    }
    return stamp(rig, name, e, ch, feet, tremble=[(.52, 1.06, 2.6)])


def hit(rig, cfg):
    """Colpo subito: la testa scatta di lato, l'urto attraversa il corpo fino alla coda, un passo per riprendersi."""
    e = 0.72
    ch = Channels(
        y=[(0, 0), (.08, .06), (.18, .085), (.42, .02), (e, 0)],
        x=[(0, 0), (.10, .035), (.20, .05), (.48, -.008), (e, 0)],
        z=[(0, 0), (.07, .012), (.19, -.075), (.42, .008), (e, 0)],
        roll=[(0, 0), (.09, 11), (.20, 8), (.42, -3.5), (e, 0)],
        pitch=[(0, 0), (.09, -3), (.22, 1.5), (.45, -.5), (e, 0)],
        bend=[(0, 0), (.10, 17), (.22, 11), (.44, -5), (e, 0)],
        spine=[(0, 0), (.10, -5), (.22, 4), (.45, -1), (e, 0)],
        nyaw=[(0, 0), (.08, 31), (.18, 23), (.42, -9), (e, 0)],
        neck=[(0, 0), (.08, -20), (.22, 9), (.45, -2), (e, 0)],
        head=[(0, 0), (.08, -14), (.22, 8), (.45, -2), (e, 0)],
        hroll=[(0, 0), (.09, 19), (.22, -8), (.42, 3), (e, 0)],
        tail=[(0, 0), (.10, -14), (.26, 16), (.5, -3), (e, 0)],
        sway=[(0, 0), (.12, -42), (.30, 26), (.52, -8), (e, 0)])
    feet = {
        "front.L": Steps(rig, "front.L", [(.05, .19, .06, .04, 0), (.44, .62, 0, 0, 0)]),
        "front.R": Steps(rig, "front.R", [(.18, .33, .03, .03, 0), (.52, .69, 0, 0, 0)]),
        "hind.L": Steps(rig, "hind.L", [(.10, .25, .05, .05, 0), (.48, .66, 0, 0, 0)]),
    }
    return stamp(rig, "Hit", e, ch, feet)


def yield_(rig, cfg):
    """Resa: barcolla, cede sugli anteriori, si siede, si adagia e posa la testa a terra; l'ultimo respiro la solleva."""
    e, d = 2.6, cfg.get("lie_drop", 0.34)
    ch = Channels(
        x=[(0, 0), (.25, .03), (.55, -.02), (1.0, .01), (e, .012)],
        y=[(0, 0), (.25, .03), (.8, -.03), (1.4, 0), (e, 0)],
        z=[(0, 0), (.25, -.02), (.45, -.015), (.85, -.045), (1.34, -d - .012), (1.50, -d + .008), (1.7, -d), (e, -d)],
        pitch=[(0, 0), (.3, -2), (.85, 6), (1.0, 5.5), (1.36, -10), (1.55, -8.5), (e, -9)],
        roll=[(0, 0), (.25, 7), (.55, -7), (.95, 4), (1.4, 8), (1.7, 6.5), (e, 7)],
        spine=[(0, 0), (.3, -4), (.85, 5), (1.4, 8), (e, 8)],
        bend=[(0, 0), (.3, 8), (.6, -8), (1.3, 7), (e, 9)],
        neck=[(0, 0), (.25, -14), (.6, 12), (.95, -6), (1.45, 30), (1.72, cfg.get("lie_neck", 22) + 2), (1.86, cfg.get("lie_neck", 22)), (2.2, cfg.get("lie_neck", 22) - 1.5), (e, cfg.get("lie_neck", 22))],
        head=[(0, 0), (.25, -10), (.6, 10), (1.0, 8), (1.5, -6), (1.74, cfg.get("lie_head", -2)), (e, cfg.get("lie_head", -2))],
        nyaw=[(0, 0), (.3, 14), (.62, -12), (1.2, 6), (1.7, 12), (e, 12)],
        hroll=[(0, 0), (.3, 10), (.62, -9), (1.3, 3), (1.75, 7), (e, 7)],
        tail=[(0, 0), (.3, 18), (.9, 22), (1.5, cfg.get("lie_tail", 6)), (1.62, cfg.get("lie_tail", 6) + 5), (1.8, cfg.get("lie_tail", 6)), (e, cfg.get("lie_tail", 6))],
        sway=[(0, 0), (.3, 26), (.7, -24), (1.4, 26), (1.9, 34), (e, 34)])
    feet = {
        "front.L": Steps(rig, "front.L", [(.16, .36, .05, .02, 0), (.86, 1.14, .09, -.23, 0)], lift=.05),
        "front.R": Steps(rig, "front.R", [(.42, .62, -.02, -.05, 0), (1.02, 1.30, -.08, -.27, 0)], lift=.05),
        "hind.L": Steps(rig, "hind.L", [(.30, .50, .04, .0, 0), (1.05, 1.28, .12, -.08, 0)], lift=.04),
        "hind.R": Steps(rig, "hind.R", [(1.12, 1.34, -.11, -.07, 0)], lift=.04),
    }
    clip = stamp(rig, "Yield", e, ch, feet)
    clip.hold_end = True  # resta a terra: l'ultima posa vale come tutte le altre
    return clip


# ---------------------------------------------------------------- stanchezza (postura incrinata)
def tired_idle(rig, cfg):
    """Sfinito in piedi: testa bassa, fianchi che pompano, ogni tanto una zampa cede e si riprende."""
    n = 3.6
    hold = {"z": -.045, "neck": 12.0, "head": 7.0, "spine": 4.0, "tail": -14.0, "pitch": 0.5}
    give = Channels(period=n, z=[(0, 0), (1.9, 0), (2.12, -.035), (2.5, 0)], roll=[(0, 0), (1.9, 0), (2.14, -4), (2.6, 0)],
                    neck=[(0, 0), (1.95, 0), (2.2, 8), (2.75, 0)], bend=[(0, 0), (1.9, 0), (2.2, -5), (2.8, 0)])

    def ch(name, t):
        a = TAU * t / n
        b = math.sin(4 * a)  # affanno: quattro respiri per giro
        wave = {"z": .010 * b, "x": .014 * math.sin(a), "roll": 1.8 * math.sin(a), "spine": -4.0 * b,
                "twist": -1.5 * math.sin(a), "neck": 5.0 * math.sin(4 * a - .5), "head": -4.0 * math.sin(4 * a - .9),
                "nyaw": 5.0 * math.sin(a - .4), "hroll": 4.0 * math.sin(a - .8), "sway": 12.0 * math.sin(a),
                "tail": 3.0 * b}.get(name, 0.0)
        return hold.get(name, 0.0) + wave + give(name, t)

    def pose(t):
        p = rig.body(ch, t)
        for leg in LEGS:
            p["foot"][leg] = rig.planted(leg)
        return p
    return Clip("TiredIdle", n, pose, loop=True)


def tired_walk(rig, cfg):
    """Passo trascinato: falcata corta, piedi che sfiorano il terreno, testa che ciondola a ogni appoggio."""
    g = Gait(rig.sk, 0.95, 0.66, 0.62 * rig.h, 0.035 * rig.h, WALK_PHASES, narrow=0.95, heel=30, curl=44)
    base = walk_channels(cfg, g.period, 1.15, {"z": -.045, "neck": 11.0, "head": 6.0, "spine": 4.0, "tail": -12.0})

    def ch(name, t):
        extra = {"neck": 5.0, "roll": 2.0}.get(name, 0.0)
        return base(name, t) + extra * math.cos(TAU * t / g.period - 0.6)

    def pose(t):
        p = rig.body(ch, t)
        for leg in LEGS:
            p["foot"][leg] = g.foot(leg, t)
            p["slide"][leg] = 0.15 * (p["foot"][leg]["pos"][1] - rig.sk.ball[leg][1])
        return p
    return Clip("TiredWalk", g.period, pose, loop=True, speed=g.speed)


def tired_run(rig, cfg):
    """Insegue sfinito: trotto basso e zoppo. La testa cade a ogni appoggio dell'anteriore sano, l'altro tocca appena, la coda pende."""
    phases = {"hind.L": 0.0, "front.R": 0.06, "hind.R": 0.5, "front.L": 0.54}
    g = Gait(rig.sk, 0.5, 0.40, cfg.get("tired_run_stride", 0.78) * rig.h, 0.055 * rig.h, phases, narrow=0.88, heel=40, curl=60,
             bias={"hind": 0.10 * rig.h, "front": -0.02 * rig.h})
    base = walk_channels(cfg, g.period, 0.8, {"z": -.045, "neck": 10.0, "head": 5.0, "spine": 5.0, "tail": -12.0})

    def ch(name, t):
        a = TAU * t / g.period
        extra = {"neck": 7.0 * math.cos(a - 3.6), "head": 4.0 * math.cos(a - 3.9), "roll": 2.6 * math.cos(a - 3.2),
                 "z": 0.012 * math.cos(2 * a - 2.6), "pitch": 1.5 * math.cos(a - 3.4)}.get(name, 0.0)
        return base(name, t) + extra

    def pose(t):
        p = rig.body(ch, t)
        for leg in LEGS:
            p["foot"][leg] = g.foot(leg, t)
            p["slide"][leg] = (0.22 if leg.startswith("front") else 0.12) * (p["foot"][leg]["pos"][1] - rig.sk.ball[leg][1])
        return p
    return Clip("TiredRun", g.period, pose, loop=True, speed=g.speed)


def neutral_start(clip, time=0.09):
    """Il primo fotogramma è la posa neutra: `HitReaction` e le sfumature misurano il colpo a partire da quello.

    `Fluida` sfuma i talloni in anticipo fino al fotogramma zero; qui quell'anticipo parte da zero (se una zampa
    non arriva, `Skeleton.solve` alza comunque il tallone da solo).
    """
    inner = clip.pose

    def pose(t):
        p = inner(t)
        k = smooth(t, 0.0, time)
        for foot in p["foot"].values():
            foot["phi"] *= k
        return p
    clip.pose = pose


def clips(sk, cfg):
    rig = Rig(sk, cfg)
    at = cfg.get("attacchi", {})
    out = [idle(rig, cfg), walk(rig, cfg), run(rig, cfg), hit(rig, cfg), yield_(rig, cfg), bellow(rig),
           tired_idle(rig, cfg), tired_walk(rig, cfg), tired_run(rig, cfg)]
    if "cornata" in at:
        # la stessa cornata vale per il suo attacco e come "Attack", il colpo di riserva di CreatureAnimator
        for name in ("Attack", at["cornata"].get("nome")):
            if name:
                out.append(gore(rig, *at["cornata"]["tempi"], name))
    if "spazzata" in at:
        out.append(spine_sweep(rig, *at["spazzata"]["tempi"], at["spazzata"]["nome"]))
    if "carica" in at:
        out.append(charge(rig, cfg, *at["carica"]["tempi"], at["carica"]["nome"]))
    for clip in out:
        Settle(sk, clip)
        Fluida(sk, clip)
        if clip.name == "Hit":
            neutral_start(clip)
    return out
