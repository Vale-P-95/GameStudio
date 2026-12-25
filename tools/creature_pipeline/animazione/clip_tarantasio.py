"""Coreografie del Tarantasio, drago basso e lungo come un coccodrillo, sul motore di `motore.py`.

Riferimenti di movimento: il coccodrillo che cammina alto sulle zampe, si acquatta, scatta e chiude le mascelle, frusta con la
coda e muggisce ad arco, con testa e coda fuori dall'acqua. I tempi dei colpi arrivano da [clips.attacchi] del toml, che ripete
`src/resources/attacks/t_*.tres`. La base ha la bocca modellata aperta: `bocca_base` dice di quanti gradi, `mouth` parte da chiusa.
"""
import math

from clip_quadrupede import Channels, Clip, Rig, Steps, neutral_start, paw, reared, run_gait, run_slide, walk_channels
from motore import LEGS, Fluida, Gait, Settle, blend_feet, smooth

TAU = 2 * math.pi
CROC_PHASES = {"hind.L": 0.0, "front.R": 0.40, "hind.R": 0.5, "front.L": 0.90}


def catena(sk):
    """Ossa dalla testa alla punta della coda con la loro coordinata lungo il corpo (testa -3, bacino 0, coda 1..7)."""
    spine = [(b, -0.4 * (i + 1)) for i, b in enumerate(sk.spines)]
    neck = [(b, -2.0 - 0.5 * i) for i, b in enumerate(sk.necks)]
    tail = [(b, 1.0 + i) for i, b in enumerate(sk.tails)]
    return spine, neck, tail


def serpeggio(sk, period, spine, neck, tail, k=0.7, phase=0.0, verso=1, sguardo=0.8):
    """Onda che corre dal collo alla coda (gradi per osso, sull'asse `verso`: 0 beccheggio, 1 imbardata).

    La testa toglie quasi tutto quello che collo e torace le danno: resta puntata mentre il corpo ondeggia.
    """
    sp, nk, tl = catena(sk)

    def add(rots, t):
        a = TAU * t / period + phase
        carried = 0.0
        for bones, amp in ((sp, spine), (nk, neck), (tl, tail)):
            for j, (b, s) in enumerate(bones):
                grow = 0.5 + 0.9 * j / (len(bones) - 1) if bones is tl else 1.0
                v = amp * grow * math.sin(a - k * (s + 3.0))
                _bump(rots, b, verso, v)
                if bones is not tl:
                    carried += v
        _bump(rots, "head", verso, -sguardo * carried)
    return add


def frustata(sk, end, t0, amp, hz=3.0, decay=5.0, delay=0.05, verso=1, parts=("neck", "tail")):
    """Contraccolpo smorzato che parte a `t0` dal collo e arriva in ritardo alla punta della coda."""
    groups = dict(zip(("spine", "neck", "tail"), catena(sk)))

    def add(rots, t):
        fade = 1 - smooth(t, end - 0.3, end - 0.02)
        for part in parts:
            for b, s in groups[part]:
                u = t - t0 - delay * (s + 3.0)
                if u > 0:
                    share = 1.0 if part == "tail" else 0.45
                    _bump(rots, b, verso, share * amp * fade * smooth(u, 0, 0.09) * math.sin(TAU * hz * u) * math.exp(-decay * u))
    return add


def _bump(rots, bone, axis, value):
    r = list(rots.get(bone, (0.0, 0.0, 0.0)))
    r[axis] += value
    rots[bone] = tuple(r)


def drago(rig, cfg, name, length, ch, feet=None, mouth=(), contact=None, tremble=(), loop=False, slide=None, speed=0.0, ritto=False, splay=1.0, piega=1.0, onde=()):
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
        for onda in onde:
            onda(p["rot"], t)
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
    """In agguato: tre respiri pesanti che muovono tutto il corpo, la testa cerca (guarda, si ferma, annusa, si volta),
    le mascelle si spalancano in uno sbadiglio e schioccano, un'onda lenta corre fino alla punta della coda."""
    n = 8.0
    look = Channels(
        period=n,
        nyaw=[(0, 0), (1.1, 17), (2.3, 19), (3.3, 1), (4.2, -21), (5.4, -18), (6.5, -3), (7.2, 5)],
        hyaw=[(0, -2), (0.9, 10), (2.3, 7), (3.2, -2), (4.0, -11), (5.4, -7), (6.3, 1), (7.2, 3)],
        neck=[(0, 1), (2.4, 3), (3.5, -3), (4.4, -12), (5.3, -9), (6.1, -4), (6.9, 7), (7.5, 3)],
        head=[(0, 0), (1.8, -2), (3.4, 2), (4.3, -8), (4.6, -3), (4.9, -9), (5.3, -2), (6.2, -11), (6.95, 6), (7.5, 1)],
        hroll=[(0, 0), (1.4, 9), (2.4, 8), (3.6, 0), (4.3, -10), (5.4, -8), (6.4, 3), (7.0, -2)],
        roll=[(0, 0), (2.0, 2.0), (4.0, -0.5), (6.0, -2.0)],
        x=[(0, 0), (2.0, .022), (4.0, 0), (6.0, -.022)])
    jaw = Channels(period=n, head=[(0, 5), (1.3, 9), (2.6, 4), (3.9, 8), (5.2, 5), (5.9, 22), (6.5, 31), (6.82, 27), (6.95, 0), (7.08, 8), (7.22, 1), (7.6, 6)])

    def ch(name, t):
        a = TAU * t / n
        b = math.sin(3 * a)  # il respiro
        return look(name, t) + {
            "z": .017 * b, "spine": -7.0 * b, "neck": 2.2 * math.sin(3 * a - .7), "head": -1.8 * math.sin(3 * a - 1.2),
            "twist": -1.4 * math.sin(a), "bend": 5.0 * math.sin(a + .5), "tail": 4.0 * math.sin(3 * a - 2.0),
            "sway": 24.0 * math.sin(a - .3), "curl": 7.0 * math.sin(2 * a),
        }.get(name, 0.0)
    return drago(rig, cfg, "Idle", n, ch, loop=True, mouth=lambda c, t: jaw(c, t) + 1.5 * max(0.0, math.sin(3 * TAU * t / n)),
                 onde=[serpeggio(rig.sk, n / 2, .7, 1.0, 4.2, k=.75),
                       serpeggio(rig.sk, n / 3, .8, -.5, 1.0, k=.5, verso=0, sguardo=.6)])


def crawl(rig, cfg, name, period, stride, duty, lift, amp, droop, mouth, onde=()):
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
    return drago(rig, cfg, name, period, ch, feet, mouth=mouth, loop=True, slide=slide, speed=g.speed,
                 onde=[serpeggio(rig.sk, period, .35 * amp, 1.3 * amp, 4.8 * amp, k=.72), *onde])


def walk(rig, cfg):
    """Passo alto e pesante: tutta la colonna fa una S che corre fino alla coda, il petto cade a ogni appoggio."""
    p = cfg.get("walk_period", 1.5)

    def heave(rots, t):  # il colpo di ogni zampata risale il collo e la testa
        a = 2 * TAU * t / p
        for bone, deg, late in (("neck_01", 1.6, 1.1), ("neck_02", 1.8, 1.6), ("head", -3.2, 2.1)):
            _bump(rots, bone, 0, deg * math.sin(a - late))
    return crawl(rig, cfg, "Walk", p, cfg.get("walk_stride", .50), .64, .095, 1.0, {"z": -.03},
                 lambda _c, t: 6.0 + 4.0 * math.sin(TAU * 2 * t / p - 1.0), onde=[heave])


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
                 mouth=lambda _c, t: 16.0 + 9.0 * math.sin(TAU * t / g.period),
                 onde=[serpeggio(rig.sk, g.period, 1.2, 1.0, 3.6, k=.6),
                       serpeggio(rig.sk, g.period, .8, -1.2, 3.0, k=.8, phase=-1.0, verso=0)])


# ---------------------------------------------------------------- colpi
def lunge(rig, cfg, w, act, rec, name, side=0.0):
    """Affondi (bianchi, parabili). `side` zero: l'affondo dalle canne, alto e diritto (la testa si leva indietro come un
    serpente e cala a fiocina). Altrimenti l'affondo nella nebbia: raso terra, carica di lato e falcia da parte a parte."""
    c, e = w + act * .30, w + act + rec
    if not side:
        ch = Channels(
            y=[(0, 0), (w * .50, .11), (w * .88, .18), (c, -.40), (c + .14, -.46), (c + .50, -.34), (e - .12, -.01), (e, 0)],
            z=[(0, 0), (w * .45, -.045), (w * .88, -.055), (c - .03, .035), (c + .15, -.095), (c + .34, -.055), (c + .6, -.04), (e, 0)],
            pitch=[(0, 0), (w * .5, -2), (w * .88, -4), (c - .04, -4), (c + .16, 3.5), (c + .5, .5), (e, 0)],
            spine=[(0, 0), (w * .5, -8), (w * .88, -11), (c, -8), (c + .18, 12), (e - .3, -1), (e, 0)],
            bend=[(0, 0), (w * .5, 7), (w * .9, 9), (c, -5), (c + .35, 2), (e, 0)],
            roll=[(0, 0), (w * .85, 3), (c + .05, -3), (c + .5, 1), (e, 0)],
            neck=[(0, 0), (w * .45, -22), (w * .90, -40), (c - .08, -12), (c + .03, 9), (c + .16, 22), (c + .55, 9), (e - .25, -3), (e, 0)],
            nyaw=[(0, 0), (w * .5, -7), (w * .9, -10), (c, 4), (c + .30, -3), (e, 0)],
            head=[(0, 0), (w * .5, 12), (w * .90, 22), (c - .08, -14), (c + .06, -2), (c + .18, 10), (c + .6, -3), (e, 0)],
            hroll=[(0, 0), (w * .88, 7), (c, -6), (c + .22, 14), (c + .36, -13), (c + .50, 9), (c + .66, -3), (e, 0)],
            tail=[(0, 0), (w * .88, 20), (c + .05, -4), (c + .3, 10), (e - .45, 0), (e, 0)],
            sway=[(0, 0), (w * .4, 30), (w * .9, -36), (c + .08, 30), (c + .45, -14), (e, 0)])
        mouth = [(0, 5), (w * .45, 14), (w * .80, 34), (c - .08, 56), (c - .03, 52), (c + .035, -1), (c + .10, 9), (c + .18, 0), (c + .5, 8), (e, 5)]
        tremble = [(w * .5, w * .95, 1.6, 10)]
    else:
        ch = Channels(
            y=[(0, 0), (w * .50, .06), (w * .88, .08), (c, -.29), (c + .16, -.33), (c + .50, -.28), (e - .12, -.01), (e, 0)],
            x=[(0, 0), (w * .85, .05), (c, -.02), (c + .2, -.07), (c + .55, -.04), (e - .1, 0), (e, 0)],
            z=[(0, 0), (w * .45, -.07), (w * .90, -.12), (c, -.075), (c + .2, -.085), (c + .5, -.05), (e, 0)],
            pitch=[(0, 0), (w * .85, 4), (c, -2), (c + .5, .5), (e, 0)],
            spine=[(0, 0), (w * .85, 9), (c, -5), (c + .3, 3), (e, 0)],
            bend=[(0, 0), (w * .5, 8), (w * .90, 13), (c + .04, -6), (c + .2, -12), (c + .55, 4), (e, 0)],
            roll=[(0, 0), (w * .88, 9), (c + .05, -7), (c + .25, -10), (c + .55, 3), (e, 0)],
            neck=[(0, 0), (w * .50, 5), (w * .90, 6), (c, -3), (c + .25, -12), (c + .55, 3), (e, 0)],
            nyaw=[(0, 0), (w * .5, -28), (w * .90, -52), (c - .03, -12), (c + .12, 30), (c + .26, 46), (c + .55, 24), (e - .2, -3), (e, 0)],
            head=[(0, 0), (w * .90, 3), (c - .04, -10), (c + .3, -2), (e, 0)],
            hyaw=[(0, 0), (w * .90, -18), (c, 4), (c + .2, 22), (c + .5, 8), (e, 0)],
            hroll=[(0, 0), (w * .88, 30), (c - .02, -48), (c + .24, -58), (c + .46, 10), (c + .62, -12), (c + .80, 4), (e, 0)],
            tail=[(0, 0), (w * .88, 7), (c + .05, 3), (c + .3, 9), (e - .2, -1), (e, 0)],
            sway=[(0, 0), (w * .5, 34), (w * .92, 74), (c + .12, -62), (c + .55, 24), (e, 0)])
        mouth = [(0, 5), (w * .5, 16), (w * .90, 24), (c - .09, 48), (c - .02, 44), (c + .05, 2), (c + .15, 16), (c + .26, 1), (c + .5, 10), (e, 5)]
        tremble = [(w * .55, w, 2.0, 7)]
    feet = {
        "front.L": Steps(rig, "front.L", [(w - .08, c + .05, .02, -.40, 0), (c + .54, c + .80, 0, -.12, 0), (e - .26, e - .04, 0, 0, 0)], lift=.13),
        "front.R": Steps(rig, "front.R", [(w - .05 - .12 * side, c + .09, -.02 - .06 * side, -.33, 0), (c + .40, c + .64, 0, -.10, 0), (e - .42, e - .18, 0, 0, 0)], lift=.13),
        "hind.L": Steps(rig, "hind.L", [(w - .07, c + .15, .01, -.25, 0), (c + .64, c + .90, 0, 0, 0)], lift=.09),
        "hind.R": Steps(rig, "hind.R", [(w + .04, c + .20, -.01 - .05 * side, -.29, 0), (c + .80, c + 1.04, 0, 0, 0)], lift=.09),
    }
    onde = [frustata(rig.sk, e, c + .04, 4.5 if side else 5.5, hz=2.6, decay=4.5, verso=1 if side else 0)]
    return drago(rig, cfg, name, e, ch, feet, mouth, contact=w, tremble=tremble, onde=onde)


def bite_pair(rig, cfg, w, act, rec, name):
    """Doppio morso: una mascellata da destra e una da sinistra, il collo fa da frusta e i piedi seguono."""
    c1, c2, e = w + .04, w + act - .03, w + act + rec
    ch = Channels(
        y=[(0, 0), (w * .75, .12), (c1, -.18), (c1 + .13, -.10), (c2, -.32), (c2 + .15, -.29), (e - .1, 0), (e, 0)],
        x=[(0, 0), (w * .75, .07), (c1, -.05), (c2, .06), (c2 + .3, .01), (e, 0)],
        z=[(0, 0), (w * .75, -.055), (c1, -.005), (c1 + .13, -.03), (c2, -.012), (c2 + .16, -.055), (c2 + .4, -.035), (e, 0)],
        pitch=[(0, 0), (w * .75, 1), (c1, -2), (c2, -3), (c2 + .2, 3), (e, 0)],
        spine=[(0, 0), (w * .75, -7), (c1, 3), (c1 + .13, -9), (c2 + .03, 9), (e - .2, 0), (e, 0)],
        bend=[(0, 0), (w * .75, 16), (c1 + .02, -11), (c1 + .13, -14), (c2 + .02, 12), (c2 + .3, 3), (e, 0)],
        roll=[(0, 0), (w * .75, 5), (c1, -5), (c2, 7), (c2 + .3, 0), (e, 0)],
        neck=[(0, 0), (w * .75, -24), (c1, 5), (c1 + .13, -20), (c2, 8), (c2 + .3, 1), (e, 0)],
        nyaw=[(0, 0), (w * .75, -44), (c1, 16), (c1 + .12, 40), (c2, -22), (c2 + .16, -30), (c2 + .5, 7), (e, 0)],
        head=[(0, 0), (w * .75, 9), (c1, -8), (c1 + .13, 6), (c2, -8), (c2 + .12, 5), (c2 + .35, -2), (e, 0)],
        hyaw=[(0, 0), (w * .75, -14), (c1, 11), (c1 + .12, 17), (c2, -12), (c2 + .3, -3), (e, 0)],
        hroll=[(0, 0), (w * .75, 24), (c1, -30), (c1 + .13, -25), (c2, 34), (c2 + .22, 16), (c2 + .5, -5), (e, 0)],
        tail=[(0, 0), (w * .75, 11), (c2, 3), (c2 + .3, 9), (e, 0)],
        sway=[(0, 0), (w * .75, -54), (c1 + .05, 36), (c2 + .05, -52), (c2 + .42, 20), (e, 0)])
    mouth = [(0, 5), (w * .6, 24), (c1 - .10, 50), (c1 - .03, 44), (c1 + .03, -1), (c1 + .08, 8), (c2 - .09, 52), (c2 - .03, 46), (c2 + .03, -1),
             (c2 + .09, 9), (c2 + .16, 0), (c2 + .45, 8), (e, 5)]
    feet = {
        "front.R": Steps(rig, "front.R", [(w - .12, c1 + .03, -.02, -.25, 0), (e - .52, e - .28, 0, 0, 0)], lift=.09),
        "front.L": Steps(rig, "front.L", [(c1 + .07, c2 + .03, .02, -.34, 0), (e - .34, e - .08, 0, 0, 0)], lift=.09),
        "hind.L": Steps(rig, "hind.L", [(w + .02, c1 + .18, .01, -.12, 0), (e - .44, e - .18, 0, 0, 0)]),
    }
    return drago(rig, cfg, name, e, ch, feet, mouth, contact=w, tremble=[(w * .4, w, 1.4, 11)], piega=.5,
                 onde=[frustata(rig.sk, e, c2 + .03, 5.0, hz=2.8, decay=4.5)])


def tail_blow(rig, cfg, w, act, rec, name, low):
    """Colpi di coda (rossi). `low` falso: la coda si inarca alta come quella di uno scorpione, resta sospesa e si
    abbatte di schianto; vero: si avvolge da un lato, striscia a terra e spazza in un giro largo, da saltare."""
    c, e = w + act * .55, w + act + rec
    a, b = (18.0, -20.0) if low else (11.0, -11.0)  # e' la coda, lunga 10 m, che spazza
    # la coda arriva in ritardo sul corpo (vedi Rig.body): le sue chiavi partono prima del contatto
    k = c - (.10 if low else .17)
    if low:
        tail = [(0, 0), (w * .5, -3), (w * .9, -6), (c, 1), (w + act, 2), (e - .3, 0), (e, 0)]
        sway = [(0, 0), (w * .28, 24), (w * .72, -118), (w * .90, -128), (k, 20), (w + act - .06, 134), (w + act + .12, 148),
                (w + act + .6, -22), (e - .1, 0), (e, 0)]
        curl = [(0, 0), (w * .8, -8), (k, 8), (w + act + .3, 0), (e, 0)]
    else:
        tail = [(0, 0), (w * .30, 40), (w * .62, 104), (w * .80, 112), (k - .02, 24), (k + .05, -18), (k + .17, 16),
                (k + .30, -8), (k + .48, 4), (e - .2, 0), (e, 0)]
        sway = [(0, 0), (w * .30, 18), (w * .80, -30), (k, 6), (k + .25, 14), (e - .3, -6), (e, 0)]
        curl = [(0, 0), (w * .8, 6), (k, -6), (w + act + .3, 0), (e, 0)]
    ch = Channels(
        turn=[(0, 0), (w * .85, a), (w * .97, a + 2), (c, b * .55), (w + act, b), (w + act + .12, b * 1.06), (e - .08, 0), (e, 0)],
        z=[(0, 0), (w * .35, .012), (w * .9, -.075), (c - .06, .0), (c + .06, -.09), (c + .18, -.04), (c + .34, -.065), (e, 0)],
        y=[(0, 0), (w * .9, -.06), (c, .06), (w + act + .1, .07), (e, 0)],
        pitch=[(0, 0), (w * .9, 1 if low else 6), (c, 0 if low else -5), (w + act + .15, 2), (e, 0)],
        roll=[(0, 0), (w * .9, 8), (c, -12), (w + act + .1, -8), (w + act + .4, 4), (e, 0)],
        bend=[(0, 0), (w * .45, 8), (w * .92, 14 if low else 10), (c, -7), (w + act, -14 if low else -9), (w + act + .4, 4), (e, 0)],
        spine=[(0, 0), (w * .9, 6), (c, -7), (w + act + .2, 4), (e, 0)],
        # la testa resta sul bersaglio mentre il corpo gira, poi guarda indietro il colpo
        nyaw=[(0, 0), (w * .88, -a * 1.1), (c, 12), (w + act, -b * .9), (e - .1, 0), (e, 0)],
        hyaw=[(0, 0), (w * .88, -12), (c, 4), (w + act, 13), (e - .1, 0), (e, 0)],
        neck=[(0, 0), (w * .88, -12), (c, 7), (w + act + .2, -6), (e, 0)],
        head=[(0, 0), (w * .88, 8), (c, -5), (w + act + .2, 4), (e, 0)],
        tail=tail, sway=sway, curl=curl)
    mouth = [(0, 5), (w * .6, 16), (w * .95, 28), (c, 42), (w + act + .1, 24), (w + act + .25, 36), (e - .3, 6), (e, 5)]
    d0, d1 = a, b
    feet = {
        "front.L": Steps(rig, "front.L", [(.02, w * .46, 0, 0, d0), (w - .02, w + act * .5, 0, 0, d1), (e - .62, e - .34, 0, 0, 0)], lift=.09),
        "hind.R": Steps(rig, "hind.R", [(.05, w * .52, 0, 0, d0), (w + .0, w + act * .55, 0, 0, d1), (e - .56, e - .28, 0, 0, 0)], lift=.09),
        "front.R": Steps(rig, "front.R", [(w * .40, w * .86, 0, 0, d0), (w + act * .40, w + act * 1.0, 0, 0, d1), (e - .36, e - .06, 0, 0, 0)], lift=.09),
        "hind.L": Steps(rig, "hind.L", [(w * .44, w * .90, 0, 0, d0), (w + act * .45, w + act * 1.05, 0, 0, d1), (e - .32, e - .03, 0, 0, 0)], lift=.09),
    }
    onde = [] if low else [frustata(rig.sk, e, c + .06, 6.0, hz=2.6, decay=4.0, verso=0, parts=("neck",))]
    return drago(rig, cfg, name, e, ch, feet, mouth, contact=w, tremble=[(w * .5, w * .95, 1.6, 9)], onde=onde)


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
        nyaw=[(0, 0), (w * .6, 6), (w + .2, 34), (w + .45, 36), (w + 1.55, -34), (b1, -36), (b1 + .6, 3), (e, 0)],
        head=[(0, 0), (w * .35, 6), (w * .92, -17), (w + .16, -11), (b1, -10), (b1 + .28, -7), (b1 + .42, 9), (b1 + .60, -3), (b1 + .74, 6), (b1 + .95, 0), (e, 0)],
        hyaw=[(0, 0), (w + .2, 9), (w + .45, 9), (w + 1.55, -9), (b1, -9), (b1 + .6, 0), (e, 0)],
        roll=[(0, 0), (w * .9, -2), (w + .4, 2), (w + 1.5, -2), (b1 + .4, 0), (e, 0)],
        tail=[(0, 0), (w * .92, 30), (w + .15, -3), (b1, 9), (b1 + .5, 6), (e, 0)],
        sway=[(0, 0), (w * .5, 20), (w + .3, -26), (w + 1.4, 26), (b1 + .3, 12), (e, 0)])
    mouth = [(0, 5), (w * .45, 8), (w * .86, 13), (w + .08, 40), (w + .3, 46), (w + 1.2, 43), (b1 - .06, 44), (b1 + .16, 8), (b1 + .30, 5), (b1 + .42, 24), (b1 + .54, 5),
             (b1 + .74, 18), (b1 + .88, 4), (e, 5)]
    feet = {
        "front.L": Steps(rig, "front.L", [(w * .5, w * .78, .04, -.03, 0), (b1 + .55, b1 + .82, 0, 0, 0)]),
        "front.R": Steps(rig, "front.R", [(w * .82, w + .06, -.04, -.08, 0), (b1 + .85, b1 + 1.12, 0, 0, 0)]),
    }
    return drago(rig, cfg, name, e, ch, feet, mouth, contact=w, tremble=[(w * .55, w, 1.0, 9), (w + .05, b1, 1.4, 13)],
                 onde=[frustata(rig.sk, e, w, 6.0, hz=2.2, decay=3.0, verso=0, parts=("tail",)),
                       frustata(rig.sk, e, b1 + .3, 5.0, hz=3.0, decay=3.5)])


def slam(rig, cfg, w, act, rec, name):
    """Schianto (rosso): si alza sulle zampe dietro con il petto scoperto, resta sospeso un attimo e ricade con tutto il peso."""
    c, e = w + act * .35, w + act + rec
    ch = Channels(
        y=[(0, 0), (w * .30, .05), (w * .72, .15), (w * .94, .14), (c, -.14), (c + .2, -.15), (e - .2, 0), (e, 0)],
        z=[(0, 0), (w * .28, -.08), (w * .72, -.01), (w * .94, 0), (c, -.085), (c + .16, -.075), (c + .30, -.10), (e - .2, -.01), (e, 0)],
        pitch=[(0, 0), (w * .28, 2), (w * .74, -22), (w * .94, -24), (c, 1), (c + .16, 1), (c + .32, 2.5), (e - .2, 0), (e, 0)],
        spine=[(0, 0), (w * .28, 6), (w * .76, -17), (w * .94, -18), (c, 8), (c + .2, 4), (e - .2, 0), (e, 0)],
        roll=[(0, 0), (w * .7, 4), (c, 0), (c + .3, -2), (e, 0)],
        neck=[(0, 0), (w * .28, 7), (w * .78, -20), (w * .95, -13), (c, -4), (c + .14, -8), (c + .32, 1), (e - .3, 1), (e, 0)],
        head=[(0, 0), (w * .28, 6), (w * .80, 10), (w * .95, 9), (c, 0), (c + .14, -4), (c + .3, 3), (e, 0)],
        nyaw=[(0, 0), (w * .5, 8), (w * .85, -5), (c, 0), (c + .5, 4), (e, 0)],
        tail=[(0, 0), (w * .28, 5), (w * .74, 27), (w * .94, 28), (c - .06, 34), (c + .10, -10), (c + .26, 16), (c + .45, -5), (c + .65, 3), (e, 0)],
        sway=[(0, 0), (w * .5, 22), (w * .9, -16), (c + .2, 14), (e - .3, -5), (e, 0)])
    mouth = [(0, 5), (w * .3, 10), (w * .75, 44), (w * .95, 54), (c - .02, 16), (c + .05, 1), (c + .16, 15), (c + .5, 8), (e, 5)]
    feet = {
        "front.L": reared(rig, "front.L", w * .30, c - .01, (.05, -.12, .10), e - .50, land=-.16),
        "front.R": reared(rig, "front.R", w * .36, c - .025, (-.05, -.06, .06), e - .28, land=-.12),
    }
    # le dita, lunghe 80 cm, si spianano prima di toccare: se restano piegate le punte entrano nel terreno
    flat = {leg: (lambda t, f=f: (lambda q: dict(q, toe=q["toe"] * smooth(q["toe"], 8, 24)))(f(t))) for leg, f in feet.items()}
    return drago(rig, cfg, name, e, ch, flat, mouth, contact=w, tremble=[(w * .7, w, 1.8, 9)], ritto=True,
                 onde=[frustata(rig.sk, e, c + .02, 7.0, hz=3.0, decay=4.0, delay=.035),
                       frustata(rig.sk, e, c + .02, 8.0, hz=2.6, decay=4.0, verso=0, parts=("neck",))])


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
        neck=[(0, 0), (w * .4, 8), (w * .88, -24), (w + .1, 6), (w + .26, 3), (b1, 3), (b1 + .2, -12), (b1 + .55, 7), (e, 0)],
        head=[(0, 0), (w * .4, 8), (w * .88, 16), (w + .1, -4), (b1, -3), (b1 + .22, -6), (b1 + .6, 4), (e, 0)],
        nyaw=[(0, 0), (w * .4, 14), (w * .75, -10), (w + .1, 0), (b1, 0), (b1 + .35, -10), (b1 + .9, 3), (e, 0)],
        hroll=[(0, 0), (w * .45, -8), (w * .8, 6), (w + .1, 0), (b1 + .5, 0), (b1 + .64, 9), (b1 + .78, -8), (b1 + .92, 0), (e, 0)],
        tail=[(0, 0), (w * .88, 30), (w + .15, 0), (b1, 0), (b1 + .2, 34), (b1 + .6, -3), (e, 0)],
        sway=[(0, 0), (w * .3, 52), (w * .65, -58), (w * .95, 30), (w + .22, 0), (b1, 0), (b1 + .3, -34), (b1 + .75, 14), (e, 0)])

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
    mouth = [(0, 5), (w * .4, 10), (w * .9, 40), (w + .15, 44), (b1 - .10, 52), (b1 + .04, 0), (b1 + .3, 7), (b1 + .6, 14), (e, 5)]
    return drago(rig, cfg, name, e, value, {leg: foot(leg) for leg in LEGS}, mouth, contact=w, slide=slide,
                 tremble=[(w * .4, w, 1.6, 10)],
                 onde=[frustata(rig.sk, e, b1 + .08, 7.0, hz=2.2, decay=3.0)])


# ---------------------------------------------------------------- reazioni
def roar(rig, cfg, name="Roar", e=2.4):
    """Muggito del coccodrillo: si schiaccia, poi testa e coda si alzano ad arco, scuote il capo a fauci spalancate,
    i fianchi vibrano e il petto ricade di schianto."""
    ch = Channels(
        y=[(0, 0), (.4, .07), (.8, .05), (1.6, .05), (1.95, -.07), (e, 0)],
        z=[(0, 0), (.4, -.08), (.8, -.04), (1.6, -.045), (1.92, -.095), (2.1, -.035), (e, 0)],
        pitch=[(0, 0), (.4, 2), (.85, -8), (1.6, -9), (1.95, 2), (e, 0)],
        spine=[(0, 0), (.4, 8), (.85, -14), (1.6, -14), (1.97, 5), (e, 0)],
        neck=[(0, 0), (.4, 13), (.88, -34), (1.6, -28), (1.98, 14), (2.2, -3), (e, 0)],
        head=[(0, 0), (.4, 10), (.9, -24), (1.6, -18), (1.98, 10), (2.2, -2), (e, 0)],
        nyaw=[(0, 0), (.8, 0), (1.0, 17), (1.22, -20), (1.45, 14), (1.68, -8), (1.9, 0), (e, 0)],
        hroll=[(0, 0), (.8, 0), (1.02, -15), (1.25, 16), (1.48, -11), (1.7, 5), (1.9, 0), (e, 0)],
        roll=[(0, 0), (1.0, 4), (1.25, -4), (1.5, 3), (1.8, 0), (e, 0)],
        tail=[(0, 0), (.4, -5), (.95, 52), (1.6, 46), (2.0, -8), (2.2, 6), (e, 0)],
        sway=[(0, 0), (.4, 26), (1.0, -44), (1.45, 44), (1.95, -14), (e, 0)])
    mouth = [(0, 5), (.4, 3), (.62, 14), (.85, 52), (1.1, 57), (1.55, 52), (1.82, 20), (1.96, 1), (2.1, 14), (e, 5)]
    feet = {"front.L": Steps(rig, "front.L", [(.42, .68, .07, -.02, 0), (1.98, 2.22, 0, 0, 0)], lift=.11),
            "front.R": Steps(rig, "front.R", [(.52, .78, -.07, -.02, 0), (2.08, 2.34, 0, 0, 0)], lift=.11)}
    return drago(rig, cfg, name, e, ch, feet, mouth, tremble=[(.8, 1.75, 2.4, 13)],
                 onde=[frustata(rig.sk, e, 1.94, 6.0, hz=3.0, decay=5.0, verso=0, delay=.03)])


def hit(rig, cfg):
    """Colpo subito: la testa scatta di lato ringhiando, l'urto corre lungo il corpo fino alla coda, un passo per riprendersi."""
    e = .95
    ch = Channels(
        y=[(0, 0), (.10, .075), (.24, .10), (.55, .02), (e, 0)], x=[(0, 0), (.13, .04), (.26, .055), (.6, -.008), (e, 0)],
        z=[(0, 0), (.09, .0), (.25, -.065), (.55, .0), (e, 0)], roll=[(0, 0), (.12, 6), (.26, 4), (.56, -2), (e, 0)],
        bend=[(0, 0), (.13, 13), (.28, 9), (.6, -4), (e, 0)], spine=[(0, 0), (.11, -5), (.28, 5), (.6, -1), (e, 0)],
        nyaw=[(0, 0), (.11, 36), (.24, 26), (.56, -9), (e, 0)], neck=[(0, 0), (.11, -22), (.28, 10), (.6, -2), (e, 0)],
        head=[(0, 0), (.11, -16), (.28, 3), (.6, -2), (e, 0)], hyaw=[(0, 0), (.11, 12), (.3, -5), (.6, 0), (e, 0)],
        hroll=[(0, 0), (.12, 27), (.28, -11), (.56, 4), (e, 0)],
        tail=[(0, 0), (.14, 18), (.34, -5), (.66, 3), (e, 0)], sway=[(0, 0), (.16, -62), (.40, 34), (.7, -10), (e, 0)])
    feet = {"front.L": Steps(rig, "front.L", [(.07, .26, .06, .06, 0), (.60, .82, 0, 0, 0)], lift=.09),
            "front.R": Steps(rig, "front.R", [(.24, .44, .03, .05, 0), (.70, .92, 0, 0, 0)], lift=.09),
            "hind.L": Steps(rig, "hind.L", [(.14, .34, .05, .05, 0), (.64, .88, 0, 0, 0)])}
    return drago(rig, cfg, "Hit", e, ch, feet, [(0, 5), (.09, 38), (.24, 18), (.40, 3), (.55, 10), (e, 5)],
                 onde=[frustata(rig.sk, e, 0.0, 7.0, hz=2.8, decay=4.0)])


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
        nyaw=[(0, 0), (.45, 26), (1.0, -22), (1.8, 10), (2.4, 20), (e, 20)], hroll=[(0, 0), (.45, 18), (1.0, -16), (1.9, 6), (2.4, 14), (2.8, 17), (e, 17)],
        tail=[(0, 0), (.45, 13), (1.3, 10), (2.2, tl), (2.4, tl + 2), (2.6, tl), (e, tl)],
        sway=[(0, 0), (.45, 26), (1.1, -26), (2.1, 30), (2.8, 42), (e, 42)])
    mouth = [(0, 5), (.4, 42), (.9, 14), (1.4, 32), (2.05, 16), (2.14, 0), (2.3, 9), (2.75, 18), (3.2, 4), (e, 5)]
    feet = {"front.L": Steps(rig, "front.L", [(.25, .52, .04, .02, 0), (1.25, 1.62, .07, -.08, 0)], lift=.05),
            "front.R": Steps(rig, "front.R", [(.66, .94, -.02, -.04, 0), (1.45, 1.82, -.07, -.10, 0)], lift=.05),
            "hind.L": Steps(rig, "hind.L", [(.46, .74, .03, 0, 0), (1.55, 1.88, .07, -.03, 0)], lift=.04),
            "hind.R": Steps(rig, "hind.R", [(1.65, 1.98, -.07, .02, 0)], lift=.04)}
    clip = drago(rig, cfg, "Yield", e, ch, feet, mouth, piega=.5,
                 onde=[frustata(rig.sk, e, 2.0, 5.0, hz=2.4, decay=3.5, verso=0)])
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
        if clip.name == "Hit":  # il primo fotogramma e' la posa neutra: il colpo si somma da li'
            neutral_start(clip)
    return out
