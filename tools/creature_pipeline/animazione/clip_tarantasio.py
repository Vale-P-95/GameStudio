"""Coreografie del Tarantasio, drago basso e lungo come un coccodrillo, sul motore di `motore.py`.

Riferimenti di movimento: il coccodrillo che cammina alto sulle zampe, si acquatta, scatta e chiude le mascelle, frusta con la
coda e muggisce ad arco, con testa e coda fuori dall'acqua. I tempi dei colpi arrivano da [clips.attacchi] del toml, che ripete
`src/resources/attacks/t_*.tres`. La base ha la bocca modellata aperta: `bocca_base` dice di quanti gradi, `mouth` parte da chiusa.
"""
import math

from clip_quadrupede import Channels, Clip, Rig, Steps, paw, reared, run_gait, run_slide, walk_channels
from motore import LEGS, Fluida, Gait, Settle, blend_feet, smooth

TAU = 2 * math.pi
CROC_PHASES = {"hind.L": 0.0, "front.R": 0.40, "hind.R": 0.5, "front.L": 0.90}


def drago(rig, cfg, name, length, ch, feet=None, mouth=(), contact=None, tremble=(), loop=False, slide=None, speed=0.0, ritto=False, splay=1.0, piega=1.0):
    """Clip con la mandibola: `mouth` sono i punti (tempo, gradi di apertura); `tremble` = (inizio, fine, gradi, hertz).

    `ritto`: il drago si alza sulle zampe dietro, quindi il beccheggio resta intero. `piega` riduce la flessione laterale del tronco.
    """
    feet, base = feet or {}, cfg.get("bocca_base", 25.0)
    # fra anche e spalle ci sono 4,7 m: gli stessi gradi di beccheggio staccherebbero da terra le zampe davanti
    arco = 1.0 if ritto else cfg.get("arco", .25)
    jaw = Channels(period=length if loop else None, head=mouth) if isinstance(mouth, (list, tuple)) else mouth

    def value(c, t):
        v = ch(c, t) * {"pitch": arco, "spine": arco, "bend": piega}.get(c, 1.0) + (cfg.get("coda_base", 2.0) if c == "tail" else 0.0)
        for a, b, deg, hz in tremble:
            w = smooth(t, a, a + 0.14) * (1 - smooth(t, b - 0.14, b))
            if w > 0 and c in ("hroll", "head", "twist", "tail"):
                v += w * deg * math.sin(TAU * hz * t + {"hroll": 0, "head": 1.4, "twist": 2.6, "tail": 0.8}[c])
        return v

    def pose(t):
        p = rig.body(value, t)
        for bone, k in (("tail_01", .80), ("tail_02", .40)):  # la coda resta a terra quando il bacino beccheggia
            a, b, c = p["rot"][bone]
            p["rot"][bone] = (a - k * p["rot"]["hips"][0], b, c)
        p["rot"]["jaw"] = (jaw("head", t) - base, 0.0, 0.0)
        for leg in LEGS:
            p["foot"][leg] = dict(feet[leg](t) if leg in feet else rig.planted(leg), splay=splay)  # gomiti in fuori
        if slide:
            slide(p, t)
        return p
    return Clip(name, length, pose, loop=loop, speed=speed, contact=contact)


# ---------------------------------------------------------------- vita
def idle(rig, cfg):
    """In agguato: respiro lento dei fianchi, la testa scivola da un lato all'altro, la coda disegna una S, le mascelle si schiudono."""
    n = 6.0

    def ch(name, t):
        a = TAU * t / n
        b = math.sin(2 * a)
        return {
            "x": .010 * math.sin(a), "z": .007 * b, "roll": 1.0 * math.sin(a + .4), "spine": -1.8 * b,
            "bend": 5.0 * math.sin(a + .5), "twist": -1.0 * math.sin(a), "neck": 1.8 * b + 2.2 * math.sin(a + 1.0),
            "nyaw": 9.0 * math.sin(a - .4), "head": -1.4 * b - 2.0 * math.sin(a + 1.3), "hyaw": 6.0 * math.sin(a - .8),
            "hroll": 3.0 * math.sin(a - .2), "tail": 3.0 * math.sin(2 * a - .5), "sway": 34.0 * math.sin(a - .3),
            "curl": 4.0 * math.sin(a),
        }.get(name, 0.0)
    return drago(rig, cfg, "Idle", n, ch, loop=True,
                 mouth=lambda _c, t: 5.0 + 2.5 * math.sin(TAU * 2 * t / n - .6) + 5.0 * max(0.0, math.sin(TAU * t / n - 2.0)) ** 3)


def crawl(rig, cfg, name, period, stride, duty, lift, amp, droop, mouth):
    g = Gait(rig.sk, period, duty, stride * rig.h, lift * rig.h, CROC_PHASES, narrow=1.0, heel=34, curl=58,
             bias={"hind": .05 * rig.h, "front": -.02 * rig.h})
    base = walk_channels(cfg, period, amp, droop)

    def ch(c, t):
        a = TAU * t / period
        v = base(c, t)
        # il coccodrillo cammina con tutta la colonna: onda laterale larga dal collo alla punta della coda
        v += {"bend": -11.0 * math.cos(a - .3), "yaw": 3.5 * math.cos(a), "sway": -22.0 * math.cos(a - .5),
              "nyaw": 8.0 * math.cos(a - .1), "hyaw": 3.0 * math.cos(a - .4)}.get(c, 0.0) * amp
        return v

    def slide(p, _t):
        for leg in LEGS:
            p["slide"][leg] = .20 * (p["foot"][leg]["pos"][1] - rig.sk.ball[leg][1])
    feet = {leg: (lambda t, leg=leg: g.foot(leg, t)) for leg in LEGS}
    return drago(rig, cfg, name, period, ch, feet, mouth=mouth, loop=True, slide=slide, speed=g.speed)


def walk(rig, cfg):
    p = cfg.get("walk_period", 1.5)
    return crawl(rig, cfg, "Walk", p, cfg.get("walk_stride", .50), .64, .075, 1.0, {"z": -.03},
                 lambda _c, t: 5.0 + 2.0 * math.sin(TAU * 2 * t / p))


def tired_walk(rig, cfg):
    return crawl(rig, cfg, "TiredWalk", 2.0, .36, .70, .035, .85, {"z": -.075, "neck": 7.0, "head": 4.0, "tail": -6.0, "spine": 3.0},
                 lambda _c, t: 15.0 + 5.0 * math.sin(TAU * 2 * t / 2.0))


def tired_run(rig, cfg):
    """Insegue sfinito: striscia in fretta con il ventre basso e la bocca aperta, la colonna fa quasi tutto il lavoro."""
    p = 0.8
    return crawl(rig, cfg, "TiredRun", p, .50, .52, .050, 1.0, {"z": -.065, "neck": 5.0, "head": 3.0, "tail": -5.0, "spine": 3.0},
                 lambda _c, t: 17.0 + 6.0 * math.sin(TAU * 2 * t / p))


def tired_idle(rig, cfg):
    """Sfinito: ventre basso, bocca aperta che ansima, una zampa cede e si raddrizza."""
    n = 4.4
    hold = {"z": -.075, "neck": 8.0, "head": 5.0, "spine": 3.0, "tail": -8.0}
    give = Channels(period=n, z=[(0, 0), (2.3, 0), (2.6, -.03), (3.2, 0)], roll=[(0, 0), (2.3, 0), (2.65, -3.5), (3.3, 0)],
                    neck=[(0, 0), (2.4, 0), (2.75, 5), (3.5, 0)], bend=[(0, 0), (2.3, 0), (2.7, -5), (3.5, 0)])

    def ch(c, t):
        a = TAU * t / n
        b = math.sin(3 * a)
        return hold.get(c, 0.0) + give(c, t) + {
            "z": .009 * b, "x": .010 * math.sin(a), "roll": 1.4 * math.sin(a), "spine": -3.0 * b, "neck": 3.0 * math.sin(3 * a - .5),
            "head": -2.5 * math.sin(3 * a - .9), "nyaw": 5.0 * math.sin(a - .4), "hroll": 4.0 * math.sin(a - .8),
            "sway": 16.0 * math.sin(a)}.get(c, 0.0)
    return drago(rig, cfg, "TiredIdle", n, ch, loop=True, mouth=lambda _c, t: 15.0 + 6.0 * math.sin(TAU * 3 * t / n - .4))


def run(rig, cfg):
    """Galoppo da coccodrillo: posteriori insieme, ventre teso, la testa resta puntata sulla preda."""
    g, gch = run_gait(rig, cfg, period=cfg.get("run_period", .70), stride=cfg.get("run_stride", .62))
    flex = cfg.get("run_flex", .7)

    def ch(c, t):
        v = gch(c, t)
        return v * flex if c in ("spine", "neck", "head", "tail", "pitch", "y") else v

    def slide(p, _t):
        for leg in LEGS:
            run_slide(rig, p, leg)
    feet = {leg: (lambda t, leg=leg: g.foot(leg, t)) for leg in LEGS}
    return drago(rig, cfg, "Run", g.period, ch, feet, loop=True, slide=slide, speed=g.speed,
                 mouth=lambda _c, t: 11.0 + 5.0 * math.sin(TAU * t / g.period))


# ---------------------------------------------------------------- colpi
def lunge(rig, cfg, w, act, rec, name, side=0.0):
    """Affondo (bianco, parabile): si acquatta e ritira il collo ad S, scatta con tutto il corpo e chiude le mascelle sul contatto.

    `side` diverso da zero e' l'affondo nella nebbia: arriva di taglio, con la testa girata sul fianco come un coccodrillo che morde.
    """
    c, e = w + act * .30, w + act + rec
    s, k = side, abs(side)
    ch = Channels(
        y=[(0, 0), (w * .50, .08), (w * .86, .14), (c, -.34), (c + .14, -.38), (c + .45, -.30), (e - .12, -.01), (e, 0)],
        x=[(0, 0), (w * .8, .05 * s), (c, -.07 * s), (c + .3, -.05 * s), (e - .1, 0), (e, 0)],
        z=[(0, 0), (w * .45, -.055), (w * .88, -.095), (c - .02, .015), (c + .16, -.055), (c + .5, -.03), (e, 0)],
        pitch=[(0, 0), (w * .85, 2.5), (c - .02, -5), (c + .16, 3), (c + .5, .5), (e, 0)],
        spine=[(0, 0), (w * .85, 7), (c, -7), (c + .2, 4), (e - .3, -1), (e, 0)],
        bend=[(0, 0), (w * .5, 8 + 6 * k), (w * .88, 17 * (s or 1)), (c + .02, -6 * (s or 1)), (c + .35, 3), (e, 0)],
        roll=[(0, 0), (w * .85, 2 + 4 * s), (c + .05, -3 - 5 * s), (c + .5, 1), (e, 0)],
        neck=[(0, 0), (w * .50, -10), (w * .88, -17), (c, 7), (c + .15, 11), (c + .55, 3), (e, 0)],
        nyaw=[(0, 0), (w * .5, -12), (w * .88, -26 * (s or 1)), (c, 5 * (s or 1)), (c + .30, -4), (e, 0)],
        head=[(0, 0), (w * .5, 7), (w * .88, 13), (c - .04, -9), (c + .10, 5), (c + .5, -2), (e, 0)],
        hyaw=[(0, 0), (w * .88, 12 * (s or 1)), (c, -4 * s), (c + .4, 0), (e, 0)],
        hroll=[(0, 0), (w * .88, 8 - 26 * k), (c - .02, -4 - 44 * s), (c + .20, 9 - 30 * s), (c + .34, -8 - 14 * s), (c + .48, 5), (c + .66, 0), (e, 0)],
        tail=[(0, 0), (w * .88, 9), (c + .05, -4), (c + .3, 7), (e - .2, -1), (e, 0)],
        sway=[(0, 0), (w * .4, 26), (w * .9, -48 * (s or 1)), (c + .08, 40 * (s or 1)), (c + .45, -18), (e, 0)])
    mouth = [(0, 5), (w * .5, 9), (w * .88, 16), (c - .10, 46), (c - .035, 44), (c + .035, 1), (c + .12, 4), (c + .35, 2), (e, 5)]
    feet = {
        "front.L": Steps(rig, "front.L", [(w - .06, c + .05, .02, -.36, 0), (c + .52, c + .76, 0, -.12, 0), (e - .26, e - .04, 0, 0, 0)], lift=.12),
        "front.R": Steps(rig, "front.R", [(w - .03, c + .09, -.02, -.30, 0), (c + .40, c + .62, 0, -.10, 0), (e - .40, e - .18, 0, 0, 0)], lift=.12),
        "hind.L": Steps(rig, "hind.L", [(w - .05, c + .15, .01, -.22, 0), (c + .62, c + .86, 0, 0, 0)]),
        "hind.R": Steps(rig, "hind.R", [(w + .06, c + .20, -.01, -.26, 0), (c + .78, c + 1.0, 0, 0, 0)]),
    }
    return drago(rig, cfg, name, e, ch, feet, mouth, contact=w, tremble=[(w * .5, w + .02, 1.0, 10)])


def bite_pair(rig, cfg, w, act, rec, name):
    """Doppio morso: una mascellata da destra e una da sinistra, il collo fa da frusta e i piedi seguono."""
    c1, c2, e = w + .04, w + act - .03, w + act + rec
    ch = Channels(
        y=[(0, 0), (w * .75, .08), (c1, -.15), (c1 + .13, -.11), (c2, -.24), (c2 + .15, -.22), (e - .1, 0), (e, 0)],
        x=[(0, 0), (w * .75, .05), (c1, -.03), (c2, .04), (c2 + .3, .01), (e, 0)],
        z=[(0, 0), (w * .75, -.05), (c1, -.005), (c1 + .13, -.035), (c2, -.005), (c2 + .16, -.045), (e, 0)],
        pitch=[(0, 0), (w * .75, 1), (c1, -2), (c2, -3), (c2 + .2, 2), (e, 0)],
        bend=[(0, 0), (w * .75, 15), (c1 + .02, -11), (c1 + .13, -14), (c2 + .02, 11), (c2 + .3, 3), (e, 0)],
        roll=[(0, 0), (w * .75, 3), (c1, -3), (c2, 4), (c2 + .3, 0), (e, 0)],
        neck=[(0, 0), (w * .75, -11), (c1, 6), (c1 + .13, -7), (c2, 8), (c2 + .3, 2), (e, 0)],
        nyaw=[(0, 0), (w * .75, -30), (c1, 13), (c1 + .12, 26), (c2, -13), (c2 + .16, -18), (c2 + .5, 4), (e, 0)],
        head=[(0, 0), (w * .75, 5), (c1, -2), (c1 + .13, 2), (c2, -3), (c2 + .3, 1), (e, 0)],
        hyaw=[(0, 0), (w * .75, -9), (c1, 9), (c1 + .12, 11), (c2, -9), (c2 + .3, -2), (e, 0)],
        hroll=[(0, 0), (w * .75, 15), (c1, -19), (c1 + .13, -17), (c2, 21), (c2 + .22, 10), (c2 + .5, -3), (e, 0)],
        tail=[(0, 0), (w * .75, 6), (c2, 3), (c2 + .3, 5), (e, 0)],
        sway=[(0, 0), (w * .75, -36), (c1 + .05, 20), (c2 + .05, -30), (c2 + .42, 12), (e, 0)])
    mouth = [(0, 5), (w * .6, 14), (c1 - .10, 40), (c1 - .03, 36), (c1 + .03, 2), (c1 + .07, 4), (c2 - .09, 38), (c2 - .03, 34), (c2 + .03, 1),
             (c2 + .3, 4), (e, 5)]
    feet = {
        "front.R": Steps(rig, "front.R", [(w - .12, c1 + .03, -.02, -.20, 0), (e - .52, e - .28, 0, 0, 0)], lift=.09),
        "front.L": Steps(rig, "front.L", [(c1 + .07, c2 + .03, .02, -.26, 0), (e - .34, e - .08, 0, 0, 0)], lift=.09),
        "hind.L": Steps(rig, "hind.L", [(w + .02, c1 + .18, .01, -.12, 0), (e - .44, e - .18, 0, 0, 0)]),
    }
    return drago(rig, cfg, name, e, ch, feet, mouth, contact=w, tremble=[(w * .4, w, .8, 11)], piega=.5)


def tail_blow(rig, cfg, w, act, rec, name, low):
    """Colpi di coda (rossi). `low` falso: la coda si alza e frusta di schianto; vero: giro largo raso terra, da saltare."""
    c, e = w + act * .55, w + act + rec
    a, b = (15.0, -17.0) if low else (10.0, -10.0)  # il corpo gira poco: e' la coda, lunga 10 m, che spazza
    up = 5.0 if low else 44.0
    ch = Channels(
        turn=[(0, 0), (w * .85, a), (w * .97, a + 2), (c, b * .55), (w + act, b), (w + act + .12, b * 1.06), (e - .08, 0), (e, 0)],
        z=[(0, 0), (w * .35, .01), (w * .9, -.075), (c, -.02), (w + act + .1, -.055), (e, 0)],
        y=[(0, 0), (w * .9, -.05), (c, .05), (w + act + .1, .06), (e, 0)],
        pitch=[(0, 0), (w * .9, 1 if low else 5), (c, 0 if low else -4), (w + act + .15, 1), (e, 0)],
        roll=[(0, 0), (w * .9, 6), (c, -9), (w + act + .1, -6), (w + act + .4, 3), (e, 0)],
        bend=[(0, 0), (w * .45, 5), (w * .92, 12), (c, -5), (w + act, -12), (w + act + .4, 3), (e, 0)],
        spine=[(0, 0), (w * .9, 4), (c, -4), (w + act + .2, 3), (e, 0)],
        # la testa resta sul bersaglio mentre il corpo gira
        nyaw=[(0, 0), (w * .88, -a * .9), (c, 10), (w + act, -b * .8), (e - .1, 0), (e, 0)],
        hyaw=[(0, 0), (w * .88, -10), (c, 4), (w + act, 11), (e - .1, 0), (e, 0)],
        neck=[(0, 0), (w * .88, -7), (c, 4), (w + act + .2, -4), (e, 0)],
        head=[(0, 0), (w * .88, 5), (c, -3), (w + act + .2, 3), (e, 0)],
        tail=[(0, 0), (w * .5, up * .6), (w * .90, up), (w * 1.0, up * .9), (c, -6 if low else 4), (w + act, -8), (w + act + .25, 3), (e, 0)],
        sway=[(0, 0), (w * .30, 22), (w * .90, -92 if low else -64), (w * .99, -84 if low else -58), (c, 40), (w + act, 104 if low else 84),
              (w + act + .14, 110 if low else 88), (w + act + .55, -16), (e, 0)],
        curl=[(0, 0), (w * .9, -14), (c, 18), (w + act + .3, 0), (e, 0)])
    mouth = [(0, 5), (w * .6, 12), (w * .95, 20), (c, 30), (w + act + .1, 24), (e - .3, 6), (e, 5)]
    d0, d1 = a, b
    feet = {
        "front.L": Steps(rig, "front.L", [(.02, w * .46, 0, 0, d0), (w - .02, w + act * .5, 0, 0, d1), (e - .62, e - .34, 0, 0, 0)], lift=.08),
        "hind.R": Steps(rig, "hind.R", [(.05, w * .52, 0, 0, d0), (w + .0, w + act * .55, 0, 0, d1), (e - .56, e - .28, 0, 0, 0)], lift=.08),
        "front.R": Steps(rig, "front.R", [(w * .40, w * .86, 0, 0, d0), (w + act * .40, w + act * 1.0, 0, 0, d1), (e - .36, e - .06, 0, 0, 0)], lift=.08),
        "hind.L": Steps(rig, "hind.L", [(w * .44, w * .90, 0, 0, d0), (w + act * .45, w + act * 1.05, 0, 0, d1), (e - .32, e - .03, 0, 0, 0)], lift=.08),
    }
    return drago(rig, cfg, name, e, ch, feet, mouth, contact=w, tremble=[(w * .5, w, 1.2, 9)])


def breath(rig, cfg, w, act, rec, name):
    """Fiato di febbre: gonfia i fianchi alzando la testa, spalanca la bocca e spazza la nebbia da un lato all'altro, poi tossisce."""
    b1, e = w + act, w + act + rec
    ch = Channels(
        y=[(0, 0), (w * .55, .04), (w * .92, .06), (w + .16, -.05), (w + .5, -.07), (b1, -.06), (b1 + .4, -.02), (e, 0)],
        z=[(0, 0), (w * .4, -.03), (w * .9, .015), (w + .12, -.045), (b1, -.06), (b1 + .45, -.02), (e, 0)],
        pitch=[(0, 0), (w * .4, 1), (w * .92, -7), (w + .14, 2), (b1, 2), (b1 + .5, 0), (e, 0)],
        spine=[(0, 0), (w * .5, -5), (w * .92, -12), (w + .14, 5), (w + 1.0, 7), (b1, 8), (b1 + .4, 1), (e, 0)],
        bend=[(0, 0), (w * .9, 6), (w + .3, 9), (w + 1.1, -7), (b1, -9), (b1 + .5, 0), (e, 0)],
        neck=[(0, 0), (w * .35, 5), (w * .92, -24), (w + .16, 0), (w + .5, 2), (b1, 2), (b1 + .28, 0), (b1 + .42, 8), (b1 + .60, 1), (b1 + .74, 6), (b1 + .95, 0), (e, 0)],
        nyaw=[(0, 0), (w * .6, 6), (w + .2, 24), (w + .45, 25), (w + 1.55, -24), (b1, -25), (b1 + .6, 2), (e, 0)],
        head=[(0, 0), (w * .35, 6), (w * .92, -17), (w + .16, -11), (b1, -10), (b1 + .28, -7), (b1 + .42, 9), (b1 + .60, -3), (b1 + .74, 6), (b1 + .95, 0), (e, 0)],
        hyaw=[(0, 0), (w + .2, 9), (w + .45, 9), (w + 1.55, -9), (b1, -9), (b1 + .6, 0), (e, 0)],
        roll=[(0, 0), (w * .9, -2), (w + .4, 2), (w + 1.5, -2), (b1 + .4, 0), (e, 0)],
        tail=[(0, 0), (w * .92, 15), (w + .15, -3), (b1, 1), (b1 + .5, 4), (e, 0)],
        sway=[(0, 0), (w * .5, 20), (w + .3, -26), (w + 1.4, 26), (b1 + .3, 12), (e, 0)])
    mouth = [(0, 5), (w * .45, 8), (w * .86, 13), (w + .08, 40), (w + .3, 46), (w + 1.2, 43), (b1 - .06, 44), (b1 + .16, 8), (b1 + .30, 5), (b1 + .42, 24), (b1 + .54, 5),
             (b1 + .74, 18), (b1 + .88, 4), (e, 5)]
    feet = {
        "front.L": Steps(rig, "front.L", [(w * .5, w * .78, .04, -.03, 0), (b1 + .55, b1 + .82, 0, 0, 0)]),
        "front.R": Steps(rig, "front.R", [(w * .82, w + .06, -.04, -.08, 0), (b1 + .85, b1 + 1.12, 0, 0, 0)]),
    }
    return drago(rig, cfg, name, e, ch, feet, mouth, contact=w, tremble=[(w * .55, w, 1.0, 9), (w + .05, b1, 1.1, 13)])


def slam(rig, cfg, w, act, rec, name):
    """Schianto (rosso): si alza sulle zampe dietro con il petto scoperto, resta sospeso un attimo e ricade con tutto il peso."""
    c, e = w + act * .35, w + act + rec
    ch = Channels(
        y=[(0, 0), (w * .30, .05), (w * .72, .15), (w * .94, .14), (c, -.14), (c + .2, -.15), (e - .2, 0), (e, 0)],
        z=[(0, 0), (w * .28, -.08), (w * .72, -.01), (w * .94, 0), (c, -.085), (c + .16, -.075), (c + .30, -.10), (e - .2, -.01), (e, 0)],
        pitch=[(0, 0), (w * .28, 2), (w * .74, -22), (w * .94, -24), (c, 1), (c + .16, 1), (c + .32, 2.5), (e - .2, 0), (e, 0)],
        spine=[(0, 0), (w * .28, 6), (w * .76, -17), (w * .94, -18), (c, 8), (c + .2, 4), (e - .2, 0), (e, 0)],
        roll=[(0, 0), (w * .7, 4), (c, 0), (c + .3, -2), (e, 0)],
        neck=[(0, 0), (w * .28, 7), (w * .78, -20), (w * .95, -13), (c, 5), (c + .14, 3), (c + .32, 6), (e - .3, 1), (e, 0)],
        head=[(0, 0), (w * .28, 6), (w * .80, 10), (w * .95, 9), (c, 0), (c + .14, -4), (c + .3, 3), (e, 0)],
        nyaw=[(0, 0), (w * .5, 8), (w * .85, -5), (c, 0), (c + .5, 4), (e, 0)],
        tail=[(0, 0), (w * .28, 5), (w * .74, 27), (w * .94, 28), (c + .04, 20), (c + .26, -5), (c + .5, 4), (e, 0)],
        sway=[(0, 0), (w * .5, 22), (w * .9, -16), (c + .2, 14), (e - .3, -5), (e, 0)])
    mouth = [(0, 5), (w * .3, 8), (w * .75, 32), (w * .95, 40), (c, 12), (c + .10, 20), (c + .4, 8), (e, 5)]
    feet = {
        "front.L": reared(rig, "front.L", w * .30, c - .01, (.05, -.12, .10), e - .50, land=-.16),
        "front.R": reared(rig, "front.R", w * .36, c - .025, (-.05, -.06, .06), e - .28, land=-.12),
    }
    # le dita, lunghe 80 cm, si spianano prima di toccare: se restano piegate le punte entrano nel terreno
    flat = {leg: (lambda t, f=f: (lambda q: dict(q, toe=q["toe"] * smooth(q["toe"], 8, 24)))(f(t))) for leg, f in feet.items()}
    return drago(rig, cfg, name, e, ch, flat, mouth, contact=w, tremble=[(w * .7, w, 1.2, 9)], ritto=True)


def beach_charge(rig, cfg, w, act, rec, name):
    """Carica (rossa): raspa il fango, si rannicchia, galoppa a bocca spalancata e frena di ventre."""
    e = w + act + rec
    g, gch = run_gait(rig, cfg, period=cfg.get("charge_period", .45), stride=cfg.get("charge_stride", .72))
    b0, b1 = w - .06, w + act
    ch = Channels(
        y=[(0, 0), (w * .4, .06), (w * .88, .13), (w + .05, -.10), (w + .25, 0), (b1, 0), (b1 + .26, .09), (b1 + .65, .04), (e, 0)],
        z=[(0, 0), (w * .4, -.05), (w * .88, -.10), (w + .06, .01), (w + .25, 0), (b1, 0), (b1 + .22, -.12), (b1 + .7, -.06), (e, 0)],
        pitch=[(0, 0), (w * .88, 1.5), (w + .06, -5), (w + .25, 0), (b1, 0), (b1 + .20, -4), (b1 + .5, 2), (e, 0)],
        spine=[(0, 0), (w * .88, 7), (w + .06, -7), (w + .25, 0), (b1, 0), (b1 + .22, 7), (b1 + .8, 1), (e, 0)],
        bend=[(0, 0), (w * .4, -9), (w * .8, 9), (w + .1, 0), (b1, 0), (b1 + .3, 14), (b1 + .8, -3), (e, 0)],
        roll=[(0, 0), (w * .4, 3), (w + .1, 0), (b1, 0), (b1 + .25, -4), (b1 + .7, 1), (e, 0)],
        neck=[(0, 0), (w * .4, 5), (w * .88, -9), (w + .1, 6), (w + .26, 3), (b1, 3), (b1 + .2, -12), (b1 + .55, 7), (e, 0)],
        head=[(0, 0), (w * .4, 5), (w * .88, 8), (w + .1, -4), (b1, -3), (b1 + .22, -6), (b1 + .6, 4), (e, 0)],
        nyaw=[(0, 0), (w * .4, 14), (w * .75, -10), (w + .1, 0), (b1, 0), (b1 + .35, -10), (b1 + .9, 3), (e, 0)],
        hroll=[(0, 0), (w * .45, -8), (w * .8, 6), (w + .1, 0), (b1 + .5, 0), (b1 + .64, 9), (b1 + .78, -8), (b1 + .92, 0), (e, 0)],
        tail=[(0, 0), (w * .88, 12), (w + .15, 0), (b1, 0), (b1 + .2, 16), (b1 + .6, -3), (e, 0)],
        sway=[(0, 0), (w * .3, 30), (w * .65, -34), (w * .95, 18), (w + .22, 0), (b1, 0), (b1 + .3, -34), (b1 + .75, 14), (e, 0)])

    def weight(t):
        return smooth(t, b0, b0 + .18) * (1 - smooth(t, b1 - .10, b1 + .20))

    def value(c, t):
        k = weight(t)
        return ch(c, t) + (k * gch(c, t - b0) * (.7 if c in ("spine", "neck", "head", "tail", "pitch") else 1.0) if k > 0 else 0.0)

    raspa = paw(rig, "front.R", .08, 2)
    brake = {
        "front.L": Steps(rig, "front.L", [(-.2, -.1, .03, -.15, 0), (b1 + .60, b1 + .86, 0, 0, 0)]),
        "front.R": Steps(rig, "front.R", [(-.2, -.1, -.03, -.10, 0), (b1 + .84, b1 + 1.10, 0, 0, 0)]),
        "hind.L": Steps(rig, "hind.L", [(-.2, -.1, .02, -.10, 0), (b1 + .72, b1 + .98, 0, 0, 0)]),
        "hind.R": Steps(rig, "hind.R", [(-.2, -.1, -.02, -.14, 0), (b1 + .48, b1 + .74, 0, 0, 0)]),
    }

    def foot(leg):
        def at(t):
            still = (raspa(t) if leg == "front.R" else rig.planted(leg)) if t < w + act * .5 else brake[leg](t)
            return blend_feet(still, g.foot(leg, t - b0), weight(t))
        return at

    def slide(p, t):
        k = weight(t)
        if k > 0:
            for leg in LEGS:
                run_slide(rig, p, leg)
                p["slide"][leg] *= k
    mouth = [(0, 5), (w * .4, 10), (w * .9, 18), (w + .15, 36), (b1 - .10, 42), (b1 + .04, 3), (b1 + .3, 7), (b1 + .6, 14), (e, 5)]
    return drago(rig, cfg, name, e, value, {leg: foot(leg) for leg in LEGS}, mouth, contact=w, slide=slide,
                 tremble=[(w * .4, w, 1.0, 10)])


# ---------------------------------------------------------------- reazioni
def roar(rig, cfg, name="Roar", e=2.4):
    """Muggito del coccodrillo: testa e coda si alzano ad arco, i fianchi vibrano, poi il petto ricade."""
    ch = Channels(
        y=[(0, 0), (.4, .04), (.8, .08), (1.6, .08), (1.95, -.02), (e, 0)],
        z=[(0, 0), (.4, -.07), (.8, -.03), (1.6, -.03), (1.92, -.08), (2.1, -.03), (e, 0)],
        pitch=[(0, 0), (.4, 2), (.85, -9), (1.6, -10), (1.95, 2), (e, 0)],
        spine=[(0, 0), (.4, 6), (.85, -15), (1.6, -16), (1.97, 4), (e, 0)],
        neck=[(0, 0), (.4, 9), (.88, -25), (1.6, -22), (1.98, 9), (2.2, -1), (e, 0)],
        head=[(0, 0), (.4, 6), (.9, -20), (1.6, -17), (1.98, 7), (e, 0)],
        nyaw=[(0, 0), (.8, 0), (1.0, 8), (1.25, -9), (1.5, 5), (1.7, 0), (e, 0)],
        hroll=[(0, 0), (.8, 0), (1.0, -7), (1.25, 7), (1.5, -4), (1.7, 0), (e, 0)],
        tail=[(0, 0), (.4, -4), (.95, 24), (1.6, 23), (2.05, 1), (e, 0)],
        sway=[(0, 0), (.4, 16), (1.0, -20), (1.5, 20), (2.0, -6), (e, 0)])
    mouth = [(0, 5), (.4, 7), (.85, 44), (1.1, 47), (1.55, 44), (1.9, 6), (2.1, 9), (e, 5)]
    feet = {"front.L": Steps(rig, "front.L", [(.42, .68, .05, .0, 0), (1.98, 2.22, 0, 0, 0)]),
            "front.R": Steps(rig, "front.R", [(.52, .78, -.05, .0, 0), (2.08, 2.34, 0, 0, 0)])}
    return drago(rig, cfg, name, e, ch, feet, mouth, tremble=[(.8, 1.7, 1.5, 13)])


def hit(rig, cfg):
    e = .95
    ch = Channels(
        y=[(0, 0), (.10, .05), (.24, .08), (.55, .02), (e, 0)], x=[(0, 0), (.13, .03), (.26, .045), (.6, -.005), (e, 0)],
        z=[(0, 0), (.09, .005), (.25, -.055), (.55, .003), (e, 0)], roll=[(0, 0), (.12, 6), (.26, 4), (.56, -2), (e, 0)],
        bend=[(0, 0), (.13, 13), (.28, 9), (.6, -4), (e, 0)], spine=[(0, 0), (.13, -4), (.28, 4), (.6, -1), (e, 0)],
        nyaw=[(0, 0), (.11, 24), (.24, 18), (.56, -6), (e, 0)], neck=[(0, 0), (.11, -14), (.28, 6), (.6, -1), (e, 0)],
        head=[(0, 0), (.11, -10), (.28, 6), (.6, -1), (e, 0)], hroll=[(0, 0), (.12, 16), (.28, -6), (.56, 3), (e, 0)],
        tail=[(0, 0), (.14, 10), (.34, -4), (.66, 2), (e, 0)], sway=[(0, 0), (.16, -40), (.40, 24), (.7, -7), (e, 0)])
    feet = {"front.L": Steps(rig, "front.L", [(.07, .26, .05, .04, 0), (.60, .82, 0, 0, 0)]),
            "front.R": Steps(rig, "front.R", [(.24, .44, .02, .03, 0), (.70, .92, 0, 0, 0)]),
            "hind.L": Steps(rig, "hind.L", [(.14, .34, .04, .04, 0), (.64, .88, 0, 0, 0)])}
    return drago(rig, cfg, "Hit", e, ch, feet, [(0, 5), (.10, 30), (.24, 24), (.5, 6), (e, 5)])


def yield_(rig, cfg):
    """Resa: ondeggia, cede davanti e poi dietro, si adagia sul ventre e posa il mento a terra; un ultimo sbuffo."""
    e, d = 3.6, cfg.get("lie_drop", .16)
    n, hd, tl = cfg.get("lie_neck", 10), cfg.get("lie_head", -6), cfg.get("lie_tail", -4)
    ch = Channels(
        x=[(0, 0), (.4, .03), (.9, -.02), (1.5, .01), (e, .01)], y=[(0, 0), (.4, .03), (1.2, -.03), (2.0, 0), (e, 0)],
        z=[(0, 0), (.4, -.02), (.75, -.015), (1.3, -d * .6), (1.95, -d - .012), (2.15, -d + .008), (2.4, -d), (e, -d)],
        pitch=[(0, 0), (.4, -2), (1.3, 5), (1.6, 4), (2.0, 0), (e, 0)], roll=[(0, 0), (.4, 5), (.9, -5), (1.5, 2), (2.1, 3), (e, 3)],
        spine=[(0, 0), (.4, -4), (1.3, 5), (2.0, 2), (e, 2)], bend=[(0, 0), (.5, 9), (1.0, -9), (1.9, 9), (e, 11)],
        neck=[(0, 0), (.4, -13), (.95, 8), (1.45, -5), (2.05, n + 4), (2.35, n), (2.8, n - 1.5), (3.2, n), (e, n)],
        head=[(0, 0), (.4, -9), (.95, 7), (1.5, 5), (2.1, hd - 2), (2.4, hd), (e, hd)],
        nyaw=[(0, 0), (.45, 15), (1.0, -13), (1.8, 8), (2.4, 14), (e, 14)], hroll=[(0, 0), (.45, 10), (1.0, -10), (1.9, 3), (2.4, 5), (e, 5)],
        tail=[(0, 0), (.45, 13), (1.3, 10), (2.2, tl), (2.4, tl + 2), (2.6, tl), (e, tl)],
        sway=[(0, 0), (.45, 26), (1.1, -26), (2.1, 30), (2.8, 42), (e, 42)])
    mouth = [(0, 5), (.4, 30), (.9, 14), (1.4, 24), (2.05, 5), (2.3, 3), (2.75, 10), (3.2, 3), (e, 3)]
    feet = {"front.L": Steps(rig, "front.L", [(.25, .52, .04, .02, 0), (1.25, 1.62, .07, -.08, 0)], lift=.05),
            "front.R": Steps(rig, "front.R", [(.66, .94, -.02, -.04, 0), (1.45, 1.82, -.07, -.10, 0)], lift=.05),
            "hind.L": Steps(rig, "hind.L", [(.46, .74, .03, 0, 0), (1.55, 1.88, .07, -.03, 0)], lift=.04),
            "hind.R": Steps(rig, "hind.R", [(1.65, 1.98, -.07, .02, 0)], lift=.04)}
    clip = drago(rig, cfg, "Yield", e, ch, feet, mouth, piega=.5)
    clip.hold_end = True
    return clip


def clips(sk, cfg):
    rig = Rig(sk, cfg)
    at = cfg["attacchi"]
    out = [idle(rig, cfg), walk(rig, cfg), run(rig, cfg), hit(rig, cfg), yield_(rig, cfg), roar(rig, cfg), tired_idle(rig, cfg), tired_walk(rig, cfg), tired_run(rig, cfg)]
    make = {
        "affondo": lambda t, n: lunge(rig, cfg, *t, n), "nebbia": lambda t, n: lunge(rig, cfg, *t, n, side=1.0),
        "morsi": lambda t, n: bite_pair(rig, cfg, *t, n), "schiocco": lambda t, n: tail_blow(rig, cfg, *t, n, low=False),
        "spazzata": lambda t, n: tail_blow(rig, cfg, *t, n, low=True), "fiato": lambda t, n: breath(rig, cfg, *t, n),
        "schianto": lambda t, n: slam(rig, cfg, *t, n), "carica": lambda t, n: beach_charge(rig, cfg, *t, n),
    }
    for key, val in at.items():
        out.append(make[key](val["tempi"], val["nome"]))
    out.append(lunge(rig, cfg, *at["affondo"]["tempi"], "Attack"))  # colpo di riserva di CreatureAnimator
    for clip in out:
        Settle(sk, clip)
        Fluida(sk, clip)
    return out
