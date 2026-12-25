"""Pezzi della strada d'accesso al borgo sul colle (Hollow Plains), in Blender, zero crediti (D-055).
Uso: python hollow_plains_roadside.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy, piu' numpy e pillow)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive, materiali, atlante ed export sono quelli di hollow_plains_house_kit.py (letto, non modificato), quindi i
GLB leggono lo stesso atlante condiviso di hp_house_kit: nessuna texture nuova. Superficie 0 erba, superficie 1 tutto il
resto. Moduli lungo X, Z in alto, -Y davanti (per il bordo strada: -Y e' la carreggiata). Misure in roadside_stats.json."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.abspath(f"{HERE}/../../assets/art/3d/environments/hollow_plains")
ARGS = sys.argv[1:]
OUT = os.path.abspath(ARGS[0]) if ARGS else ENV
ONLY = ARGS[1:]
SRC = open(f"{HERE}/hollow_plains_house_kit.py", encoding="utf-8").read()
K = {"__name__": "house_kit"}
sys.argv = ["kit", f"{ENV}/hp_house_kit", OUT]
exec(compile(SRC[:SRC.index('FAST = "--fast"')], "house_kit", "exec"), K)
bpy.ops.wm.read_factory_settings(use_empty=True)
K["MATS"] = K["materials"]()
MB, LodCfg, uv, n3, lerp, tri_wave = (K[k] for k in ("MB", "LodCfg", "uv", "n3", "lerp", "tri_wave"))
log, plank, blade = K["log"], K["plank"], K["blade"]
STONES, BLADES, TURF, DARK = K["STONES"], K["BLADES"], K["TURF"], K["DARK"]
LOD = 0

# tinte lineari moltiplicate sulla pietra crema dell'atlante
PALE = (1.0, .97, .92)
GREY = (.80, .76, .72)
OCHRE = (.96, .80, .60)
# strati delle pareti del piano (colori "cliffs" di hollow_plains_dressing.json: chiaro, medio, scuro, rosato)
BEDS = [(1.0, .86, .72), (.82, .55, .42), (.95, .68, .46), (.62, .42, .37), (.98, .76, .64), (.74, .50, .36)]


def cube_sphere(n):
    """Sfera a griglia cubica con vertici condivisi: (direzioni, facce a quattro lati)."""
    ids, pts, faces = {}, [], []
    for axis in range(3):
        a, b = (axis + 1) % 3, (axis + 2) % 3
        for side in (-1, 1):
            grid = []
            for j in range(n + 1):
                row = []
                for i in range(n + 1):
                    p = [0.0] * 3
                    p[axis] = side
                    p[a] = -1 + 2 * i / n
                    p[b] = -1 + 2 * j / n
                    key = tuple(round(q, 5) for q in p)
                    if key not in ids:
                        ids[key] = len(pts)
                        pts.append(Vector(p))
                    row.append(ids[key])
                grid.append(row)
            for j in range(n):
                for i in range(n):
                    f = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
                    faces.append(f if side > 0 else f[::-1])
    return pts, faces


def rock(mb, R, c, size, tint=PALE, sq=3.2, chips=7, rough=.07, rot=None, n=(8, 4, 2),
         period=1.1, ground=None, region=None, turf=0.0):
    """Pietra scalpellata: c = centro, size = misure piene. Piani di taglio danno le facce nette, il rumore le
    rompe; la base si scurisce verso `ground`. turf > 0: le facce verso l'alto prendono la zolla erbosa."""
    dirs, faces = cube_sphere(n[LOD])
    sd = R.uniform(0, 90)
    r = region or R.choice(STONES)
    cuts = []
    for _ in range(chips):
        d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.7, 1))).normalized()
        cuts.append((d, R.uniform(.70, .93)))
    shade = R.uniform(.88, 1.0)
    off = R.uniform(0, 4)
    M = Matrix.Translation(Vector(c)) @ (rot or Matrix())
    hs = Vector(size) / 2
    local, world, cols = [], [], []
    for d in dirs:
        k = sum(abs(q) ** sq for q in d) ** (-1 / sq)
        p = d * k
        for cn, off_ in cuts:
            reach = off_ * sum(abs(q) ** (sq / (sq - 1)) for q in cn) ** ((sq - 1) / sq)
            over = p.dot(cn) - reach
            if over > 0:
                p = p - cn * over
        q = p * (1 + rough * 1.5 * n3(d, 1.7, sd) + rough * .8 * n3(d, 4.1, sd) + rough * .5 * n3(d, 8.3, sd))
        v = Vector((q.x * hs.x, q.y * hs.y, q.z * hs.z))
        local.append(v)
        w = M @ v
        world.append(w)
        t = shade * (1 + .10 * n3(w, 2.2, sd))
        if ground is not None:
            t *= lerp(.52, 1, min(1, max(0, (w.z - ground) / .22)))
        t *= lerp(.78, 1, min(1, max(0, (d.z + .7) / .9)))
        cols.append(tuple(min(1, t * j) for j in tint))
    rm = M.to_3x3()
    groups = {False: ([], []), True: ([], [])}
    for f in faces:
        pp = [local[i] for i in f]
        nrm = (pp[2] - pp[0]).cross(pp[3] - pp[1])
        up = turf > 0 and (rm @ nrm).normalized().z > 1 - turf
        ax = max(range(3), key=lambda i: abs(nrm[i]))
        a, b = [i for i in range(3) if i != ax]
        if up:
            us = [uv(TURF, tri_wave((world[i].x + off) / 1.6), tri_wave(world[i].y / 1.1)) for i in f]
        else:
            us = [uv(r, tri_wave((local[i][a] + off) / period), tri_wave((local[i][b] + off * .7) / period))
                  for i in f]
        groups[up][0].append(f)
        groups[up][1].append(us)
    for up, (fs, uss) in groups.items():
        if not fs:
            continue
        used = sorted({i for f in fs for i in f})
        at = {v: k for k, v in enumerate(used)}
        nf = [tuple(at[i] for i in f) for f in fs]
        table = {(k, at[i]): uss[k][q] for k, f in enumerate(fs) for q, i in enumerate(f)}
        col = [(.92, .85, .72) if up else cols[i] for i in used]
        mb.add([world[i] for i in used], nf, lambda fi, i, t=table: t[(fi, i)], col)


def tuft(mb, R, x, y, z=-.02, count=(18, 7, 3), h=(.10, .30), spread=.07, kinds=(0, 1, 1, 3)):
    """Ciuffo d'erba secca; i fili hanno semi propri cosi' i LOD restano coerenti."""
    r = random.Random(R.random())
    for _ in range(count[LOD]):
        blade(mb, r, (x + r.gauss(0, spread), y + r.gauss(0, spread), z), r.uniform(*h),
              .016 * (1, 2.1, 3.6)[LOD], r.uniform(.2, .75), r.uniform(0, 6.28), r.choice(kinds), .6)


def pebbles(mb, R, count, box, z=0.0, tint=GREY):
    """Sassi piccoli sparsi nel rettangolo box = (x0, x1, y0, y1)."""
    for i in range(count):
        x, y, s = R.uniform(box[0], box[1]), R.uniform(box[2], box[3]), R.uniform(.05, .13)
        r = random.Random(R.random())
        if LOD == 2 or (LOD == 1 and i % 3):
            continue
        rock(mb, r, (x, y, z + s * .12), (s * 1.4, s, s * .6), tint, chips=3, n=(3, 2, 2), ground=z - .02)


# ---------- 1. bordo della strada infossata, modulo di 3 m
def kerb(mb, R, variant):
    x = -1.5
    while x < 1.45:
        w = R.uniform(.24, .58)
        w = 1.5 - x if 1.5 - x - w < .22 else w
        tall = R.random() < (.30 if variant else .18)
        h = R.uniform(.36, .48) if tall else R.uniform(.22, .34)
        d = R.uniform(.24, .40)
        y = .035 * math.sin(x * 3.1 + variant) + R.uniform(-.05, .05)
        rot = (Matrix.Rotation(R.uniform(-.22, .22), 4, 'Z') @ Matrix.Rotation(R.uniform(-.16, .16), 4, 'Y')
               @ Matrix.Rotation(R.uniform(-.20, .06), 4, 'X'))
        tint = R.choice((PALE, PALE, GREY, OCHRE))
        rock(mb, random.Random(R.random()), (x + w / 2, y, h * .5 - .13), (w * 1.02, d, h), tint,
             sq=3.6, chips=6, rot=rot, ground=0.0, n=(7, 4, 2), period=.6)
        if R.random() < (.55 if variant else .30):                       # seconda pietra dietro, piu' bassa
            rock(mb, random.Random(R.random()), (x + w * .5 + R.uniform(-.1, .1), y + d * .72, .03),
                 (w * .7, d * .8, .18), GREY, chips=5, ground=0.0, n=(5, 3, 2), period=.5,
                 rot=Matrix.Rotation(R.uniform(-.6, .6), 4, 'Z'))
        x += w
    pebbles(mb, R, 22, (-1.45, 1.45, -.42, -.14))
    for i in range(13):                                                    # erba sul lato del campo
        px = -1.4 + i * .233 + R.uniform(-.08, .08)
        tuft(mb, R, px, R.uniform(.20, .34), count=(15, 6, 3), h=(.14, .38))
        if i % 3 == 1:
            tuft(mb, R, px + .1, R.uniform(-.20, -.12), count=(6, 3, 1), h=(.05, .13), spread=.04)


# ---------- 2. ometto di pietre e cippo scolpito
def cairn(mb, R):
    z = -.10
    for i, (w, h) in enumerate(((.95, .30), (.76, .22), (.66, .21), (.50, .17), (.40, .19), (.27, .13), (.17, .15))):
        rot = (Matrix.Rotation(R.uniform(-3, 3), 4, 'Z') @ Matrix.Rotation(R.uniform(-.09, .09), 4, 'Y')
               @ Matrix.Rotation(R.uniform(-.09, .09), 4, 'X'))
        rock(mb, random.Random(R.random()), (R.uniform(-.04, .04), R.uniform(-.04, .04), z + h / 2),
             (w, w * R.uniform(.68, .86), h * 1.12), (PALE, OCHRE, GREY, PALE)[i % 4], sq=3.4, chips=7,
             rot=rot, ground=0.0, n=(8, 4, 2), period=.7)
        z += h * .93
    for a, d, s in ((.3, .62, .36), (2.2, .60, .28), (3.9, .66, .22), (5.1, .55, .30)):
        rock(mb, random.Random(R.random()), (d * math.cos(a), d * math.sin(a), s * .15), (s, s * .8, s * .6),
             GREY, ground=0.0, n=(5, 3, 2), period=.6)
    pebbles(mb, R, 16, (-.8, .8, -.8, .8))
    for i in range(16):
        a = i * .3927 + R.uniform(-.2, .2)
        d = R.uniform(.50, .78)
        tuft(mb, R, d * math.cos(a), d * math.sin(a), h=(.10, .34))


def groove(mb, pts, y, width=.022):
    """Solco inciso: nastro scuro appena davanti alla faccia del cippo, pts = punti (x, z)."""
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        d = Vector((x1 - x0, 0, z1 - z0)).normalized()
        s = Vector((-d.z, 0, d.x)) * width / 2
        a, b = Vector((x0, y(z0), z0)) - d * .006, Vector((x1, y(z1), z1)) + d * .006
        q = [a - s, b - s, b + s, a + s]
        if (q[1] - q[0]).cross(q[3] - q[0]).y > 0:
            q = q[::-1]
        r = STONES[3]
        mb.add(q, [(0, 1, 2, 3)], [uv(r, .4, .4), uv(r, .6, .4), uv(r, .6, .6), uv(r, .4, .6)],
               [(.30, .21, .16)] * 4, smooth=False)
        lip = [p + Vector((0, -.001, -.012)) for p in (q[0], q[1])]
        lq = [lip[0], lip[1], q[1] + Vector((0, -.001, 0)), q[0] + Vector((0, -.001, 0))]
        if (lq[1] - lq[0]).cross(lq[3] - lq[0]).y > 0:
            lq = lq[::-1]
        mb.add(lq, [(0, 1, 2, 3)], [uv(r, .4, .4), uv(r, .6, .4), uv(r, .6, .6), uv(r, .4, .6)],
               [(1.0, .97, .9)] * 4, smooth=False)


def milestone(mb, R):
    """Cippo di arenaria con testa tonda; segni incisi astratti (spirale e tacche), senza scritte."""
    sec = []                                                                # (z, mezza larghezza, mezzo spessore)
    for z, w, d in ((-.35, .27, .17), (0, .26, .165), (.30, .245, .155), (.62, .23, .145), (.86, .22, .14),
                    (1.00, .195, .13), (1.10, .15, .11), (1.17, .085, .08), (1.195, .0, .045)):
        sec.append((z, w, d))
    n = (32, 16, 8)[LOD]
    vs, cs = [], []
    for z, w, d in sec:
        for i in range(n):
            a = 2 * math.pi * i / n
            ca, sa = math.cos(a), math.sin(a)
            k = (abs(ca) ** 5 + abs(sa) ** 5) ** (-1 / 5)
            p = Vector((w * k * ca, d * k * sa, z))
            front = sa < -.55                                               # faccia anteriore quasi piana, per i solchi
            wob = (.004 if front else .024) * n3((p.x * 2, p.y * 2, z * 2), 2.6, 5)
            vs.append(Vector((p.x * (1 + wob * 3), p.y + (wob if sa > 0 else -wob) * .5, z)))
            t = lerp(.55, 1, min(1, max(0, z / .25))) * (1 + .09 * n3(p, 4, 9))
            cs.append(tuple(min(1, t * j) for j in (1.0, .93, .84)))
    fs, uvs = [], []
    r = STONES[5]
    for q in range(len(sec) - 1):
        for i in range(n):
            f = (q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i)
            fs.append(f)
            flat = abs(math.sin(2 * math.pi * (i + .5) / n)) > .7
            uvs.append([uv(r, tri_wave((vs[v].x if flat else vs[v].y) / .7 + .5), tri_wave(vs[v].z / .7)) for v in f])
    table = {(k, v): uvs[k][j] for k, f in enumerate(fs) for j, v in enumerate(f)}
    mb.add(vs, fs, lambda fi, i: table[(fi, i)], cs)
    if LOD < 2:
        def face(z):
            for (z0, _, d0), (z1, _, d1) in zip(sec, sec[1:]):
                if z0 <= z <= z1:
                    return -lerp(d0, d1, (z - z0) / (z1 - z0)) - .010
            return -.155
        turns, steps = 2.3, (44, 18)[LOD]
        spiral = []
        for i in range(steps + 1):
            t = i / steps
            a, rad = t * turns * 2 * math.pi, .012 + .095 * t
            spiral.append((rad * math.cos(a), .82 + rad * math.sin(a)))
        groove(mb, spiral, face)
        for k in range(3):
            z = .56 - k * .095
            groove(mb, [(-.10, z - .045), (0, z), (.10, z - .045)], face, .028)
        groove(mb, [(-.15, .22), (.15, .22)], face, .024)
    for x, y, s in ((-.34, -.08, .28), (.35, .05, .34), (.10, .26, .22), (-.18, -.28, .15)):
        rock(mb, random.Random(R.random()), (x, y, s * .16), (s, s * .85, s * .65), GREY, ground=0.0,
             n=(5, 3, 2), period=.5)
    pebbles(mb, R, 14, (-.6, .6, -.55, .5))
    for i in range(14):
        a = i * .449 + R.uniform(-.2, .2)
        d = R.uniform(.34, .58)
        y = d * math.sin(a)
        tuft(mb, R, d * math.cos(a), y, h=(.08, .18) if y < -.15 else (.14, .36))


# ---------- 3. grano maturo, zolla di 2 x 2 m
def ear(mb, p, d, length, width, k, crossed):
    """Spiga: corpo a fuso (due nastri a rombo incrociati, o uno solo da lontano)."""
    r = BLADES[k]
    side = d.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
    other = d.cross(side).normalized()
    for s in ((side, other) if crossed else (side,)):
        s = s * width / 2
        pts = [p, p + d * length * .42 + s, p + d * length, p + d * length * .42 - s]
        mb.add(pts, [(0, 1, 2, 3)], [uv(r, .5, .66), uv(r, .95, .85), uv(r, .5, 1.0), uv(r, .05, .80)],
               [.9, 1.0, 1.0, .85], mat=1)


def stalk(mb, p, top, width, k):
    """Gambo: nastro sottile a due tratti, piu' scuro alla radice."""
    r = BLADES[k]
    axis = (top - p).normalized()
    s = axis.cross(Vector((math.cos(p.x * 37), math.sin(p.x * 37), 0))).normalized() * width / 2
    mid = p.lerp(top, .55) - Vector(((top.x - p.x) * .2, (top.y - p.y) * .2, 0))
    if LOD:
        mb.add([p - s * 1.6, p + s * 1.6, top], [(0, 1, 2)], [uv(r, 0, .08), uv(r, 1, .08), uv(r, .5, .78)],
               [.6, .6, 1.0], mat=1)
        return
    mb.add([p - s, p + s, mid + s * .8, mid - s * .8, top + s * .4, top - s * .4],
           [(0, 1, 2, 3), (3, 2, 4, 5)],
           [uv(r, 0, .06), uv(r, 1, .06), uv(r, .9, .45), uv(r, .1, .45), uv(r, .8, .80), uv(r, .2, .80)],
           [.55, .55, .85, .85, 1.0, 1.0], mat=1)


def flag(mb, p, top, k):
    r = BLADES[k]
    s = Vector((math.cos(p.x * 37), math.sin(p.x * 37), 0))
    low = p.lerp(top, .72)
    mb.add([p - s * .022, p + s * .022, low + s * .048, top + (top - p) * .12, low - s * .048],
           [(0, 1, 2, 4), (4, 2, 3)],
           [uv(r, .1, .10), uv(r, .9, .10), uv(r, .95, .85), uv(r, .5, 1), uv(r, .05, .80)],
           [.7, .7, 1.0, 1.0, .9], mat=1)


def wheat(mb, R, variant):
    """Grano in piedi: variante 0 fitto e dritto, 1 piegato dal vento."""
    global BLADES                                     # le colonne d'erba dell'atlante sono verde-grigie:
    grass, BLADES = BLADES, [K["rect"](320 * k + 64, 3200, 128, 768) for k in range(4)]   # il grano usa la paglia
    total = (380, 170, 120)[LOD]
    wind = Vector((.34, .12, 0)) if variant else Vector((.06, -.03, 0))
    r = random.Random(R.random())
    spots = []
    side = int(math.ceil(math.sqrt(380)))
    for i in range(side):
        for j in range(side):
            x = -1 + 2 * (i + r.uniform(.05, .95)) / side
            y = -1 + 2 * (j + r.uniform(.05, .95)) / side
            spots.append((x * 1.04, y * 1.04, r.random(), r.random(), r.random(), r.random(), r.random()))
    r.shuffle(spots)
    for i, (x, y, a, b, c, d_, e) in enumerate(spots[:total]):
        h = .62 + .24 * a + .10 * n3((x, y, variant), 1.6, 3)
        edge = max(abs(x), abs(y))
        h *= 1 - .22 * max(0, edge - .7) / .3
        lean = Vector((math.cos(b * 6.28), math.sin(b * 6.28), 0)) * (.03 + .09 * c) + wind * (.6 + .6 * d_)
        p = Vector((x, y, -.03))
        top = p + Vector((lean.x * h, lean.y * h, h))
        k = 3 if e < .62 else 1
        wide = (1.0, 2.1, 3.6)[LOD]
        if LOD == 2:                                  # da lontano: gambo e spiga in una sagoma sola (3 triangoli)
            flag(mb, p, top, k)
            continue
        stalk(mb, p, top, .011 * wide, k)
        d = Vector((lean.x * 1.8, lean.y * 1.8, 1 - .5 * c)).normalized()
        ear(mb, top - d * .01, d, .12 + .04 * d_, .032 * (1.0, 1.8, 2.8)[LOD], 3 if e < .8 else 1, LOD == 0)
        if LOD == 0:                                                        # reste
            for q in (-1, 0, 1):
                base = top + d * .075
                off = Vector((q * .035 * math.cos(b * 9), q * .035 * math.sin(b * 9), 0))
                tip = base + d * (.13 - .02 * abs(q)) + off
                s = off.orthogonal().normalized() * .0022 if off.length > 0 else Vector((.0022, 0, 0))
                mb.add([base - s, base + s, tip], [(0, 1, 2)],
                       [uv(BLADES[3], 0, .8), uv(BLADES[3], 1, .8), uv(BLADES[3], .5, 1)], [.9, .9, 1.0], mat=1)
    under = (230, 90, 40)[LOD]                                             # foglie secche che chiudono il piede
    for i, (x, y, a, b, c, d_, e) in enumerate(spots[:under]):
        blade(mb, random.Random(int(e * 1e9)), (x + (c - .5) * .12, y + (d_ - .5) * .12, -.04), .24 + .26 * a,
              (.028, .060, .16)[LOD], .25 + .5 * b, a * 6.28, (1, 3, 1, 0)[i % 4], .55)
    for x, y in ((-.55, .4), (.45, -.5), (.1, .15), (-.3, -.65), (.7, .6)):       # zolle di terra ai piedi
        rock(mb, random.Random(R.random()), (x, y, -.015), (.26, .2, .09), (.55, .36, .22), chips=2,
             n=(2, 2, 2), period=.4)


    BLADES = grass


# ---------- 4. affioramenti di arenaria stratificata

def outcrop(mb, R, beds, turf_top=True):
    """beds = [(z, spessore, centro x, centro y, larghezza, profondita', tinta)] dal basso."""
    for i, (z, t, cx, cy, w, d, tint) in enumerate(beds):
        parts = max(1, int(round(w / R.uniform(1.3, 2.2))))
        cuts = [0.0] + sorted((k + R.uniform(-.22, .22)) / parts for k in range(1, parts)) + [1.0]
        for u0, u1 in zip(cuts, cuts[1:]):
            bw = (u1 - u0) * w
            bx = cx - w / 2 + (u0 + u1) / 2 * w
            end = 1 - .28 * abs((u0 + u1) - 1)
            bd = d * end * R.uniform(.86, 1.08)
            rot = (Matrix.Rotation(R.uniform(-.14, .14), 4, 'Z') @ Matrix.Rotation(R.uniform(-.035, .035), 4, 'Y')
                   @ Matrix.Rotation(R.uniform(-.035, .035), 4, 'X'))
            shade = R.uniform(.9, 1.05)
            col = tuple(min(1, shade * j) for j in tint)
            top = i == len(beds) - 1
            # corpo del banco e lamina sporgente: danno la linea degli strati
            rock(mb, random.Random(R.random()), (bx, cy + R.uniform(-.12, .12), z + t / 2),
                 (bw * 1.10, bd, t * 1.16), col, sq=6.0, chips=8, rough=.075, rot=rot, n=(9, 5, 3), period=1.3,
                 ground=0.0, turf=.14 if top and turf_top else 0.0)
            lip = R.random()
            if lip < .75:
                col2 = tuple(min(1, j * (1.08 if lip < .4 else .80)) for j in col)
                rock(mb, random.Random(R.random()), (bx + R.uniform(-.1, .1), cy - .03, z + t * R.uniform(.55, .9)),
                     (bw * R.uniform(.9, 1.14), bd * R.uniform(1.04, 1.14), t * R.uniform(.20, .32)), col2,
                     sq=4.5, chips=7, rough=.09, rot=rot, n=(8, 4, 2), period=1.0)


def outcrop_dress(mb, R, rx, ry, tops, fallen):
    for k in range(fallen):
        a = R.uniform(0, 6.28)
        s = R.uniform(.28, .75)
        rock(mb, random.Random(R.random()), ((rx + .15) * math.cos(a), (ry + .15) * math.sin(a), s * .16),
             (s * 1.2, s * .9, s * .62), BEDS[(0, 1, 2, 4)[k % 4]], sq=4.0, ground=0.0, n=(6, 3, 2), period=.8,
             rot=Matrix.Rotation(R.uniform(-3, 3), 4, 'Z') @ Matrix.Rotation(R.uniform(-.3, .3), 4, 'X'))
    pebbles(mb, R, 26, (-rx - .6, rx + .6, -ry - .6, ry + .3), tint=BEDS[0])
    for k in range(34):
        a = k * .1848 + R.uniform(-.08, .08)
        tuft(mb, R, (rx + .12) * math.cos(a) + R.uniform(-.15, .15), (ry + .12) * math.sin(a) + R.uniform(-.15, .15),
             count=(16, 6, 3), h=(.14, .42), spread=.09)
    for x, y, z, w, d in tops:                                             # erba sulle cenge
        for _ in range(int(w * d * 9)):
            tuft(mb, R, x + R.uniform(-w / 2, w / 2), y + R.uniform(-d / 2, d / 2), z, count=(12, 5, 2),
                 h=(.10, .30), spread=.07)


def outcrop_a(mb, R):
    """Banco lungo e basso, circa 5 x 2,8 x 2,3 m."""
    outcrop(mb, R, [(-.45, .95, 0, 0, 4.7, 2.5, BEDS[1]), (.40, .42, -.15, .08, 4.3, 2.2, BEDS[3]),
                    (.76, .66, -.35, .12, 3.7, 2.0, BEDS[0]), (1.36, .34, -.60, .18, 2.9, 1.7, BEDS[5]),
                    (1.62, .58, -.75, .22, 2.4, 1.5, BEDS[4])])
    outcrop(mb, R, [(-.35, .70, 2.05, -.35, 1.5, 1.6, BEDS[2]), (.30, .48, 2.0, -.25, 1.2, 1.3, BEDS[0])])
    outcrop_dress(mb, R, 2.55, 1.30, [(-.75, .22, 2.14, 1.8, 1.0), (1.2, .1, 1.34, .9, 1.2), (2.0, -.25, .76, .8, .8)], 9)


def outcrop_b(mb, R):
    """Pinnacolo a mensole, circa 3,2 x 2,8 x 4,3 m."""
    outcrop(mb, R, [(-.45, 1.00, 0, 0, 3.1, 2.6, BEDS[1]), (.46, .40, .05, 0, 2.6, 2.2, BEDS[3]),
                    (.80, .80, -.08, .05, 2.4, 2.0, BEDS[2]), (1.54, .30, -.05, 0, 1.9, 1.6, BEDS[5]),
                    (1.78, .82, -.15, .05, 2.0, 1.7, BEDS[0]), (2.54, .34, -.20, .08, 1.5, 1.3, BEDS[3]),
                    (2.82, .66, -.25, .05, 1.8, 1.55, BEDS[4]), (3.42, .50, -.30, .08, 2.15, 1.8, BEDS[0])])
    outcrop(mb, R, [(-.35, .80, 1.55, -.55, 1.3, 1.2, BEDS[2]), (.40, .55, 1.5, -.45, 1.0, 1.0, BEDS[4])])
    outcrop(mb, R, [(-.40, .90, -1.35, .15, 1.7, 1.8, BEDS[1]), (.46, .42, -1.30, .20, 1.45, 1.5, BEDS[3]),
                    (.84, .72, -1.20, .25, 1.30, 1.35, BEDS[0]), (1.52, .34, -1.05, .28, 1.05, 1.1, BEDS[5]),
                    (1.82, .48, -.95, .30, .90, .95, BEDS[2])])
    outcrop(mb, R, [(-.35, .85, .55, .85, 1.6, 1.2, BEDS[0]), (.46, .60, .45, .75, 1.3, 1.0, BEDS[5]),
                    (1.02, .55, .35, .65, 1.0, .85, BEDS[4])])
    outcrop_dress(mb, R, 2.15, 1.55, [(-.3, .08, 3.88, 1.5, 1.2), (1.5, -.45, .93, .7, .7), (-1.0, .3, 2.28, .7, .7),
                                      (.35, .7, 1.55, .7, .5)], 9)


# ---------- 5. cancello di campo in un tratto di muro a secco
def field_gate(mb, R):
    for s in (-1, 1):
        r = random.Random(R.random())
        K["C"] = LodCfg(min(LOD, 1))                  # il muro a LOD2 si sfalda: tiene il dettaglio del LOD1
        wall = K["wall_ruin"](r, (.92, .98, .90, .70) if s > 0 else (.74, .90, .96, .92), 1.5, .24, True)
        K["C"] = LodCfg(LOD)
        shift = Vector((-2.52 if s < 0 else 1.02, -K["TH"] / 2, 0))
        base = len(mb.v)
        mb.v += [v + shift for v in wall.v]
        mb.f += [[base + i for i in f] for f in wall.f]
        mb.uv += wall.uv
        mb.c += wall.c
        mb.m += wall.m
        mb.sm += wall.sm
        # stipite: due conci squadrati e un cappello
        for z, w, h in ((.24, .42, .62), (.80, .38, .56), (1.17, .34, .24), (1.34, .50, .16)):
            rock(mb, random.Random(R.random()), (s * 1.05, 0, z), (w, w * 1.08, h), PALE if z < 1.3 else OCHRE, sq=6, chips=4,
                 rough=.05, ground=0.0, n=(7, 4, 2), period=.6,
                 rot=Matrix.Rotation(R.uniform(-.08, .08), 4, 'Z'))
    r = random.Random(R.random())
    for x, ht in ((-.80, 1.18), (.80, 1.06)):                              # montanti del battente
        log(mb, r, (x, 0, .10), (x, 0, ht), .052, .046, wob=.12)
    for z, th in ((.24, .10), (.45, .09), (.66, .09), (.95, .12)):
        plank(mb, r, (0, 0, z), (1.66, .045, th * .9), Matrix.Rotation(r.uniform(-.012, .012), 4, 'Y'))
    ang = math.atan2(.66, 1.56)
    plank(mb, r, (0, -.040, .60), (math.hypot(1.56, .66), .035, .085), Matrix.Rotation(-ang, 4, 'Y'))
    plank(mb, r, (0, -.040, .62), (.075, .035, .80), long=2)
    for z in (.30, .90):                                                   # cardini di ferro e chiodi
        q = [(-.93, -.062, z - .022), (-.56, -.062, z - .022), (-.56, -.062, z + .022), (-.93, -.062, z + .022)]
        K["quad"](mb, q, K["IRON"], .9)
    for i in range(9):
        tuft(mb, R, (-1) ** i * R.uniform(.95, 2.45), -.34 if i % 3 else .34, h=(.12, .34))
    for x in (-.9, .9, -2.4, 2.4):
        tuft(mb, R, x, -.30, h=(.14, .36))
    pebbles(mb, R, 18, (-2.4, 2.4, -.6, .6))


# nome: (funzione, scatole di collisione (min, max), seme)
exec(compile(open(f"{HERE}/hollow_plains_sandstone.py", encoding="utf-8").read(), "hollow_plains_sandstone.py", "exec"),
     globals())
PIECES = {
    "kerb_stones_a": (lambda mb, R: kerb(mb, R, 0), None, 11),
    "kerb_stones_b": (lambda mb, R: kerb(mb, R, 1), None, 29),
    "waymark_cairn": (cairn, [((-.42, -.36, 0), (.42, .36, .70)), ((-.20, -.18, .70), (.20, .18, 1.20))], 5),
    "milestone": (milestone, [((-.25, -.17, 0), (.25, .17, 1.18))], 7),
    "wheat_clump_a": (lambda mb, R: wheat(mb, R, 0), None, 41),
    "wheat_clump_b": (lambda mb, R: wheat(mb, R, 1), None, 57),
    "outcrop_a": (ochre(outcrop_a), [((-2.3, -1.15, 0), (2.2, 1.2, .80)), ((-2.0, -.75, .80), (1.1, 1.1, 1.40)),
                              ((-1.9, -.5, 1.40), (.4, 1.0, 2.15)), ((1.4, -1.1, 0), (2.7, .4, .75))], 13),
    "outcrop_b": (ochre(outcrop_b), [((-1.45, -1.2, 0), (1.45, 1.2, .85)), ((-1.2, -.95, .85), (1.05, 1.0, 2.55)),
                              ((-1.2, -.8, 2.55), (.8, .9, 3.90)), ((.95, -1.1, 0), (2.15, .0, .92)), ((-2.2, -.7, 0), (-1.2, 1.0, 2.2))], 19),
    "field_gate": (field_gate, [((-2.5, -.24, 0), (-1.2, .24, .95)), ((1.2, -.24, 0), (2.5, .24, .95)),
                                ((-1.28, -.23, 0), (-.85, .23, 1.40)), ((.85, -.23, 0), (1.28, .23, 1.40)),
                                ((-.85, -.07, 0), (.85, .07, 1.02))], 23),
}


def build(name, fn, seed, lod, col):
    global LOD
    LOD = lod
    K["C"] = LodCfg(lod)
    mb = MB()
    fn(mb, random.Random(seed))
    o = mb.obj(name + ("" if not lod else f"_LOD{lod}"), col)
    o.data.set_sharp_from_angle(angle=math.radians(38))
    assert any(p.material_index == 1 for p in o.data.polygons), name       # vedi patch(): l'erba va per prima
    return o


# patch() ed export() del kit: atlante condiviso al posto delle immagini incorporate
K["OUT"] = OUT
tail = SRC[SRC.index("import struct\ndef patch"):SRC.index("for v, (L, door, places) in HOUSES.items():\n    os.makedirs")]
K["tempfile"] = __import__("tempfile")
exec(compile(tail, "house_kit_export", "exec"), K)
scene_col = bpy.context.scene.collection
os.makedirs(OUT, exist_ok=True)
stats_path = f"{ENV}/roadside_stats.json" if OUT == ENV else f"{OUT}/roadside_stats.json"
stats = json.load(open(stats_path)) if os.path.exists(stats_path) else {}
for name, (fn, boxes, seed) in PIECES.items():
    if ONLY and name not in ONLY:
        continue
    os.makedirs(f"{OUT}/{name}", exist_ok=True)
    entry = {"triangoli": []}
    for lod in (0, 1, 2):
        o = build(name, fn, seed, lod, scene_col)
        bpy.context.view_layer.update()
        entry["triangoli"].append(sum(len(p.vertices) - 2 for p in o.data.polygons))
        if lod == 0:
            box = [Vector(c) for c in o.bound_box]
            lo = [min(v[i] for v in box) for i in range(3)]
            hi = [max(v[i] for v in box) for i in range(3)]
            # ingombro in Godot: larghezza X, altezza sopra terra, profondita' Z
            entry["misure_m"] = [round(hi[0] - lo[0], 2), round(hi[2], 2), round(hi[1] - lo[1], 2)]
        K["export"](o, f"{OUT}/{name}/{name}{'' if not lod else f'_LOD{lod}'}.glb")
        bpy.data.objects.remove(o)
    if boxes:
        vs, fs = [], []
        for a, b in boxes:
            k = len(vs)
            vs.extend((x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2]))
            fs.extend(tuple(k + i for i in f) for f in
                      ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)))
        me = bpy.data.meshes.new(name + "_col-colonly")
        me.from_pydata(vs, [], fs)
        c = bpy.data.objects.new(name + "_col-colonly", me)
        scene_col.objects.link(c)
        K["export"](c, f"{OUT}/{name}/{name}_collision.glb", False)
        bpy.data.objects.remove(c)
    stats[name] = entry
    print(name, entry, flush=True)
json.dump(stats, open(stats_path, "w"), indent=1)
if os.path.basename(__file__) == "hollow_plains_roadside.py":      # gli altri generatori leggono questa coda e fanno da se'
    finish_pieces(OUT)
