"""Zona "granai e mulino" del borgo delle Hollow Plains (tavole hollow-plains-estensione 1, 3 e 5), in Blender,
zero crediti (D-055): granai tondi su pali con scala e passerella, mulino col tetto di paglia e ballatoio,
forno sotto la tettoia, casa col solaio marcio e l'asse che cede.
Uso: python hollow_plains_granai.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py (lette, non modificate), atlante di hp_house_kit: nessuna texture nuova.
X = larghezza, Z in alto, -Y davanti. Le scale sono in src/levels/kit/kit_extras.json. Misure in granary_stats.json.

Interni a misura di Wren (1,70 m): porta del granaio 1,2 x 1,95 m, pavimento tondo di 3,9 m; solaio della casa a
2,35 m, con 2,2 m liberi sotto."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

THATCH = K["THATCH"]
LIME = (1.12, 1.20, 1.34)        # intonaco a calce delle tavole
LIME_IN = (.52, .45, .37)
DECK = 2.2                       # piano comune di granai e passerella
DECK_HALF = 2.75
PORCH = -3.35                    # bordo davanti del piano


# ---------- collisioni: scatole anche ruotate, come otto punti
def box(c, size, yaw=0.0):
    """Otto vertici di una scatola di centro `c`, misure `size`, ruotata di `yaw` radianti."""
    m = Matrix.Rotation(yaw, 3, 'Z')
    c = Vector(c)
    return [tuple(c + m @ Vector((x * size[0] / 2, y * size[1] / 2, z * size[2] / 2)))
            for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]


def aabb(a, b):
    return box([(p + q) / 2 for p, q in zip(a, b)], [abs(q - p) for p, q in zip(a, b)])


# ---------- pezzi comuni
def ring_wall(mb, R, radius, thick, z0, z1, gap=0.0, gap_h=0.0, tint=LIME, segments=40):
    """Muro tondo intonacato; `gap` = larghezza dell'apertura ad arco davanti (-Y), alta `gap_h` sopra z0."""
    n = (segments, 24, 14)[LOD]
    rows = (7, 4, 2)[LOD]
    half = math.asin(min(.95, gap / 2 / radius)) if gap else 0.0
    start, stop = -math.pi / 2 + half, 3 * math.pi / 2 - half
    angles = [start + (stop - start) * i / n for i in range(n + 1)]

    def shell(r, color, inward, a_list, lo, hi):
        vs, us, cs, fs = [], [], [], []
        for j in range(rows + 1):
            t = j / rows
            for i, a in enumerate(a_list):
                z = lo(a) + (hi - lo(a)) * t
                bulge = .025 * math.sin(a * 5 + z * 2.1) + .02 * math.sin(a * 11 - z * 3.3)
                vs.append(((r + bulge) * math.cos(a), (r + bulge) * math.sin(a), z))
                us.append(uv(PLASTER, abs((a * r / 2.6) % 2 - 1), .08 + .84 * (z - z0) / max(.1, z1 - z0)))
                shade = .80 + .20 * min(1, (z - z0) / .5) + .03 * math.sin(a * 7 + z * 4)
                cs.append(tuple(c * shade for c in color))
        m = len(a_list)
        for j in range(rows):
            for i in range(m - 1):
                f = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)
                fs.append(f[::-1] if inward else f)
        mb.add(vs, fs, us, cs)

    base = lambda a: z0
    shell(radius, tint, False, angles, base, z1)
    shell(radius - thick, LIME_IN, True, angles, base, z1)
    if not gap:
        return
    # architrave sopra l'apertura, spalle e arco di conci
    over = [-math.pi / 2 - half + 2 * half * i / 8 for i in range(9)]

    def arch(a):
        u = (a + math.pi / 2) / half
        return z0 + gap_h - .42 * u * u

    shell(radius, tint, False, over, arch, z1)
    shell(radius - thick, LIME_IN, True, over, arch, z1)
    for side in (-1, 1):
        a = -math.pi / 2 + side * half
        for k in range(4):
            stone(mb, R, ((radius - thick / 2) * math.cos(a), (radius - thick / 2) * math.sin(a), z0 + .2 + k * .38),
                  (thick + .12, .26, .37), tint=WARM, yaw=a, ground=None, n=(5, 3, 2))
    for i in range(9):
        a = over[i]
        stone(mb, R, ((radius - thick / 2) * math.cos(a), (radius - thick / 2) * math.sin(a), arch(a) + .06),
              (thick + .14, 2 * half * radius / 8, .20), tint=WARM, yaw=a, ground=None, n=(4, 3, 2))


def thatch_cone(mb, R, eave_r, eave_z, apex_z, tiers=3, center=(0, 0)):
    """Tetto conico di paglia a strati, con le frange pendenti, il sottotetto e il pinnacolo."""
    n = (36, 20, 12)[LOD]
    cx, cy = center
    rise = apex_z - eave_z

    def radius_at(t):                    # t = 0 gronda, 1 punta: falda appena convessa
        return eave_r * ((1 - t) ** .86) + .06 * t

    def surface(t0, t1, lift, region, color, inward=False):
        vs, us, cs = [], [], []
        for t in (t0, (t0 + t1) / 2, t1):
            r = radius_at(t) + lift * (t1 - t) / (t1 - t0)
            for i in range(n + 1):
                a = 2 * math.pi * i / n
                wob = .05 * math.sin(a * 9 + t * 17) * (1 - t)
                vs.append((cx + (r + wob) * math.cos(a), cy + (r + wob) * math.sin(a), eave_z + rise * t))
                us.append(uv(region, abs((i / n * 6) % 2 - 1), .06 + .9 * (t - t0) / (t1 - t0)))
                shade = .80 + .22 * (t - t0) / (t1 - t0)
                cs.append(tuple(c * shade for c in color))
        fs = []
        for j in range(2):
            for i in range(n):
                k = j * (n + 1) + i
                f = (k, k + 1, k + n + 2, k + n + 1)
                fs.append(f[::-1] if inward else f)
        mb.add(vs, fs, us, cs)

    for i in range(tiers):
        surface(i / tiers, (i + 1) / tiers, .13, THATCH, (1.04, 1.0, .92))
    surface(0, 1 / tiers, -.14, K["WOODS"][2], (.55, .46, .38), inward=True)
    for i in range(tiers):                               # frange di steli al bordo di ogni strato
        t = i / tiers
        r = radius_at(t) + .12
        for _ in range(int(r * (150, 46, 14)[LOD])):
            a = R.uniform(0, 2 * math.pi)
            w = R.uniform(.014, .028) * (1, 2.4, 5)[LOD]
            drop = R.uniform(.12, .32)
            out = Vector((math.cos(a), math.sin(a), 0))
            side = Vector((-out.y, out.x, 0)) * w
            top = Vector((cx, cy, eave_z + rise * t + .10)) + out * (r - .06)
            tip = Vector((cx, cy, eave_z + rise * t - drop * .55)) + out * (r + drop * .45)
            strip = (THATCH[0] + R.uniform(0, .4) * THATCH[2], THATCH[1] + .05 * THATCH[3], THATCH[2] * .03,
                     THATCH[3] * .5)
            mb.add([top - side, top + side, tip], [(0, 1, 2)],
                   [uv(strip, 0, .3), uv(strip, 1, .3), uv(strip, .5, .9)], [(.86, .82, .72)] * 3, mat=1)
    lathe(mb, (cx, cy, apex_z - .28), [(.24, 0), (.30, .14), (.14, .30), (.10, .46), (.17, .56), (.06, .68),
                                       (.001, .72)], THATCH, (.92, .84, .66), seg=(12, 8, 5))


def sack(mb, R, x, y, z, s=1.0):
    """Sacco di grano legato in cima."""
    lathe(mb, (x, y, z), [(.001, 0), (.20 * s, .03 * s), (.27 * s, .18 * s), (.24 * s, .36 * s),
                          (.13 * s, .48 * s), (.06 * s, .52 * s), (.11 * s, .60 * s), (.001, .60 * s)],
          K["CLOTH"], (R.uniform(.78, .92), R.uniform(.62, .72), .44), seg=(12, 8, 5))


def plank_floor(mb, R, x0, x1, y0, y1, z, width=.26, skip=()):
    """Tavolato di assi lungo X... ogni asse corre lungo Y; `skip` salta le asse mancanti."""
    count = max(1, round((x1 - x0) / width))
    w = (x1 - x0) / count
    r = random.Random(R.random())
    for i in range(count):
        if i in skip:
            continue
        plank(mb, r, (x0 + w * (i + .5), (y0 + y1) / 2 + r.uniform(-.04, .04), z - .045 + r.uniform(-.008, .008)),
              (w * .96, (y1 - y0) * r.uniform(.985, 1.02), .09), long=1)


def rail(mb, R, a, b, posts=True):
    """Parapetto di rami fra due punti del piano."""
    a, b = Vector(a), Vector(b)
    r = random.Random(R.random())
    steps = max(1, int((b - a).length / 1.0 + .5))
    for i in range(steps + 1):
        p = a.lerp(b, i / steps)
        if posts:
            log(mb, r, p + Vector((0, 0, -.1)), p + Vector((0, 0, 1.0)), .06, .05, wob=.14)
    log(mb, r, a + Vector((0, 0, .92)), b + Vector((0, 0, .92)), .045, .038, wob=.2)
    log(mb, r, a + Vector((0, 0, .48)), b + Vector((0, 0, .48)), .030, .026, wob=.24)


def ladder(mb, R, foot, head, width=.62):
    """Scala a pioli dai piedi alla cima (le stesse quote di kit_extras.json)."""
    foot, head = Vector(foot), Vector(head)
    run = head - foot
    side = Vector((-run.y, run.x, 0)).normalized() * width / 2
    r = random.Random(R.random())
    for s in (-1, 1):
        log(mb, r, foot + side * s - run.normalized() * .15, head + side * s + run.normalized() * .55, .055, .048,
            wob=.10)
    rungs = max(3, int(run.length / .29))
    for i in range(rungs):
        p = foot.lerp(head, (i + .6) / rungs)
        log(mb, r, p - side * 1.12, p + side * 1.12, .034, .032, wob=.12, seg=2)


def tufts_round(mb, R, radius, count, h=(.18, .5)):
    for i in range(count):
        a = 2 * math.pi * i / count + R.uniform(-.2, .2)
        d = radius * R.uniform(.9, 1.15)
        grass_clump(mb, R, d * math.cos(a), d * math.sin(a), 14, R.uniform(*h), spread=.12, ears=i % 3 == 0)


# ---------- 1. granaio tondo su pali (tavole 3 e 5)
def granary(mb, R, radius, open_door):
    d = DECK_HALF
    r = random.Random(R.random())
    for x in (-d + .35, 0, d - .35):                       # pali su piedi di pietra, saette e travi
        for y in (PORCH + .35, 0, d - .35):
            stone(mb, R, (x, y, .08), (.56, .56, .26), ground=None, n=(5, 3, 2))
            log(mb, r, (x, y, -.25), (x, y, DECK - .2), .15, .13, wob=.10)
    for y in (PORCH + .35, 0, d - .35):
        log(mb, r, (-d + .05, y, DECK - .22), (d - .05, y, DECK - .22), .12, .11, wob=.08)
        for x, s in ((-d + .35, 1), (d - .35, -1)):
            log(mb, r, (x, y, .9), (x + s * .85, y, DECK - .28), .07, .06, wob=.12)
    for x in (-d + .35, d - .35):
        log(mb, r, (x, PORCH + .35, .35), (x, -.05, DECK - .35), .06, .055, wob=.14)
        log(mb, r, (x, d - .35, .35), (x, .05, DECK - .35), .06, .055, wob=.14)
    plank_floor(mb, R, -d, d, PORCH, d, DECK)
    wall_top = DECK + 2.35
    ring_wall(mb, R, radius, .20, DECK, wall_top, gap=1.2 if open_door else 0.0, gap_h=1.98)
    for i in range((34, 20, 12)[LOD]):                     # corso di pietre al piede del tamburo
        a = 2 * math.pi * i / (34, 20, 12)[LOD]
        if open_door and abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < .68 / radius + .05:
            continue
        stone(mb, R, ((radius + .02) * math.cos(a), (radius + .02) * math.sin(a), DECK + .12),
              (.18, 2 * math.pi * radius / (34, 20, 12)[LOD] * 1.02, .26), tint=WHITE, yaw=a, ground=None,
              n=(4, 3, 2))
    thatch_cone(mb, R, radius + .72, wall_top - .28, wall_top + radius * 1.22)
    for i in range(12):                                     # travetti sotto la gronda
        a = 2 * math.pi * i / 12
        log(mb, r, ((radius - .1) * math.cos(a), (radius - .1) * math.sin(a), wall_top - .05),
            ((radius + .6) * math.cos(a), (radius + .6) * math.sin(a), wall_top - .30), .055, .05, ends=(0, 1))
    # anta tonda di assi: aperta contro il muro, o chiusa sul suo vano
    if open_door:
        hinge_a = -math.pi / 2 - math.asin(.6 / radius) - .03
        yaw = hinge_a - math.pi / 2
        base = Vector(((radius + .10) * math.cos(hinge_a), (radius + .10) * math.sin(hinge_a), DECK))
        along = Vector((math.cos(yaw), math.sin(yaw), 0))
    else:
        base = Vector((-.55, -radius - .06, DECK + .35))
        along = Vector((1, 0, 0))
        yaw = 0.0
    wide = 1.1 if open_door else 1.1
    for i in range(6):
        u = (i + .5) / 6
        h = (1.80 if open_door else 1.35) - 1.6 * (u - .5) ** 2
        p = base + along * (u * wide)
        plank(mb, r, (p.x, p.y, p.z + h / 2 + .03), (wide / 6 * .98, .07, h), Matrix.Rotation(yaw, 4, 'Z'), long=2)
    normal = Vector((-along.y, along.x, 0))
    for z in (.40, 1.05):
        p = base + along * (wide / 2) - normal * .05
        plank(mb, r, (p.x, p.y, p.z + z), (wide * .92, .035, .09), Matrix.Rotation(yaw, 4, 'Z'))
    # scorte: sacchi in fondo al granaio aperto, ai piedi e sul piano
    if open_door:
        for i in range(9):
            a = math.radians(35 + i * 13.5)
            sack(mb, R, (radius - .52) * math.cos(a), (radius - .52) * math.sin(a), DECK, R.uniform(.85, 1.05))
    sack(mb, R, d - .45, PORCH + .55, DECK, .9)
    sack(mb, R, -.9, -.6 - d * .1, -.02, 1.1) if LOD < 2 else None
    for x, y, w in ((-1.3, -2.0, .9), (1.6, 1.0, -.4)):
        plank(mb, r, (x, y, .06), (1.6, .22, .07), Matrix.Rotation(w, 4, 'Z'))
    # parapetti: aperti davanti per la scala e ai fianchi del ballatoio per la passerella
    z = DECK
    rail(mb, R, (-d + .06, PORCH + .06, z), (-.62, PORCH + .06, z))
    rail(mb, R, (.62, PORCH + .06, z), (d - .06, PORCH + .06, z))
    rail(mb, R, (-d + .06, -1.85, z), (-d + .06, d - .06, z))
    rail(mb, R, (d - .06, -1.85, z), (d - .06, d - .06, z))
    rail(mb, R, (-d + .06, d - .06, z), (d - .06, d - .06, z))
    ladder(mb, R, (0, PORCH - 1.05, -.10), (0, PORCH - .04, DECK + .22))
    tufts_round(mb, R, d + .2, 26)


def granary_boxes(radius, open_door):
    d = DECK_HALF
    out = [aabb((-d, PORCH, DECK - .18), (d, d, DECK))]
    for x in (-d + .35, 0, d - .35):
        for y in (PORCH + .35, 0, d - .35):
            out.append(box((x, y, DECK / 2 - .1), (.30, .30, DECK - .2)))
    n = 24
    half = math.asin(.62 / radius) if open_door else -1
    for i in range(n):
        a = 2 * math.pi * (i + .5) / n
        if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < half + math.pi / n * .5:
            continue
        out.append(box(((radius - .10) * math.cos(a), (radius - .10) * math.sin(a), DECK + 1.2),
                       (.22, 2 * math.pi * radius / n * 1.04, 2.4), a))
    out.append(aabb((-radius * .7, -radius * .7, DECK + 2.45), (radius * .7, radius * .7, DECK + 2.6)))
    for a, b in (((-d, PORCH), (-.62, PORCH + .12)), ((.62, PORCH), (d, PORCH + .12)),
                 ((-d, -1.85), (-d + .12, d)), ((d - .12, -1.85), (d, d)), ((-d, d - .12), (d, d))):
        out.append(aabb((a[0], a[1], DECK), (b[0], b[1], DECK + .98)))
    return out


# ---------- 2. passerella tra i granai: 4 m lungo X, stesso piano
def granary_walk(mb, R):
    r = random.Random(R.random())
    for i in range(15):
        x = -2.0 + 4.0 / 15 * (i + .5)
        plank(mb, r, (x, r.uniform(-.03, .03), DECK - .045 + r.uniform(-.012, .012)), (4.0 / 15 * .9, 1.3, .08),
              Matrix.Rotation(r.uniform(-.02, .02), 4, 'Z'), long=1)
    for y in (-.52, .52):
        log(mb, r, (-2.05, y, DECK - .16), (2.05, y, DECK - .16), .09, .085, wob=.08)
    for y in (-.5, .5):
        log(mb, r, (0, y, -.25), (0, y, DECK - .2), .12, .10, wob=.14)
        stone(mb, R, (0, y, .06), (.42, .42, .22), ground=None, n=(4, 3, 2))
    log(mb, r, (0, -.5, .5), (0, .5, 1.6), .055, .05, wob=.14)
    for y in (-.62, .62):
        rail(mb, R, (-1.95, y, DECK), (1.95, y, DECK))
    for x in (-.25, .2):
        grass_clump(mb, R, x, .6 if x > 0 else -.6, 14, .4, spread=.1)


WALK_BOXES = [aabb((-2.05, -.65, DECK - .18), (2.05, .65, DECK)),
              aabb((-2.0, -.68, DECK), (2.0, -.58, DECK + .98)), aabb((-2.0, .58, DECK), (2.0, .68, DECK + .98))]

# ---------- 3. mulino di paglia col ballatoio (tavole 3 e 5)
MILL_R0, MILL_R1, MILL_H, GALLERY, GALLERY_R, HUB_Z, HUB_Y = 2.45, 1.85, 6.5, 4.0, 3.0, 6.0, -3.25


def mill_radius(z):
    return MILL_R0 + (MILL_R1 - MILL_R0) * z / MILL_H


def windmill(mb, R):
    r = random.Random(R.random())
    n = (40, 24, 14)[LOD]
    lathe(mb, (0, 0, 0), [(mill_radius(z) * (1.0 + .012 * (i % 2)), z) for i, z in
                          enumerate((-.3, .5, 1.2, 2.2, 3.2, 4.2, 5.2, MILL_H))], PLASTER, LIME, seg=(40, 24, 14))
    for course in range(4):                                  # zoccolo di pietra
        z = .12 + course * .29
        count = (30, 18, 10)[LOD]
        for i in range(count):
            a = 2 * math.pi * (i + .5 * (course % 2)) / count
            if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < .30:
                continue
            stone(mb, R, ((mill_radius(z) - .02) * math.cos(a), (mill_radius(z) - .02) * math.sin(a), z),
                  (.20, 2 * math.pi * mill_radius(z) / count * 1.02, .29), yaw=a, ground=None, n=(4, 3, 2))
    # porta ad arco davanti, chiusa, con la soglia
    face = -mill_radius(.9)
    for i in range(6):
        x = -.55 + 1.1 * (i + .5) / 6
        h = 2.05 - 1.3 * (x * x)
        plank(mb, r, (x, face - .03 + .10 * x * x, h / 2), (.18, .10, h), long=2)
    for z in (.45, 1.35):
        plank(mb, r, (0, face - .10, z), (1.0, .04, .10))
    for i in range(13):
        a = math.pi * i / 12
        stone(mb, R, (.68 * math.cos(a), face - .02 + .05 * abs(math.cos(a)), 1.55 + .62 * math.sin(a)),
              (.24, .26, .20), tint=WARM, tilt=-a, ground=None, n=(4, 3, 2))
    for x in (-.68, .68):
        for k in range(4):
            stone(mb, R, (x, face + .04, .2 + k * .36), (.26, .28, .35), tint=WARM, ground=None, n=(4, 3, 2))
    stone(mb, R, (0, face - .42, .05), (1.5, .62, .16), ground=None)
    # finestre sopra il ballatoio
    for a in (math.radians(-35), math.radians(150)):
        rr = mill_radius(5.0)
        c = Vector((rr * math.cos(a), rr * math.sin(a), 5.0))
        rot = Matrix.Rotation(a + math.pi / 2, 4, 'Z')
        K["quad"](mb, [tuple(c + rot @ Vector(p)) for p in
                       ((-.26, -.04, -.32), (.26, -.04, -.32), (.26, -.04, .32), (-.26, -.04, .32))], K["DARK"], .9)
        for dx, dz, sx, sz in ((0, .37, .68, .12), (0, -.37, .68, .12), (-.31, 0, .10, .68), (.31, 0, .10, .68)):
            p = c + rot @ Vector((dx, -.06, dz))
            plank(mb, r, tuple(p), (sx, .09, sz), rot)
    # ballatoio di assi a spicchi, mensole e parapetto
    spans = 16
    for i in range(spans):
        a0, a1 = 2 * math.pi * i / spans, 2 * math.pi * (i + 1) / spans
        inner = mill_radius(GALLERY) - .05
        top = [Vector((rad * math.cos(a), rad * math.sin(a), GALLERY)) for rad, a in
               ((inner, a0), (GALLERY_R, a0), (GALLERY_R, a1), (inner, a1))]
        low = [p - Vector((0, 0, .10)) for p in top]
        K["quad"](mb, [tuple(p) for p in top], K["WOODS"][i % 8], r.uniform(.84, 1.0),
                  [(.05, .1), (.9, .1), (.9, .8), (.05, .8)])
        K["quad"](mb, [tuple(p) for p in low[::-1]], K["WOODS"][(i + 3) % 8], .55)
        K["quad"](mb, [tuple(p) for p in (low[1], low[2], top[2], top[1])], K["WOODS"][(i + 5) % 8], .75)
        am = (a0 + a1) / 2
        if i % 2 == 0:
            log(mb, r, (mill_radius(3.0) * math.cos(am) * .98, mill_radius(3.0) * math.sin(am) * .98, 3.0),
                (GALLERY_R * .93 * math.cos(am), GALLERY_R * .93 * math.sin(am), GALLERY - .12), .085, .07, wob=.10)
        if i != 7 and i != 8:                                 # varco per la scala, a sinistra
            pts = [((GALLERY_R - .08) * math.cos(a), (GALLERY_R - .08) * math.sin(a), GALLERY) for a in (a0, a1)]
            rail(mb, R, pts[0], pts[1])
    ladder(mb, R, (-4.45, 0, -.10), (-GALLERY_R - .02, 0, GALLERY + .24))
    # cordolo, cappello di paglia e mozzo
    for i in range(n):
        a = 2 * math.pi * i / n
        stone(mb, R, ((MILL_R1 + .02) * math.cos(a), (MILL_R1 + .02) * math.sin(a), MILL_H - .08),
              (.20, 2 * math.pi * MILL_R1 / n * 1.03, .20), tint=WARM, yaw=a, ground=None, n=(3, 2, 2))
    thatch_cone(mb, R, MILL_R1 + .55, MILL_H - .18, MILL_H + 2.35)
    log(mb, r, (0, -1.2, HUB_Z), (0, HUB_Y + .05, HUB_Z), .20, .17, wob=.08)
    for i in range(22):                                       # erba, sacchi e una botte al piede
        a = 2 * math.pi * i / 22
        grass_clump(mb, R, 2.75 * math.cos(a), 2.75 * math.sin(a), 16, R.uniform(.25, .6), spread=.14) \
            if not (abs(a - 3 * math.pi / 2) < .4) else None
    for x, y in ((1.7, -2.3), (2.15, -1.9), (1.95, -2.1)):
        sack(mb, R, x, y, .34 if y == -2.1 else -.02)


def windmill_boxes():
    out = []
    for i in range(16):
        a = 2 * math.pi * (i + .5) / 16
        for z0, z1 in ((-.3, 3.0), (3.0, MILL_H)):
            rad = mill_radius((z0 + z1) / 2)
            out.append(box(((rad - .2) * math.cos(a), (rad - .2) * math.sin(a), (z0 + z1) / 2),
                           (.40, 2 * math.pi * rad / 16 * 1.04, z1 - z0), a))
        mid = (mill_radius(GALLERY) - .1 + GALLERY_R) / 2
        out.append(box((mid * math.cos(a), mid * math.sin(a), GALLERY - .08),
                       (GALLERY_R - mill_radius(GALLERY) + .2, 2 * math.pi * GALLERY_R / 16 * 1.05, .16), a))
        if i not in (7, 8):
            rr = GALLERY_R - .08
            out.append(box((rr * math.cos(a), rr * math.sin(a), GALLERY + .49),
                           (.12, 2 * math.pi * rr / 16 * 1.02, .98), a))
    return out


def windmill_sails(mb, R):
    """Quattro pale a graticcio con le tele rattoppate; origine nel mozzo, piano XZ."""
    r = random.Random(R.random())
    lathe(mb, (0, 0, -.22), [(.001, 0), (.24, .02), (.26, .22), (.20, .42), (.001, .44)], K["WOODS"][1],
          (.8, .7, .6), seg=(12, 8, 6))
    for k in range(4):
        a = math.radians(38 + 90 * k)
        d = Vector((math.cos(a), 0, math.sin(a)))
        s = Vector((-d.z, 0, d.x))
        y = Vector((0, -.10 - .012 * k, 0))
        log(mb, r, y, d * 3.7 + y, .085, .05, wob=.06)
        for u in (0.0, .42, .84):
            log(mb, r, d * .85 + s * u + y, d * 3.65 + s * u + y, .030, .026, wob=.12)
        count = (10, 7, 4)[LOD]
        for i in range(count):
            t = .85 + 2.8 * i / (count - 1)
            log(mb, r, d * t + y, d * t + s * .86 + y, .024, .022, wob=.14, seg=2)
        quad_pts = [d * .9 + s * .05, d * 3.5 + s * .05, d * 3.5 + s * .80, d * .9 + s * .80]
        pts = [p + y + Vector((0, .02, 0)) for p in quad_pts]
        K["quad"](mb, [tuple(p) for p in pts], K["CLOTH"], (.98, .90, .72))
        K["quad"](mb, [tuple(p + Vector((0, .008, 0))) for p in pts[::-1]], K["CLOTH"], (.80, .72, .58))
        for _ in range(3):                                    # paglia impigliata
            p = d * R.uniform(1, 3.5) + y
            blade(mb, random.Random(R.random()), tuple(p), .22, .02, .9, R.uniform(0, 6.3), 1, .8)


# ---------- 4. forno del pane sotto la tettoia: il riposo
def bread_oven(mb, R):
    r = random.Random(R.random())
    for x in (-2.1, 2.1):
        for y in (-1.5, 1.7):
            log(mb, r, (x, y, -.2), (x * .99, y, 2.55), .12, .10, wob=.14)
            stone(mb, R, (x, y, .05), (.40, .40, .20), ground=None, n=(4, 3, 2))
    for y in (-1.5, 1.7):
        log(mb, r, (-2.35, y, 2.52), (2.35, y, 2.52), .10, .09, wob=.08)
    for x in (-2.1, 2.1):
        log(mb, r, (x, -1.75, 2.62), (x, 1.95, 2.62), .09, .08, wob=.08)
    thatch_cone(mb, R, 3.0, 2.50, 4.35, center=(0, .1))
    # basamento tondo di pietra, cupola a calce, bocca ad arco con la brace
    for course in range(3):
        count = (20, 14, 8)[LOD]
        for i in range(count):
            a = 2 * math.pi * (i + .5 * (course % 2)) / count
            stone(mb, R, (1.12 * math.cos(a), .55 + 1.12 * math.sin(a), .13 + course * .27),
                  (.30, 2 * math.pi * 1.12 / count, .28), yaw=a, ground=None, n=(4, 3, 2))
    lathe(mb, (0, .55, .80), [(1.30, 0), (1.34, .10), (1.20, .14), (1.12, .48), (.88, .84), (.52, 1.08),
                              (.001, 1.18)], PLASTER, LIME)
    mouth = .55 - 1.20
    pts = [(.40 * math.cos(math.pi * i / 10), mouth, .97 + .50 * math.sin(math.pi * i / 10)) for i in range(11)]
    K["quad"](mb, pts, K["DARK"], .5, [(.5 + p[0], p[2] - .9) for p in pts])
    for i in range(11):
        a = math.pi * i / 10
        stone(mb, R, (.50 * math.cos(a), mouth - .03, .97 + .60 * math.sin(a)), (.20, .24, .17),
              tint=(1.0, .62, .42), tilt=-a, ground=None, n=(4, 3, 2))
    stone(mb, R, (0, mouth - .14, .90), (1.25, .42, .15), tint=WARM, ground=None)
    for i in range(14):
        x = R.uniform(-.30, .30)
        rock(mb, random.Random(R.random()), (x, mouth - .03 - R.random() * .05, 1.0), (.09, .07, .07),
             R.choice(((1.4, .45, .10), (1.3, .70, .15), (.30, .18, .14))), sq=3, chips=3, ground=None, n=(3, 2, 2))
    lathe(mb, (0, .95, 1.90), [(.20, 0), (.17, .35), (.22, .40), (.001, .46)], PLASTER, (.66, .50, .38),
          seg=(10, 8, 5))
    # panca, tavolo con le pagnotte, pala e legna
    plank(mb, r, (-1.75, -.1, .46), (.34, 1.7, .09), long=1)
    for y in (-.75, .55):
        plank(mb, r, (-1.75, y, .22), (.28, .09, .44), long=2)
    plank(mb, r, (1.75, -.35, .80), (.55, 1.25, .08), long=1)
    for y in (-.85, .15):
        plank(mb, r, (1.75, y, .39), (.45, .09, .78), long=2)
    for i, y in enumerate((-.75, -.35, .05)):
        rock(mb, random.Random(R.random()), (1.75 + .06 * (i % 2), y, .90), (.30, .26, .15), (1.25, .72, .36), sq=2.4,
             chips=0, rough=.02, ground=None, n=(6, 4, 2))
    log(mb, r, (1.25, -.55, .02), (1.05, -.05, 1.75), .028, .026, wob=.06)
    plank(mb, r, (1.30, -.68, .10), (.34, .05, .38), Matrix.Rotation(.35, 4, 'X'))
    for row in range(3):
        for i in range(5 - row):
            x = -.55 + i * .26 + row * .13
            log(mb, r, (x, 1.75, .12 + row * .21), (x, 2.55, .12 + row * .21), .11, .105, wob=.12, seg=3)
    for i in range(14):                                       # lastre del piano
        a = 2 * math.pi * i / 14
        stone(mb, R, (1.9 * math.cos(a) * R.uniform(.4, 1), -.4 + 1.4 * math.sin(a) * R.uniform(.4, 1), -.02),
              (R.uniform(.5, .9), R.uniform(.4, .7), .07), yaw=a, ground=None, n=(4, 3, 2))
    tufts_round(mb, R, 2.55, 20, (.15, .4))


OVEN_BOXES = ([box((x, y, 1.25), (.26, .26, 2.6)) for x in (-2.1, 2.1) for y in (-1.5, 1.7)]
              + [box((0, .55, .7), (2.4, 2.4, 1.4)), box((0, .55, .7), (2.4, 2.4, 1.4), math.pi / 4),
                 aabb((-1.95, -.95, 0), (-1.55, .75, .52)), aabb((1.45, -.98, 0), (2.05, .28, .86)),
                 aabb((-.7, 1.65, 0), (.65, 2.55, .65))])

# ---------- 5. casa col tetto crollato e il solaio marcio (tavole 1 e 5)
LOFT = 2.35
LW, LD = 3.4, 2.7                # mezza larghezza e mezza profondita'
DOOR_X = .9                      # centro della porta


def courses(mb, R, a, b, height, thick=.34, gap=None):
    """Muro di conci intonacati a tratti fra due punti; `height(u)` e' il profilo rotto, `gap` = (u0, u1, alto)."""
    a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
    length = (b - a).length
    yaw = math.atan2((b - a).y, (b - a).x)
    z, course = -.08, 0
    while z < 3.4:
        x = -.25 * (course % 2)
        h = R.uniform(.26, .34)
        while x < length:
            w = min(R.uniform(.40, .75), length - x)
            x0, x = max(0, x), x + w
            u = (x0 + x) / 2 / length
            if x - x0 < .14 or z + h * .5 > height(u):
                continue
            if gap and gap[0] * length - .1 < (x0 + x) / 2 < gap[1] * length + .1 and z + h / 2 < gap[2]:
                continue
            c = a.lerp(b, u)
            stone(mb, R, (c.x, c.y, z + h / 2), ((x - x0) * 1.02, thick * R.uniform(.92, 1.06), h * 1.04),
                  tint=R.choice((LIME, LIME, LIME, WARM, CHALK)), yaw=yaw + R.uniform(-.03, .03), ground=None,
                  n=(4, 3, 2))
        z += h * .97
        course += 1


def loft_ruin(mb, R):
    r = random.Random(R.random())
    courses(mb, R, (-LW, LD), (LW, LD), lambda u: 3.35 if u < .72 else 3.35 - (u - .72) * 6)
    courses(mb, R, (-LW, -LD), (-LW, LD), lambda u: 2.0 + 1.3 * u)
    courses(mb, R, (LW, -LD), (LW, LD), lambda u: .9 + 1.0 * u + .35 * math.sin(u * 17))
    door = ((DOOR_X - .7 + LW) / (2 * LW), (DOOR_X + .7 + LW) / (2 * LW), 2.2)
    courses(mb, R, (-LW, -LD), (LW, -LD), lambda u: 2.55 if u < .66 else max(.5, 2.55 - (u - .66) * 7), gap=door)
    log(mb, r, (DOOR_X - .85, -LD, 2.27), (DOOR_X + .85, -LD, 2.27), .12, .11, wob=.08)
    for x in (DOOR_X - .72, DOOR_X + .72):
        log(mb, r, (x, -LD - .02, 0), (x, -LD - .02, 2.25), .09, .08, wob=.08)
    # solaio sulla meta' sinistra (x da -3.25 a -.2): travi e assi, con due assi mancanti (li' stanno quelle marce)
    for y in (-LD + .25, -.55, .75, LD - .25):
        log(mb, r, (-LW, y, LOFT - .18), (.05, y, LOFT - .18), .10, .09, wob=.08)
    for x in (.0,):
        for y in (-1.45, 1.55):
            log(mb, r, (x, y, -.1), (x, y, LOFT - .25), .13, .11, wob=.12)
    plank_floor(mb, R, -LW + .15, -.1, -LD + .2, LD - .2, LOFT, width=.30, skip=(3, 4, 5))
    for y0, y1 in ((-LD + .2, -.45), (.65, LD - .2)):          # le due asse ai lati del buco
        plank_floor(mb, R, -2.31, -1.40, y0, y1, LOFT, width=.30)
    ladder(mb, R, (.95, -1.3, -.05), (-.02, -1.3, LOFT + .22))
    # capriate e mezzo tetto di paglia rimasto sul fondo a sinistra
    ridge = 4.65
    for x in (-LW, -1.7, 0.0, 1.7, LW):
        broken = x > .5
        log(mb, r, (x, LD + .35, 2.95), (x, 0, ridge - (R.uniform(.1, .5) if broken else 0)), .10, .085, wob=.14)
        if x < -.5:
            log(mb, r, (x, -LD - .2, 2.55), (x, 0, ridge), .095, .08, wob=.14)
        elif x < .5:
            log(mb, r, (x, -1.6, 3.2), (x, 0, ridge - .05), .09, .06, wob=.2)
    log(mb, r, (-LW - .3, 0, ridge), (.5, 0, ridge - .08), .11, .09, wob=.14)
    for t, x1 in ((.12, 1.9), (.36, .9), (.6, .2), (.84, -.4)):
        y, z = LD + .35 - t * (LD + .35), 2.95 + t * (ridge - 2.95)
        log(mb, r, (-LW - .25, y, z), (x1, y, z - R.uniform(0, .12)), .05, .045, wob=.2)

    def thatch(side, x0, x1, t0, t1, jag):
        nx, nt = (14, 8, 4)[LOD], (6, 4, 2)[LOD]
        vs, us, cs, fs = [], [], [], []
        y_eave, z_eave = (LD + .6, 2.82) if side > 0 else (-LD - .45, 2.42)
        for j in range(nt + 1):
            t = t0 + (t1 - t0) * j / nt
            for i in range(nx + 1):
                x = x0 + (x1 - x0) * i / nx
                ragged = jag * random.Random(int(i * 37 + j)).uniform(0, 1) if j == nt or i == nx else 0
                vs.append((x - (ragged * 1.2 if i == nx else 0), side * abs(y_eave) * (1 - t),
                           z_eave + (ridge + .14 - z_eave) * t - ragged * .5 + .05 * math.sin(x * 5)))
                us.append(uv(THATCH, abs((x / 1.8) % 2 - 1), .06 + .9 * j / nt))
                cs.append(tuple(c * (.82 + .2 * j / nt) for c in (1.02, .97, .86)))
        m = nx + 1
        for j in range(nt):
            for i in range(nx):
                k = j * m + i
                f = (k, k + 1, k + m + 1, k + m)
                fs.append(f if side < 0 else f[::-1])
        mb.add(vs, fs, us, cs)
        mb.add([(v[0], v[1], v[2] - .14) for v in vs], [f[::-1] for f in fs], us,
               [tuple(c * .55 for c in col) for col in cs])
        for _ in range((420, 140, 40)[LOD]):
            x = R.uniform(x0, x1)
            w = R.uniform(.015, .03) * (1, 2.4, 5)[LOD]
            y = side * abs(y_eave) * (1 - t0)
            z = z_eave + (ridge + .14 - z_eave) * t0
            mb.add([(x - w, y, z + .02), (x + w, y, z + .02), (x, y + side * .12, z - R.uniform(.1, .3))], [(0, 1, 2)],
                   [uv(THATCH, .1, .1), uv(THATCH, .2, .1), uv(THATCH, .15, .4)], [(.86, .80, .68)] * 3, mat=1)

    thatch(1, -LW - .35, .7, 0.0, 1.0, .55)
    thatch(-1, -LW - .35, -1.55, 0.0, .72, .7)
    # scorte sul solaio, travi cadute e macerie a destra
    for x, y in ((-2.85, 1.9), (-2.4, 2.1), (-2.9, 1.35)):
        sack(mb, R, x, y, LOFT)
    for x, y, a, tilt in ((2.0, .9, .5, .32), (2.4, -.6, -.7, .10), (1.6, 1.7, 2.6, .55)):
        d = Vector((math.cos(a), math.sin(a), 0)) * 1.1
        log(mb, r, Vector((x, y, .08)) - d, Vector((x, y, .1 + 2.2 * tilt)) + d * .6, .10, .085, wob=.16)
    rubble(mb, R, 26, (1.6, 3.2, -1.2, 2.3))
    rubble(mb, R, 14, (-3.9, 3.9, -3.5, -2.95))
    for _ in range(26):
        x, y = R.uniform(-4.0, 4.0), R.choice((-1, 1)) * R.uniform(2.95, 3.3)
        if abs(x - DOOR_X) > .9:
            grass_clump(mb, R, x, y, 14, R.uniform(.2, .55), spread=.12)


LOFT_BOXES = [
    aabb((-LW, LD - .17, 0), (LW, LD + .17, 2.9)), aabb((-LW - .17, -LD, 0), (-LW + .17, LD, 2.2)),
    aabb((LW - .17, -LD, 0), (LW + .17, LD, 1.0)), aabb((-LW, -LD - .17, 0), (DOOR_X - .7, -LD + .17, 2.3)),
    aabb((DOOR_X + .7, -LD - .17, 0), (LW, -LD + .17, .9)),
    aabb((-.13, -1.58, 0), (.13, -1.32, LOFT - .2)), aabb((-.13, 1.42, 0), (.13, 1.68, LOFT - .2)),
    # solaio: il buco fra x -2.02 e -1.40, y -.45 .65 lo chiudono le asse marce (rotten_board)
    aabb((-LW + .15, -LD + .2, LOFT - .15), (-2.31, LD - .2, LOFT)),
    aabb((-1.40, -LD + .2, LOFT - .15), (-.1, LD - .2, LOFT)),
    aabb((-2.31, -LD + .2, LOFT - .15), (-1.40, -.45, LOFT)),
    aabb((-2.31, .65, LOFT - .15), (-1.40, LD - .2, LOFT)),
]


# ---------- 6. l'asse marcia che cede (la muove src/levels/hollow_plains/rotten_board.gd)
def rotten_board(mb, R):
    r = random.Random(R.random())
    for i, x in enumerate((-.33, -.11, .11, .33)):
        base = len(mb.c)
        plank(mb, r, (x, r.uniform(-.02, .02), -.035 - .012 * (i == 1)), (.19, 1.12 - .1 * (i == 1), .07),
              Matrix.Rotation(r.uniform(-.03, .03), 4, 'Z'), long=1)
        mb.c[base:] = [(c[0] * .62, c[1] * .60, c[2] * .55) for c in mb.c[base:]]
    for _ in range(4):
        blade(mb, random.Random(R.random()), (R.uniform(-.38, .38), R.uniform(-.5, .5), -.06), .10, .012, 1.2,
              R.uniform(0, 6.3), 1, .7)


# nome: (funzione, scatole di collisione, seme)
PIECES = {
    "granary_round_a": (lambda mb, R: granary(mb, R, 2.15, True), granary_boxes(2.15, True), 311),
    "granary_round_b": (lambda mb, R: granary(mb, R, 1.80, False), granary_boxes(1.80, False), 317),
    "granary_walk": (granary_walk, WALK_BOXES, 331),
    "windmill_thatch": (windmill, windmill_boxes(), 337),
    "windmill_thatch_sails": (windmill_sails, None, 347),
    "oven_shelter": (bread_oven, OVEN_BOXES, 349),
    "loft_ruin": (loft_ruin, LOFT_BOXES, 353),
    "rotten_board": (rotten_board, None, 359),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "granary_stats.json")
_old = """        for a, b in boxes:
            k = len(vs)
            vs.extend((x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2]))"""
assert _old in _tail
_tail = _tail.replace(_old, """        for corners in boxes:
            k = len(vs)
            vs.extend(corners)""")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
