"""Strada d'ingresso delle Hollow Plains (tavole concept 132, 118, 120, 123), in Blender, zero crediti (D-055):
casello in rovina con la campana, muri di pietra bianca crollati, pali con funi, lastroni, erba piumata, papaveri, cardi.
Uso: python hollow_plains_entry.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive, atlante condiviso di hp_house_kit ed export sono quelli di hollow_plains_roadside.py (letto, non modificato):
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in entry_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("# nome: (funzione")], "hollow_plains_roadside.py", "exec"), globals())

PLASTER, TERRA, IRON, CLOTH, WOODS = (K[k] for k in ("PLASTER", "TERRA", "IRON", "CLOTH", "WOODS"))
WHITE = (1.10, 1.14, 1.20)     # pietra chiara del concept, piu' bianca dei muri del borgo
CHALK = (1.04, 1.04, 1.06)
WARM = (.93, .80, .62)
STRAW = [K["rect"](320 * k + 64, 3200, 128, 768) for k in range(4)]
BRONZE, COPPER = (.66, .52, .24), (.70, .40, .20)
RUST = (.78, .36, .18)


def stone(mb, R, c, size, tint=None, yaw=0.0, tilt=0.0, n=(7, 4, 2), ground=0.0, sq=6.0):
    """Concio squadrato e consumato."""
    rock(mb, random.Random(R.random()), c, size, tint or R.choice((WHITE, WHITE, CHALK, WARM)), sq=sq, chips=5,
         rough=.055, ground=ground, n=n, period=.7,
         rot=Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y'))


def rope(mb, R, a, b, sag=.0, r=.028, turns=0):
    """Fune a tratti, con la pancia `sag`."""
    a, b = Vector(a), Vector(b)
    steps = (10, 6, 3)[LOD]
    pts = [a.lerp(b, i / steps) - Vector((0, 0, sag * 4 * (i / steps) * (1 - i / steps))) for i in range(steps + 1)]
    for p, q in zip(pts, pts[1:]):
        log(mb, random.Random(R.random()), p, q, r, r, wob=.05, seg=(6, 5, 3)[LOD], ends=(0, 0))


def lashing(mb, R, c, radius, height, coils=4):
    """Giri di corda attorno a un palo verticale."""
    if LOD == 2:
        return
    seg = (10, 6)[LOD]
    for k in range(coils):
        z = c[2] + (k / coils - .5) * height
        ring = [Vector((c[0] + radius * math.cos(6.283 * i / seg), c[1] + radius * math.sin(6.283 * i / seg),
                        z + .012 * math.sin(i))) for i in range(seg + 1)]
        for p, q in zip(ring, ring[1:]):
            log(mb, random.Random(R.random()), p, q, .016, .016, wob=0, seg=4, ends=(0, 0))


def cloth(mb, R, top_a, top_b, drop, tint, flap=.0, ragged=.35):
    """Telo appeso fra due punti, con orlo strappato e pieghe; due facce."""
    a, b = Vector(top_a), Vector(top_b)
    nx, nz = (10, 6, 3)[LOD], (7, 4, 2)[LOD]
    lows = [drop * (1 - ragged * R.random()) for _ in range(nx + 1)]
    vs, cs = [], []
    for j in range(nz + 1):
        t = j / nz
        for i in range(nx + 1):
            u = i / nx
            p = a.lerp(b, u) + Vector((flap * t * t, -.07 * math.sin(u * 9.4) * t - .02, -lows[i] * t))
            vs.append(p)
            shade = .82 + .22 * math.sin(u * 9.4 + 1.2) * t
            cs.append(tuple(min(1, c * shade) for c in tint))
    faces = []
    for j in range(nz):
        for i in range(nx):
            k = j * (nx + 1) + i
            faces.append((k, k + 1, k + nx + 2, k + nx + 1))
    us = [uv(CLOTH, (k % (nx + 1)) / nx, (k // (nx + 1)) / nz) for k in range(len(vs))]
    mb.add(vs, faces, us, cs)
    mb.add([v + Vector((0, .012, 0)) for v in vs], [f[::-1] for f in faces], us, cs)


def lathe(mb, c, profile, region, tint, seg=(24, 14, 8)):
    """Solido di rotazione: profile = [(raggio, z)] dal basso."""
    n = seg[LOD]
    vs, cs = [], []
    for r, z in profile:
        for i in range(n):
            a = 2 * math.pi * i / n
            vs.append(Vector((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + z)))
            t = .78 + .30 * max(0, math.cos(a + 2.2))
            cs.append(tuple(j * t for j in tint))
    faces, us = [], []
    for q in range(len(profile) - 1):
        for i in range(n):
            faces.append((q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i))
            us.append([uv(region, i / n, q / len(profile)), uv(region, (i + 1) / n, q / len(profile)),
                       uv(region, (i + 1) / n, (q + 1) / len(profile)), uv(region, i / n, (q + 1) / len(profile))])
    table = {(k, v): us[k][j] for k, f in enumerate(faces) for j, v in enumerate(f)}
    mb.add(vs, faces, lambda fi, i: table[(fi, i)], cs)


def pillar(mb, R, cx, height, w=1.05, broken=1):
    """Pilastro di conci a corsi alterni, con la cima rotta a scalino verso il lato `broken`."""
    z, course = -.12, 0
    while z < height:
        h = R.uniform(.26, .36)
        rest = height - z
        shrink = 1.0 if rest > .9 else .55 + .45 * rest / .9
        width = w * (1.16 if course == 0 else 1.0) * shrink
        x0 = cx - w / 2 if broken > 0 else cx + w / 2 - width
        split = R.uniform(.38, .62) if course % 2 else R.uniform(.55, .75)
        parts = ((0, split), (split, 1)) if shrink > .75 else ((0, 1),)
        for u0, u1 in parts:
            bw = (u1 - u0) * width
            stone(mb, R, (x0 + u0 * width + bw / 2, R.uniform(-.03, .03), z + h / 2), (bw * 1.03, w * .72, h * 1.05),
                  yaw=R.uniform(-.06, .06))
        z += h * .97
        course += 1
    return z


def grass_clump(mb, R, x, y, n, h, spread=.16, lean=(.25, .75), wind=.6, ears=True, z=-.03):
    """Ciuffo alto di erba piumata dorata, piegata dal vento."""
    global BLADES
    r = random.Random(R.random())
    old, K_blades = BLADES, K["BLADES"]
    K["BLADES"] = BLADES = STRAW
    count = max(3, int(n * (1, .4, .16)[LOD]))
    for i in range(count):
        px, py = x + r.gauss(0, spread), y + r.gauss(0, spread)
        height = h * r.uniform(.55, 1.1)
        az = r.gauss(wind, .9)
        blade(mb, r, (px, py, z), height, .022 * (1, 2.2, 4.2)[LOD], r.uniform(*lean), az, r.choice((1, 3, 3)), .66)
        if ears and LOD < 2 and i % 5 == 0:
            top = Vector((px + math.cos(wind) * height * .45, py + math.sin(wind) * height * .45, z + height * 1.02))
            stalk(mb, Vector((px, py, z)), top, .008 * (1, 2)[LOD], 3)
            ear(mb, top, Vector((math.cos(wind) * .75, math.sin(wind) * .75, .5)).normalized(), .20, .045, 3, LOD == 0)
    K["BLADES"] = K_blades
    BLADES = old


def rubble(mb, R, count, box, smin=.14, smax=.42):
    for i in range(count):
        s = R.uniform(smin, smax)
        x, y = R.uniform(box[0], box[1]), R.uniform(box[2], box[3])
        r = random.Random(R.random())
        if LOD == 2 and s < (smin + smax) / 2:
            continue
        rock(mb, r, (x, y, s * .2), (s * 1.3, s, s * .6), r.choice((WHITE, CHALK, WARM)), sq=4.5, chips=5,
             ground=0.0, n=(5, 3, 2), period=.6,
             rot=Matrix.Rotation(r.uniform(-3, 3), 4, 'Z') @ Matrix.Rotation(r.uniform(-.35, .35), 4, 'X'))


# ---------- 1. casello in rovina (tavola 132): due pilastri, trave con la campana, ante rotte, stendardo
def toll_gate(mb, R):
    b0 = len(mb.v)
    pillar(mb, R, -2.45, 4.15, 1.10, broken=1)
    pillar(mb, R, 2.45, 3.05, 1.05, broken=-1)
    # capitello tondo di rame sul pilastro destro
    lathe(mb, (2.45, 0, 3.02), [(.30, 0), (.34, .08), (.14, .16), (.24, .30), (.27, .42), (.20, .54), (.05, .62),
                                (.001, .72)], PLASTER, COPPER)
    # tronchi di ala crollata ai lati
    for side, top in ((-1, 1.35), (1, .95)):
        x = side * 3.05
        k = 0
        while top > .15 and k < 6:
            z = 0.0
            course = 0
            while z < top:
                stone(mb, R, (x + R.uniform(-.05, .05), R.uniform(-.04, .04), z + .14), (.62, .56, .29),
                      yaw=R.uniform(-.1, .1))
                z += .27
                course += 1
            x += side * .58
            top -= R.uniform(.25, .42)
            k += 1
    # trave maestra, saette e legature
    r = random.Random(R.random())
    log(mb, r, (-3.05, -.05, 3.22), (1.55, -.05, 3.34), .15, .13, wob=.08)
    log(mb, r, (1.45, -.02, 3.42), (2.55, -.02, 2.72), .12, .10, wob=.10)
    for x, z in ((-1.35, 3.24), (.95, 3.30)):
        log(mb, r, (-1.95 if x < 0 else 1.95, -.05, 2.35), (x, -.05, z - .08), .085, .07, wob=.10)
    log(mb, r, (-3.0, -.30, 3.60), (-1.2, -.18, 3.36), .09, .07, wob=.14)
    for x in (-2.45, -1.30, .10, .95):
        lashing_x = Vector((x, -.05, 3.26))
        rope(mb, R, lashing_x + Vector((0, -.17, .16)), lashing_x + Vector((.06, -.17, -.17)), r=.022)
        rope(mb, R, lashing_x + Vector((.10, -.17, .15)), lashing_x + Vector((.16, -.17, -.16)), r=.022)
    rope(mb, R, (-2.3, -.2, 3.2), (-.4, -.2, 3.28), sag=.42)
    rope(mb, R, (-.4, -.2, 3.28), (1.3, -.2, 3.30), sag=.30)
    # campana di bronzo appesa a sinistra, fuori dal pilastro
    log(mb, r, (-3.0, -.05, 3.20), (-3.75, -.05, 3.20), .08, .07, wob=.08)
    rope(mb, R, (-3.62, -.05, 3.20), (-3.62, -.05, 2.86), r=.022)
    lathe(mb, (-3.62, -.05, 2.34), [(.27, 0), (.285, .045), (.22, .09), (.185, .22), (.165, .36), (.12, .45),
                                    (.05, .50), (.045, .56)], PLASTER, BRONZE)
    rope(mb, R, (-3.62, -.05, 2.40), (-3.62, -.05, 2.14), r=.018)
    # stendardo strappato a destra
    cloth(mb, R, (2.95, -.05, 2.62), (3.75, -.05, 2.48), .78, RUST, flap=.55, ragged=.5)
    log(mb, r, (2.55, -.05, 2.66), (3.85, -.05, 2.46), .045, .03, wob=.1)
    # ante rotte del cancello: una pende dal pilastro sinistro, l'altra dal destro
    for side, ang in ((-1, 1.22), (1, -1.36)):
        hinge = Vector((side * 1.86, -.02, 0))
        d = Vector((-side * math.cos(ang), -side * math.sin(ang) * .9, 0)).normalized()
        yaw = math.atan2(d.y, d.x)
        for i, ht in enumerate((2.05, 1.75, 1.90, 1.30, 1.05)):
            p = hinge + d * (.10 + i * .25)
            plank(mb, r, (p.x, p.y, ht / 2 + .06), (.21, .07, ht),
                  Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(r.uniform(-.035, .035), 4, 'Y'), long=2)
        for z in (.45, 1.30):
            c = hinge + d * .58
            plank(mb, r, (c.x, c.y - .06, z), (1.25, .05, .13), Matrix.Rotation(yaw, 4, 'Z'))
    # macerie, travi cadute, lastre ed erba ai piedi
    rubble(mb, R, 26, (-4.4, -1.9, -1.1, .9))
    rubble(mb, R, 22, (1.9, 4.4, -1.1, .9))
    for _ in range(4):
        x = R.choice((-1, 1)) * R.uniform(2.6, 3.8)
        y = R.uniform(-1.2, -.6)
        a = R.uniform(-.7, .7)
        plank(mb, r, (x, y, .09), (1.5, .15, .11), Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(r.uniform(-.14, .14), 4, 'Y'))
    for _ in range(26):
        x = R.choice((-1, 1)) * R.uniform(2.2, 4.8)
        grass_clump(mb, R, x, R.uniform(-.9, 1.0), 26, R.uniform(.35, .75), spread=.14, ears=R.random() < .5)
    # il casello del concept domina la strada: un quinto piu' alto
    for i in range(b0, len(mb.v)):
        mb.v[i] = Vector((mb.v[i].x * 1.08, mb.v[i].y * 1.08, mb.v[i].z * (1.18 if mb.v[i].z > .9 else 1.0 + .2 * max(0, mb.v[i].z))))


# ---------- 2. muro di pietra bianca crollato (tavole 118 e 123), moduli di 3 m
def ruin_wall(mb, R, variant):
    heights = ((1.0, 1.0, .85, .55, .30, .55), (.35, .60, 1.05, 1.15, .75, .40))[variant]
    z = -.10
    course = 0
    while z < 1.2:
        x = -1.5 + (course % 2) * .2
        h = R.uniform(.23, .31)
        while x < 1.45:
            w = min(R.uniform(.36, .66), 1.5 - x)
            local = heights[min(5, int((x + w / 2 + 1.5) / .5))]
            if z + h * .5 <= local and w > .16:
                stone(mb, R, (x + w / 2, R.uniform(-.04, .04), z + h / 2), (w * 1.02, R.uniform(.38, .48), h * 1.04),
                      yaw=R.uniform(-.07, .07), tilt=R.uniform(-.05, .05))
            x += w
        z += h * .97
        course += 1
    rubble(mb, R, 9, (-1.5, 1.5, -.75, -.3), .10, .30)
    rubble(mb, R, 5, (-1.5, 1.5, .3, .7), .10, .26)
    for i in range(9):
        grass_clump(mb, R, -1.4 + i * .35, R.choice((-.42, .38)), 20, R.uniform(.25, .65), spread=.11, ears=i % 3 == 0)


# ---------- 3. pali con la fune (tavole 123, 129, 132)
def rope_posts(mb, R):
    r = random.Random(R.random())
    tops = []
    for x, ht, lean in ((-1.2, 1.25, .06), (1.2, 1.05, -.10)):
        top = Vector((x + lean, 0, ht))
        log(mb, r, (x, 0, -.15), top, .095, .072, wob=.14)
        lashing(mb, R, (x + lean * .78, 0, ht - .20), .088, .14)
        tops.append(top - Vector((0, .07, .20)))
        for i in range(4):
            a = i * 1.57 + R.uniform(-.3, .3)
            stone(mb, R, (x + .19 * math.cos(a), .19 * math.sin(a), .05), (.24, .20, .15), yaw=a, n=(4, 3, 2))
        grass_clump(mb, R, x, .12, 24, .45, spread=.14)
    rope(mb, R, tops[0], tops[1], sag=.30)
    rope(mb, R, tops[1], tops[1] + Vector((.14, -.06, -.55)), r=.022)


# ---------- 4. lastroni bianchi affioranti sulla strada (tavole 123 e 132), calpestabili
def flagstones(mb, R, count, seed_radius):
    spots = []
    tries = 0
    while len(spots) < count and tries < 600:
        tries += 1
        x, y = R.uniform(-seed_radius, seed_radius), R.uniform(-seed_radius, seed_radius)
        s = R.uniform(.22, .66)
        if math.hypot(x, y) > seed_radius or any(math.hypot(x - a, y - b) < (s + c) * .55 for a, b, c in spots):
            continue
        spots.append((x, y, s))
    for i, (x, y, s) in enumerate(spots):
        r = random.Random(R.random())
        if LOD == 2 and i % 2:
            continue
        rock(mb, r, (x, y, -.012), (s * r.uniform(1.0, 1.35), s, .075), r.choice((WHITE, CHALK, WARM, CHALK)), sq=5.0,
             chips=8, rough=.09, n=(7, 4, 2), period=.8, rot=Matrix.Rotation(r.uniform(-3, 3), 4, 'Z'))
    pebbles(mb, R, 30, (-seed_radius, seed_radius, -seed_radius, seed_radius), tint=CHALK)
    for _ in range(7):
        a = R.uniform(0, 6.28)
        d = seed_radius * R.uniform(.7, 1.05)
        tuft(mb, R, d * math.cos(a), d * math.sin(a), count=(12, 5, 2), h=(.07, .20), spread=.07)


# ---------- 5. erbe e fiori (tavola 120)
def feather_grass(mb, R, variant):
    if variant == 0:
        grass_clump(mb, R, 0, 0, 300, 1.25, spread=.20, lean=(.35, .85))
        grass_clump(mb, R, .38, .22, 70, .70, spread=.13)
        grass_clump(mb, R, -.34, -.18, 60, .55, spread=.12, ears=False)
    else:
        grass_clump(mb, R, 0, 0, 120, .72, spread=.16)
        grass_clump(mb, R, -.30, .20, 60, .48, spread=.10, ears=False)
        grass_clump(mb, R, .28, -.22, 50, .90, spread=.08, lean=(.5, .9))


def petal_cup(mb, R, c, radius, tint):
    """Fiore di papavero: quattro petali a coppa."""
    c = Vector(c)
    spin = R.uniform(0, 1.6)
    for k in range(4):
        a = spin + k * 1.5708
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        pts = [c, c + d * radius * .8 + s * radius * .75 + Vector((0, 0, radius * .45)),
               c + d * radius * 1.05 + Vector((0, 0, radius * .62)),
               c + d * radius * .8 - s * radius * .75 + Vector((0, 0, radius * .45))]
        us = [uv(CLOTH, .5, .1), uv(CLOTH, .9, .6), uv(CLOTH, .5, .9), uv(CLOTH, .1, .6)]
        col = [tuple(j * .5 for j in tint), tint, tint, tint]
        mb.add(pts, [(0, 1, 2, 3)], us, col, smooth=False)
        mb.add([p - Vector((0, 0, .004)) for p in pts], [(3, 2, 1, 0)], us, col, smooth=False)


def poppies(mb, R):
    for i in range(26):
        x, y = R.gauss(0, .24), R.gauss(0, .24)
        h = R.uniform(.26, .58)
        r = random.Random(R.random())
        if LOD == 2 and i % 2:
            continue
        top = Vector((x + r.uniform(-.07, .07), y + r.uniform(-.07, .07), h))
        stalk(mb, Vector((x, y, -.02)), top, .012, 0)
        if i % 4 == 0:
            lathe(mb, top, [(.012, -.01), (.030, .02), (.022, .06), (.004, .07)], CLOTH, (.45, .52, .24), seg=(8, 6, 4))
        else:
            petal_cup(mb, r, top, r.uniform(.055, .085), r.choice(((.95, .16, .06), (.90, .25, .08))))
            lathe(mb, top, [(.014, 0), (.016, .02), (.006, .035)], CLOTH, (.14, .10, .10), seg=(8, 6, 4))
    for i in range((60, 24, 8)[LOD]):
        blade(mb, random.Random(R.random()), (R.gauss(0, .22), R.gauss(0, .22), -.02), R.uniform(.10, .24),
              (.03, .06, .12)[LOD], R.uniform(.3, .9), R.uniform(0, 6.28), 0, .6)


def thistle(mb, R):
    for i in range(7):
        x, y = R.gauss(0, .16), R.gauss(0, .16)
        h = R.uniform(.45, .92)
        top = Vector((x + R.uniform(-.09, .09), y + R.uniform(-.09, .09), h))
        r = random.Random(R.random())
        log(mb, r, (x, y, -.02), top, .016, .009, wob=.2, seg=5, ends=(0, 0)) if LOD == 0 else stalk(mb, Vector((x, y, -.02)), top, .03, 0)
        lathe(mb, top, [(.018, -.03), (.048, .0), (.038, .04), (.012, .055)], CLOTH, (.40, .46, .28), seg=(10, 7, 5))
        for k in range((26, 12, 6)[LOD]):                                   # ciuffo viola
            a, up = r.uniform(0, 6.28), r.uniform(.55, 1.0)
            d = Vector((math.cos(a) * (1 - up), math.sin(a) * (1 - up), up)).normalized()
            s = d.orthogonal().normalized() * (.006, .012, .022)[LOD]
            base = top + Vector((0, 0, .05))
            mb.add([base - s, base + s, base + d * r.uniform(.05, .085)], [(0, 1, 2)],
                   [uv(CLOTH, 0, 0), uv(CLOTH, 1, 0), uv(CLOTH, .5, 1)], [(.42, .20, .55)] * 3, smooth=False)
        for k in range((9, 5, 2)[LOD]):                                     # foglie spinose lungo il gambo
            t = r.uniform(.05, .7)
            p = Vector((x, y, -.02)).lerp(top, t)
            blade(mb, r, tuple(p), r.uniform(.10, .20), (.045, .07, .10)[LOD], r.uniform(.8, 1.3), r.uniform(0, 6.28), 0, .7)


# ---------- 6. guglia in rovina all'orizzonte (tavola 132): si vede da lontano, non ci si arriva
HAZE = (.90, .94, 1.0)          # pietra vista attraverso l'aria: chiara, meno gialla, ombre lilla


def slab(mb, R, x0, x1, y0, y1, z0, z1, tint, jitter=.45):
    """Concio squadrato a facce piane e spigoli vivi (senza il fondo); `jitter` scheggia gli angoli."""
    def j():
        return R.uniform(-jitter, jitter)
    v = [Vector((x + j(), y + j() * .6, z + j())) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    faces = ((0, 1, 5, 4), (3, 2, 6, 7), (2, 0, 4, 6), (1, 3, 7, 5), (4, 5, 7, 6))
    r = STONES[R.choice((13, 1, 14))]            # le pietre piu' chiare: da lontano il rudere e' pallido
    u0, w0 = R.uniform(0, .4), R.uniform(0, .4)
    us = [uv(r, u0, w0), uv(r, u0 + .6, w0), uv(r, u0 + .6, w0 + .6), uv(r, u0, w0 + .6)]
    for k, f in enumerate(faces):
        t = (1.0, .96, .84, .84, 1.06)[k]                           # fianchi in ombra, cima in luce
        air = (1.0, 1.0, 1.0) if k in (0, 4) else (.95, .93, 1.08)    # ombre lilla
        mb.add([v[i] for i in f], [(0, 1, 2, 3)], lambda fi, i: us[i],
               [tuple(min(1, c * t * a) for c, a in zip(tint, air))] * 4, smooth=False)


def lancet(z, zb, zs, zt, half):
    """Mezza larghezza di un'apertura ogivale alla quota z."""
    if z < zb or z > zt:
        return 0.0
    if z < zs:
        return half * min(1.0, .7 + (z - zb) / 8)
    return half * max(0.0, 1 - ((z - zs) / (zt - zs)) ** 2)


def shaft(mb, R, cx, width, depth, z0, z1, taper=.35, lean=0.0, holes=(), slant=0.0, buttress=True):
    """Torre in rovina a corsi sfalsati: cima spezzata in diagonale (`slant` = metri persi da un lato all'altro),
    aperture ogivali `holes` = [(base, imposta, vertice, mezza larghezza)], crepe e contrafforti."""
    course = (3.4, 3.4, 8.5)[LOD]
    block_w = (5.5, 6.5, 14.0)[LOD]
    teeth = [R.uniform(-4.5, 4.5) for _ in range(24)]

    def top(x, mid, w):
        u = min(1, max(0, (x - mid) / w + .5))
        return z1 - abs(slant) * (u if slant > 0 else 1 - u) + lerp(teeth[int(u * 22)], teeth[int(u * 22) + 1], u * 22 % 1)

    def centre(z):
        return cx + lean * (z - z0) / (z1 - z0)

    def width_at(z):
        return width * (1 - taper * min(1, (z - z0) / (z1 - z0)))

    z, row = z0, 0
    while z < z1 + 4.5:
        mid, w = centre(z), width_at(z)
        d = depth * (1 - taper * .7 * min(1, (z - z0) / (z1 - z0)))
        spans = [(mid - w / 2, mid + w / 2)]
        for zb, zs, zt, half in holes:
            h = lancet(z + course / 2, zb, zs, zt, half)
            if h > .5:
                spans = [part for a, b in spans for part in ((a, min(b, mid - h)), (max(a, mid + h), b))
                         if part[1] - part[0] > 1.2]
        for a, b in spans:
            x = a
            while x < b - .3:
                nx = min(b, x + block_w * R.uniform(.6, 1.35) * (.55 if row % 2 and x == a else 1))
                if b - nx < 2.2:
                    nx = b
                xm = (x + nx) / 2
                if z + course * .5 < top(xm, mid, w):
                    shade = R.uniform(.83, 1.0)
                    out = R.uniform(-.55, .55)
                    slab(mb, R, x - .3, nx + .3, -d / 2 + out, d / 2 - out, z - .35, z + course + .2,
                         tuple(c * shade for c in HAZE), jitter=(.3, .3, 0)[LOD])
                x = nx
        z += course
        row += 1
    if LOD == 2:
        return
    if buttress:                                                    # lesene verticali sugli spigoli, a riseghe
        for side in (-1, 1):
            low = min(top(cx + side * width_at(z1 * .8) * .42, centre(z1), width_at(z1)), z1) - 6
            z = z0
            for k in range(4):
                nz = z0 + (low - z0) * (k + 1) / 4
                if nz - z < 3:
                    break
                x = centre((z + nz) / 2) + side * width_at(nz) * .47
                half = max(1.0, width * .07 * (1 - k * .16))
                d = depth * (1 - taper * .7 * k / 4) / 2 + 2.2 - k * .4
                slab(mb, R, x - half, x + half, -d, -d + 3.2, z, nz, tuple(c * .96 for c in HAZE), jitter=.3)
                z = nz
    for k in range(int(width * (z1 - z0) / 420)):                    # crepe scure a zig zag sul fronte
        z = R.uniform(z0 + 10, max(z0 + 11, z1 - abs(slant) - 8))
        x = centre(z) + R.uniform(-.38, .38) * width_at(z)
        for i in range(R.randint(4, 8)):
            nx, nz = x + R.uniform(-1.8, 1.8), z - R.uniform(2.0, 3.6)
            if any(lancet(q, *h_[:3], h_[3]) > abs(px - centre(q)) - 1 for px, q in ((x, z), (nx, nz)) for h_ in holes) \
                    or abs(nx - centre(nz)) > width_at(nz) * .46 or nz < z0:
                break
            y = -depth * (1 - taper * .7 * (z - z0) / (z1 - z0)) / 2 - .75
            ww = .75 * (1 - i * .09)
            pts = [Vector((x - ww, y, z)), Vector((nx - ww * .8, y, nz)), Vector((nx + ww * .8, y, nz)),
                   Vector((x + ww, y, z))]
            us = [uv(STONES[0], 0, 0), uv(STONES[0], .1, 0), uv(STONES[0], .1, .1), uv(STONES[0], 0, .1)]
            mb.add(pts, [(0, 1, 2, 3)], lambda fi, i_: us[i_], [tuple(c * .42 for c in HAZE)] * 4, smooth=False)
            x, z = nx, nz


def hill_z(x, y):
    """Quota della collina della guglia: cresta larga sotto il torrione, fianchi che muoiono a terra."""
    u, v = min(1.0, abs(x) / 135), min(1.0, max(0.0, -y - 4) / 58)
    side = 1 - u * u * (3 - 2 * u)
    front = 1 - v * v * (3 - 2 * v)
    return -12 + 50 * side ** .8 * front


def x0_end(y):
    return -112.0 if y < -30 else -80.0


def mound(mb, R):
    """Collina di sabbia e sterpi, a falda continua: i muri vi poggiano sopra e si leggono chiari."""
    nx, ny = ((40, 14), (24, 9), (12, 5))[LOD]
    pts, cols, us = [], [], []
    r = STONES[13]
    for j in range(ny + 1):
        y = -64 + 94 * j / ny
        for i in range(nx + 1):
            x = -138 + 276 * i / nx
            rough = n3(Vector((x / 23, y / 17, 0)), 1.0, 3.0)
            z = hill_z(x, min(y, -4)) + rough * 2.6 - max(0, y - 10) * 1.6
            pts.append(Vector((x, y + rough * 3, z)))
            t = .86 + .16 * n3(Vector((x / 41, y / 13, z / 9)), 1.0, 9.0)
            cols.append((min(1, .98 * t), min(1, .84 * t), min(1, .66 * t)))
            us.append(uv(r, tri_wave(x / 90), tri_wave((y + z) / 60)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            f = (a, a + 1, a + nx + 2, a + nx + 1)
            mb.add([pts[k] for k in f], [(0, 1, 2, 3)], lambda fi, q, f=f: us[f[q]], [cols[k] for k in f])


def far_spire(mb, R):
    mound(mb, R)
    # la guglia: torrione spezzato con occhio ovale e grande ogiva, fusti e schegge attorno
    shaft(mb, R, -1, 36, 15, 35, 184, taper=.62, lean=-7, slant=42, holes=((48, 74, 92, 8.5), (104, 126, 140, 5.5)))
    shaft(mb, R, -27, 12, 11, 35, 104, taper=.35, lean=2, slant=14)
    shaft(mb, R, 23, 13, 11, 35, 98, taper=.45, lean=-3, slant=-20)
    # torri mozze attorno al piede
    for x, w, z_top in ((-92, 9, 44), (-66, 15, 46), (-45, 8, 62), (46, 14, 52), (68, 17, 36), (90, 8, 48),
                        (-112, 11, 24), (110, 12, 24)):
        y = -8
        base = hill_z(x, y) - 3
        shaft(mb, R, x, w, w * .7, base, max(base + 14, z_top), taper=.18, slant=R.uniform(-9, 9), buttress=False,
              holes=((z_top - 17, z_top - 12, z_top - 9, 1.8),) if w > 12 else ())
    # due cinte di mura merlate e spezzate, con le case in rovina fra l'una e l'altra
    for y, gap, high in ((-42, .05, 10.0), (-22, .18, 7.5)):
        x = -112.0 if y < -30 else -80.0
        while x < -x0_end(y):
            w = R.uniform(9, 19)
            if R.random() > gap:
                base = hill_z(x + w / 2, y) - 1.5
                top = base + high * R.uniform(.6, 1.25) + 1.5
                tint = tuple(c * R.uniform(.9, 1.0) for c in HAZE)
                slab(mb, R, x, x + w + .4, y - 1.2, y + 1.2, base - 2, top, tint, jitter=.5)
                if LOD < 2:
                    for k in range(int(w / 4)):
                        slab(mb, R, x + k * 4 + .6, x + k * 4 + 2.6, y - 1.2, y + 1.2, top - .3,
                             top + R.uniform(.8, 2.4), tint, jitter=.3)
            x += w
    for k in range(16):                                                  # case sventrate: due spalle e il timpano
        x, y = R.uniform(-90, 90), R.uniform(-34, -27)
        base, w, h = hill_z(x, y) - 1, R.uniform(6, 10), R.uniform(4, 7)
        tint = tuple(c * R.uniform(.88, 1.0) for c in HAZE)
        slab(mb, R, x, x + w, y - 2.5, y + 2.5, base - 2, base + h, tint, jitter=.4)
        slab(mb, R, x, x + w * .3, y - 2.5, y - 1.5, base + h - .3, base + h + R.uniform(2, 4), tint, jitter=.9)
    for k in range(90):                                                  # sterpi grandi sui ripiani
        gx, gy = R.uniform(-115, 115), -R.uniform(26, 56)
        grass_clump(mb, R, gx, gy, 7, R.uniform(4, 8), spread=2.0, ears=False, z=hill_z(gx, gy) - .8)


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "toll_gate": (toll_gate, [((-3.3, -.45, 0), (-2.03, .45, 4.85)), ((2.05, -.45, 0), (3.24, .45, 3.55)),
                              ((-5.1, -.38, 0), (-3.3, .38, 1.15)), ((3.24, -.38, 0), (4.75, .38, .75))], 61),
    "ruin_wall_a": (lambda mb, R: ruin_wall(mb, R, 0), [((-1.5, -.25, 0), (.0, .25, .95)), ((.0, -.25, 0), (1.5, .25, .45))], 67),
    "ruin_wall_b": (lambda mb, R: ruin_wall(mb, R, 1), [((-1.5, -.25, 0), (-.5, .25, .50)), ((-.5, -.25, 0), (.9, .25, 1.05)), ((.9, -.25, 0), (1.5, .25, .50))], 71),
    "rope_posts": (rope_posts, [((-1.3, -.12, 0), (-1.05, .12, 1.25)), ((1.0, -.12, 0), (1.25, .12, 1.05))], 73),
    "flagstones_a": (lambda mb, R: flagstones(mb, R, 17, 1.35), None, 79),
    "flagstones_b": (lambda mb, R: flagstones(mb, R, 9, 1.05), None, 83),
    "feather_grass_a": (lambda mb, R: feather_grass(mb, R, 0), None, 89),
    "feather_grass_b": (lambda mb, R: feather_grass(mb, R, 1), None, 97),
    "poppies": (poppies, None, 101),
    "thistle": (thistle, None, 103),
    "far_spire": (far_spire, None, 107),
}

_tail = _src[_src.index("def build(name, fn"):].replace("roadside_stats.json", "entry_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
