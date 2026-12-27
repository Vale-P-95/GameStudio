"""Rocce, terreno e bordi di sentiero delle Pianure (tavole concept 118 e 123), in Blender, zero crediti (D-055).
Solo cio' che mancava: roccia a tavolo, lastroni spaccati, paretina a strati, greto e pietraia, terra spaccata,
acciottolato, cordoli di zolla e di conci, muretto con trave.
Uso: python hollow_plains_rocks.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in rocks_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())
exec(compile(open(f"{HERE}/hollow_plains_sandstone.py", encoding="utf-8").read(), "hollow_plains_sandstone.py", "exec"),
     globals())

# arenaria della tavola 118 (tinte moltiplicate sulla pietra dell'atlante)
SAND, HONEY, ROSE, PALEST = (1.0, .82, .56), (.98, .72, .44), (.86, .55, .37), (1.0, .92, .72)
EARTH, DUST, MUD = (.66, .50, .36), (.80, .66, .48), (.50, .36, .26)


def block(mb, R, c, size, tint, yaw=0.0, tilt=0.0, n=(6, 3, 2), sq=10.0, chips=6, ground=None, turf=0.0):
    """Blocco di arenaria a spigoli netti."""
    rock(mb, random.Random(R.random()), c, size, tint, sq=sq, chips=chips, rough=.042, n=n, period=1.2, ground=ground,
         turf=turf, rot=Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y'))


def tufts_at(mb, R, spots, h=(.14, .34)):
    for i, p in enumerate(spots):
        x, y, z = p if len(p) == 3 else (*p, 0.0)
        grass_clump(mb, R, x, y, 18, R.uniform(*h), spread=.08, ears=i % 4 == 0, z=z - .03)


def ring_spots(R, count, rx, ry):
    out = []
    for i in range(count):
        a = 6.2832 * i / count + R.uniform(-.25, .25)
        out.append((rx * math.cos(a), ry * math.sin(a)))
    return out


def shards(mb, R, count, box, smin, smax, tints=(SAND, HONEY, PALEST)):
    """Scaglie di arenaria cadute."""
    for i in range(count):
        s = R.uniform(smin, smax)
        x, y = R.uniform(box[0], box[1]), R.uniform(box[2], box[3])
        r = random.Random(R.random())
        if LOD == 2 and s < (smin + smax) / 2:
            continue
        rock(mb, r, (x, y, s * .15), (s * r.uniform(1.0, 1.5), s, s * r.uniform(.4, .65)), r.choice(tints), sq=5.0,
             chips=6, ground=0.0, n=(5, 3, 2), period=.7,
             rot=Matrix.Rotation(r.uniform(-3, 3), 4, 'Z') @ Matrix.Rotation(r.uniform(-.3, .3), 4, 'X'))


def bed(mb, R, z, h, w, d, tint, parts, cx=0.0, cy=0.0, gap=.02, turf=0.0):
    """Un banco di strati diviso in blocchi da fessure verticali (due file in profondita')."""
    for row, side in enumerate((-1, 1)):
        cuts = [0.0] + sorted((k + R.uniform(-.2, .2)) / parts for k in range(1, parts)) + [1.0]
        for u0, u1 in zip(cuts, cuts[1:]):
            bw = (u1 - u0) * w
            dd = d / 2 * R.uniform(.92, 1.1)
            shade = R.uniform(.92, 1.04)
            block(mb, R, (cx - w / 2 + (u0 + u1) / 2 * w, cy + side * dd / 2 + R.uniform(-.04, .04), z + h / 2),
                  (bw - gap, dd - gap * .5, h * R.uniform(1.0, 1.08)), tuple(min(1, c * shade) for c in tint),
                  yaw=R.uniform(-.05, .05), tilt=R.uniform(-.015, .015), turf=turf)


# ---------- 1. roccia a tavolo: larga in cima, strozzata al piede, lastra spaccata (tavola 118)
def table_rock(mb, R):
    z = -.25
    layers = ((2.5, 1.9, .50, ROSE), (2.0, 1.6, .26, HONEY), (1.9, 1.5, .34, ROSE), (2.3, 1.8, .22, SAND),
              (2.7, 2.05, .24, HONEY), (3.15, 2.35, .20, ROSE), (3.45, 2.55, .28, SAND))
    for i, (w, d, h, t) in enumerate(layers):
        bed(mb, R, z, h, w, d, t, 2 + i % 2, cx=R.uniform(-.1, .1))
        z += h * .94
    for x, y, w, d, h in ((-1.02, -.22, 1.85, 2.3, .34), (.62, -.68, 1.3, 1.45, .40), (.45, .72, 1.6, 1.25, .34),
                          (1.62, -.02, .85, 1.9, .32)):            # lastre della cima, spaccate
        block(mb, R, (x, y, z + h / 2), (w, d, h), PALEST, yaw=R.uniform(-.09, .09), tilt=R.uniform(-.02, .02),
              n=(8, 4, 2), chips=9)
    z += .34
    block(mb, R, (-.75, -.95, .55), (.95, .34, .85), SAND, yaw=.15, tilt=.62, ground=0.0)
    shards(mb, R, 14, (-2.1, 2.1, -1.6, -1.0), .16, .5)
    shards(mb, R, 6, (-2.0, 2.0, 1.0, 1.4), .16, .4)
    tufts_at(mb, R, ring_spots(R, 16, 1.85, 1.5), (.25, .55))
    tufts_at(mb, R, [(-1.5, -.9, z), (-1.15, .4, z), (.3, .95, z), (1.55, -.3, z)], (.14, .30))


# ---------- 2. lastroni spaccati, calpestabili (tavola 118, in basso a sinistra)
def slab_platform(mb, R):
    for x, y, w, d in ((-.85, -.4, 1.35, 1.0), (.55, -.55, 1.25, .95), (-.55, .65, 1.6, 1.0), (.95, .5, 1.2, 1.1)):
        block(mb, R, (x * .94, y * .94, .12), (w * .84, d * .82, .34), ROSE, yaw=R.uniform(-.2, .2), ground=0.0)
        block(mb, R, (x, y, .44 + R.uniform(-.025, .025)), (w, d, .32), R.choice((SAND, PALEST, SAND)),
              yaw=R.uniform(-.09, .09), tilt=R.uniform(-.03, .03), n=(10, 5, 3), sq=6.0, chips=8)
    shards(mb, R, 11, (-1.9, 1.9, -1.5, -1.05), .14, .46)
    shards(mb, R, 4, (1.5, 2.0, -.6, .9), .18, .4)
    shards(mb, R, 4, (-1.9, -1.65, -.6, .9), .18, .4)
    tufts_at(mb, R, ring_spots(R, 13, 1.75, 1.35), (.2, .45))


# ---------- 3. paretina a strati con fessura (tavola 118, particolare tondo)
def strata_wall(mb, R):
    z = -.2
    for i, (h, t) in enumerate(((.48, ROSE), (.20, HONEY), (.44, SAND), (.16, ROSE), (.30, HONEY), (.52, PALEST),
                                (.26, SAND))):
        w = 3.9 - .10 * i + (.22 if i % 2 else 0)
        x = -w / 2
        crack = .35 + .07 * math.sin(i * 2.3)
        for x1 in (-w / 2 + w * R.uniform(.24, .34), crack, w / 2 * R.uniform(.5, .66), w / 2):
            gap = .09 if abs(x1 - crack) < 1e-6 else .015
            step = .22 if x > 1.0 and i > 4 else 0.0                 # cima rotta a scalino
            d = (1.0 - .05 * i) * R.uniform(.9, 1.12) + (.12 if i % 2 else 0)
            block(mb, R, ((x + x1) / 2, R.uniform(-.06, .05), z + (h - step) / 2), (x1 - x - gap, d, (h - step) * 1.05),
                  t, yaw=R.uniform(-.04, .04), turf=.12 if i == 6 else 0.0)
            x = x1
        z += h * .96
    for side in (-1, 1):
        block(mb, R, (side * 2.15, -.05, .28), (.8, .85, .95), HONEY if side < 0 else SAND, yaw=side * .25, ground=0.0)
    shards(mb, R, 11, (-2.3, 2.3, -1.1, -.65), .14, .48)
    shards(mb, R, 5, (-2.0, 2.0, .6, .9), .14, .34)
    tufts_at(mb, R, [(x, y) for x in (-2.4, -1.5, -.6, .4, 1.3, 2.35) for y in (-.75, .65)], (.25, .55))
    tufts_at(mb, R, [(-1.2, -.1, z - .02), (.25, -.2, z - .02), (.55, .15, z - .02)], (.16, .34))


# ---------- terra: falda bassa dal bordo irregolare che muore sotto l'erba
def soil(mb, R, rx, ry, h, tint, power=2.0):
    """Falda di terra: superellisse rx x ry, alta h al centro, orlo interrato."""
    n = (40, 24, 12)[LOD]
    sd = R.uniform(0, 90)
    rings = ((1.0, -.07), (.90, h * .7), (.55, h), (0.0, h))
    vs, cs, us = [], [], []
    for k, (f, z) in enumerate(rings):
        for i in range(n):
            a = 6.2832 * i / n
            ca, sa = math.cos(a), math.sin(a)
            q = (abs(ca) ** power + abs(sa) ** power) ** (-1 / power)
            j = 1 + .09 * n3(Vector((ca * 2.1, sa * 2.1, 0)), 1.0, sd)
            p = Vector((rx * ca * q * j * f, ry * sa * q * j * f, z))
            vs.append(p)
            t = 1 + .16 * n3(p, 1.6, sd) - (.12 if k == 0 else 0)
            cs.append(tuple(min(1, c * t) for c in tint))
            us.append(uv(PLASTER, tri_wave(p.x / 2.2 + .3), tri_wave(p.y / 1.3 + .4)))
    faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)
             for k in range(len(rings) - 1) for i in range(n)]
    mb.add(vs, faces, us, cs)


def cobble(mb, R, x, y, s, z=0.0, tint=None, flat=.55, sq=2.6):
    """Ciottolo tondo consumato, mezzo interrato."""
    r = random.Random(R.random())
    rock(mb, r, (x, y, z + s * flat * .12), (s * r.uniform(1.0, 1.35), s, s * flat),
         tint or r.choice((PALEST, PALEST, SAND, WHITE)), sq=sq, chips=3, rough=.05, ground=z - .03,
         n=(3, 2, 2) if s < .3 else (6, 3, 2), period=.6, rot=Matrix.Rotation(r.uniform(-3, 3), 4, 'Z'))


# ---------- 4. greto secco: ciottoli fra due sponde di terra (tavola 118, in basso)
def dry_bed(mb, R):
    soil(mb, R, 1.55, 2.15, .02, DUST, 4.0)
    for side in (-1, 1):                                              # sponde a blocchi di terra indurita
        y = -2.0
        while y < 1.9:
            l = R.uniform(.45, .85)
            x = side * (1.35 + .14 * math.sin(y * 1.7 + side))
            h = R.uniform(.30, .46) * (1 - .25 * abs(y) / 2)
            block(mb, R, (x, y + l / 2, h / 2 - .07), (R.uniform(.42, .58), l * 1.12, h), R.choice((DUST, HONEY, DUST)),
                  yaw=R.uniform(-.2, .2), sq=4.0, chips=8, n=(6, 3, 2), ground=-.05, turf=.12)
            tufts_at(mb, R, [(x + side * .18, y + l * .3, h - .07)], (.14, .34))
            y += l
    y = -2.0
    while y < 2.0:                                                     # letto fitto di ciottoli
        x = -.98
        while x < .98:
            s = R.uniform(.12, .26)
            px, py = x + s / 2 + R.uniform(-.03, .03), y + R.uniform(-.07, .07)
            if LOD < 2 or s > .19:
                cobble(mb, R, px, py, s)
            x += s * 1.12
        y += .19
    for x, y, s in ((-.55, -.9, .55), (.6, .35, .46), (.35, 1.45, .34)):
        cobble(mb, R, x, y, s, .02, SAND, .42, 4.0)
    tufts_at(mb, R, [(-1.75, -1.4), (1.75, -.5), (-1.72, .9), (1.7, 1.6)], (.28, .55))


# ---------- 5. pietraia: mucchio di scaglie
def scree_pile(mb, R):
    soil(mb, R, 1.55, 1.3, .06, DUST)
    for count, rad, z, smin, smax in ((18, 1.15, .02, .26, .55), (11, .72, .22, .24, .50), (6, .36, .42, .22, .46),
                                      (2, .12, .62, .25, .38)):
        for i in range(count):
            a = 6.2832 * i / count + R.uniform(-.3, .3)
            d = rad * R.uniform(.65, 1.05)
            s = R.uniform(smin, smax)
            rot = (Matrix.Rotation(R.uniform(-3, 3), 4, 'Z') @ Matrix.Rotation(R.uniform(-.45, .45), 4, 'Y')
                   @ Matrix.Rotation(R.uniform(-.45, .45), 4, 'X'))
            rock(mb, random.Random(R.random()), (d * math.cos(a), d * .85 * math.sin(a), z + s * .14),
                 (s * R.uniform(1.0, 1.5), s, s * R.uniform(.45, .7)), R.choice((SAND, HONEY, PALEST, SAND, ROSE)),
                 sq=5.0, chips=6, ground=0.0, rot=rot, n=(6, 3, 2), period=.7)
    pebbles(mb, R, 40, (-1.7, 1.7, -1.45, 1.45), tint=SAND)
    tufts_at(mb, R, ring_spots(R, 9, 1.5, 1.28), (.2, .48))


# ---------- 6. chiazza di terra spaccata: zolle poligonali con le fessure scure (tavola 123)
def cells(R, rx, ry, step):
    """Celle di Voronoi di una griglia agitata: ogni cella e' un poligono tagliato dalle mediane."""
    seeds = []
    nx, ny = int(2 * rx / step) + 1, int(2 * ry / step) + 1
    for j in range(ny):
        for i in range(nx):
            seeds.append(Vector((-rx + (i + .5 * (j % 2)) * step + R.uniform(-.3, .3) * step,
                                 -ry + j * step + R.uniform(-.3, .3) * step)))
    for s in seeds:
        if (s.x / rx) ** 2 + (s.y / ry) ** 2 > 1.0:
            continue
        poly = [s + Vector((a, b)) * step for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for o in seeds:
            if o is s or (o - s).length > step * 2.6:
                continue
            nrm, mid, out = o - s, (o + s) / 2, []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = (a - mid).dot(nrm), (b - mid).dot(nrm)
                if da <= 0:
                    out.append(a)
                if da * db < 0:
                    out.append(a.lerp(b, da / (da - db)))
            poly = out
        if len(poly) > 2:
            yield s, poly


def plate(mb, R, centre, poly, z, shrink, tint):
    """Zolla secca: faccia poligonale con gli orli un poco rialzati e il fianco."""
    k = len(poly)
    c = sum(poly, Vector((0, 0))) / k
    top = [c + (p - c) * shrink for p in poly]
    lift = [z + R.uniform(.0, .022) for _ in poly]
    vs = ([Vector((p.x, p.y, h)) for p, h in zip(top, lift)] + [Vector((c.x, c.y, z + .004))]
          + [Vector((c.x + (p.x - c.x) * 1.05, c.y + (p.y - c.y) * 1.05, -.02)) for p in top])
    us = [uv(PLASTER, tri_wave(v.x / 1.7), tri_wave(v.y / 1.1)) for v in vs]
    shade = R.uniform(.9, 1.08)
    col = tuple(min(1, j * shade) for j in tint)
    cs = [col] * k + [tuple(j * .93 for j in col)] + [tuple(j * .62 for j in col)] * k
    faces = [(i, (i + 1) % k, k) for i in range(k)]
    faces += [(k + 1 + i, k + 1 + (i + 1) % k, (i + 1) % k, i) for i in range(k)]
    mb.add(vs, faces, us, cs, smooth=False)


def cracked_earth(mb, R):
    soil(mb, R, 1.75, 1.45, .012, MUD)
    for s, poly in cells(R, 1.55, 1.28, .40):
        edge = (s.x / 1.55) ** 2 + (s.y / 1.28) ** 2
        plate(mb, R, s, poly, .045 if edge < .6 else .028, .93 if edge < .6 else .87, DUST)
    for i in range(14):                                                # scaglie staccate sull'orlo
        a = R.uniform(0, 6.28)
        cobble(mb, R, 1.72 * math.cos(a), 1.42 * math.sin(a), R.uniform(.09, .2), .0, DUST, .25, 4.0)
    tufts_at(mb, R, [(1.75, .5), (-1.6, -.85), (-.7, 1.45), (.55, -.2)], (.10, .24))


# ---------- 7. acciottolato con erba fra le pietre (tavola 123)
def cobble_path(mb, R, rx, ry, s, grass):
    soil(mb, R, rx + .2, ry + .2, .018, EARTH, 6.0)
    y, row = -ry + s / 2, 0
    while y < ry:
        x = -rx + (s * .45 if row % 2 else 0)
        while x < rx - s * .3:
            w = s * R.uniform(.7, 1.25)
            if R.random() > .05:
                r = random.Random(R.random())
                rock(mb, r, (x + w / 2, y + R.uniform(-.03, .03), .0), (w * .95, s * R.uniform(.82, .98), .11),
                     r.choice((PALEST, WHITE, CHALK, SAND)), sq=3.4, chips=4, rough=.05, ground=-.04, n=(5, 3, 2),
                     period=.6, rot=Matrix.Rotation(r.uniform(-.25, .25), 4, 'Z'))
            x += w
        y += s * .93
        row += 1
    tufts_at(mb, R, ring_spots(R, grass, rx + .12, ry + .12), (.12, .34))
    for i in range(grass):
        tuft(mb, R, R.uniform(-rx, rx) * .9, R.uniform(-ry, ry) * .9, count=(6, 3, 1), h=(.05, .11), spread=.03)


# ---------- 8. cordolo di zolla con radici scoperte (tavola 123)
def turf_edge(mb, R):
    x = -1.5
    while x < 1.45:
        w = min(R.uniform(.5, .8), 1.5 - x)
        h = R.uniform(.26, .36)
        block(mb, R, (x + w / 2, R.uniform(-.02, .06), h / 2 - .09), (w * 1.12, R.uniform(.55, .68), h), MUD,
              sq=3.6, chips=8, n=(8, 4, 2), ground=-.04, turf=.3)
        top = h - .10
        tufts_at(mb, R, [(x + w * .3, R.uniform(-.1, .2), top), (x + w * .75, R.uniform(-.15, .2), top)], (.18, .40))
        for k in range((5, 3, 0)[LOD]):                                # radici che pendono sul davanti
            a = Vector((x + R.uniform(0, w), -.24, top - R.uniform(.02, .10)))
            m = a + Vector((R.uniform(-.1, .1), -R.uniform(.07, .13), -R.uniform(.05, .12)))
            b = m + Vector((R.uniform(-.14, .14), -R.uniform(.03, .12), -R.uniform(.05, .10)))
            for p, q, r0, r1 in ((a, m, .022, .013), (m, b, .013, .004)):
                log(mb, random.Random(R.random()), p, q, r0, r1, wob=.1, seg=3, ends=(0, 0))
        x += w
    pebbles(mb, R, 20, (-1.45, 1.45, -.52, -.3), tint=SAND)


# ---------- 9. cordolo di conci bianchi nella terra (tavola 123)
def curb_blocks(mb, R):
    soil(mb, R, 1.6, .42, .03, EARTH, 6.0)
    x = -1.5
    while x < 1.45:
        w = R.uniform(.34, .62)
        w = 1.5 - x if 1.5 - x - w < .3 else w
        stone(mb, R, (x + w / 2, R.uniform(-.04, .04), .06), (w * .96, R.uniform(.30, .38), .22),
              yaw=R.uniform(-.08, .08), tilt=R.uniform(-.04, .04))
        x += w
    pebbles(mb, R, 18, (-1.5, 1.5, -.42, -.24), tint=CHALK)
    tufts_at(mb, R, [(-1.4 + i * .4, (.3 if i % 2 else -.28)) for i in range(8)], (.14, .36))


# ---------- 10. muretto con la trave legata (tavola 123, a destra)
def beam_wall(mb, R):
    z = -.10
    for course, h in enumerate((.26, .24, .27)):
        x = -1.55 + .12 * course
        while x < 1.5:
            w = min(R.uniform(.34, .56), 1.55 - x)
            if w > .14:
                stone(mb, R, (x + w / 2, R.uniform(-.03, .03), z + h / 2), (w * 1.02, R.uniform(.40, .48), h * 1.05),
                      tint=R.choice((CHALK, WARM, PALEST)), yaw=R.uniform(-.05, .05))
            x += w
        z += h * .97
    top = z
    for x, w in ((-1.22, .52), (1.05, .46), (1.42, .34)):              # conci di testa
        stone(mb, R, (x, 0, top + .15), (w, .46, .32), tint=PALEST, yaw=R.uniform(-.05, .05))
    plank(mb, random.Random(R.random()), (-.05, 0, top + .13), (1.95, .27, .22),
          Matrix.Rotation(R.uniform(-.012, .012), 4, 'Y'))
    log(mb, random.Random(R.random()), (-.92, -.31, -.15), (-.92, -.31, 1.22), .10, .085, wob=.14)
    lashing(mb, R, (-.92, -.31, top + .02), .12, .20, coils=6)
    # piastra di rame piegata sul concio, con due ribattini
    x0, x1, y = -1.40, -1.04, -.258
    for pts, col in (([(x0, y, top + .10), (x1, y, top + .10), (x1, y, top + .24), (x0, y, top + .24)], COPPER),
                     ([(x0, y, top + .318), (x1, y, top + .318), (x1, -.02, top + .318), (x0, -.02, top + .318)], COPPER)):
        mb.add([Vector(p) for p in pts], [(0, 1, 2, 3)], [uv(PLASTER, u * .3, v * .3) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))],
               [col] * 4, smooth=False)
    for x in (-1.34, -1.10):
        lathe(mb, (x, -.262, top + .155), [(.028, 0), (.022, .02), (.004, .032)], IRON, BRONZE, seg=(8, 6, 4))
    rubble(mb, R, 9, (-1.7, 1.7, -.75, -.38), .10, .28)
    tufts_at(mb, R, [(-1.6 + i * .46, (.38 if i % 2 else -.42)) for i in range(8)], (.22, .55))


def box(w, d, h):
    return [((-w / 2, -d / 2, 0), (w / 2, d / 2, h))]


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "table_rock": (ochre(table_rock), [((-1.3, -1.0, 0), (1.3, 1.0, 1.0)), ((-1.55, -1.2, 1.0), (1.55, 1.2, 1.55)),
                                ((-1.8, -1.33, 1.55), (1.8, 1.33, 2.1))], 311),
    "slab_platform": (ochre(slab_platform), [((-1.5, -1.0, 0), (1.55, 1.1, .58))], 313),
    "strata_wall": (ochre(strata_wall), [((-1.95, -.52, 0), (1.95, .52, 1.3)), ((-1.75, -.42, 1.3), (1.1, .42, 2.15)),
                                  ((-2.5, -.45, 0), (-1.95, .4, .7)), ((1.95, -.45, 0), (2.5, .4, .7))], 317),
    "dry_bed": (dry_bed, [((-1.6, -2.0, 0), (-1.15, 1.9, .28)), ((1.15, -2.0, 0), (1.6, 1.9, .28))], 331),
    "scree_pile": (ochre(scree_pile), [((-1.1, -.95, 0), (1.1, .95, .35)), ((-.5, -.45, .35), (.5, .45, .7))], 337),
    "cracked_earth": (cracked_earth, None, 347),
    "cobble_patch": (lambda mb, R: cobble_path(mb, R, 1.45, 1.05, .34, 16), None, 349),
    "cobble_strip": (lambda mb, R: cobble_path(mb, R, 1.5, .46, .29, 10), None, 353),
    "turf_edge": (turf_edge, [((-1.5, -.28, 0), (1.5, .32, .2))], 359),
    "curb_blocks": (curb_blocks, [((-1.5, -.2, 0), (1.5, .2, .17))], 367),
    "beam_wall": (beam_wall, [((-1.55, -.25, 0), (1.55, .25, .92)), ((-1.03, -.42, 0), (-.81, -.2, 1.22))], 373),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "rocks_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
finish_pieces(OUT)
