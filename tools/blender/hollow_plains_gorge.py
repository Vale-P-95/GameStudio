"""Gola di arenaria con le case nella roccia (tavola concept 134), in Blender, zero crediti (D-055):
parete a tre quote con grotte ad arco, ballatoi di assi, scale a pioli, teli appesi; arco naturale lontano.
Uso: python hollow_plains_gorge.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in gorge_stats.json."""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())
TURF = K["TURF"]
exec(compile(open(f"{HERE}/hollow_plains_sandstone.py", encoding="utf-8").read(), "hollow_plains_sandstone.py", "exec"),
     globals())
sys.path.insert(0, f"{HERE}/rocks")
import make_strata as strata  # noqa: E402

HALF, FLOOR1, FLOOR2 = 23.0, 5.2, 10.2
BEDS_WALL = Beds(151, -2.6, 20.0, width=2 * HALF)
CREAM, SALMON, RED = (1.0, .90, .72), (1.0, .72, .52), (.84, .52, .40)
LINEN, BLUE = (1.0, .95, .80), (.50, .62, .82)
# aperture: (centro x, quota del pavimento, mezza larghezza, altezza, focolare acceso)
CAVES = ((-15.5, 0.0, 1.8, 3.4, False), (-6.0, 0.0, 3.0, 4.4, False), (6.5, 0.0, 1.6, 3.3, False),
         (15.0, 0.0, 2.0, 3.6, False),
         (-13.0, FLOOR1, 1.5, 3.0, False), (0.5, FLOOR1, 3.6, 4.2, True), (10.0, FLOOR1, 1.6, 3.2, False),
         (15.5, FLOOR1, 1.3, 2.8, False),
         (-7.0, FLOOR2, 1.9, 3.1, False), (2.0, FLOOR2, .9, 1.9, False), (8.0, FLOOR2, 1.1, 2.4, False))


def crest(x):
    """Quota del ciglio: piu' alta al centro destra, scende a terra ai due capi."""
    u = min(1.0, abs(x) / HALF)
    end = 1 - u ** 6
    return (13.6 + 2.6 * n3(Vector((x / 9, 0, 0)), 1.0, 5.0) + (2.0 if 3 < x < 18 else 0.0)) * end


def front(x, z):
    """y della parete (negativa = sporge): tre gradoni, masse tonde e fessure verticali."""
    step = -3.2 if z < FLOOR1 else (-.6 if z < FLOOR2 else 2.0)
    bulge = -1.5 * abs(n3(Vector((x / 4.6, z / 7.5, 0)), 1.0, 2.0)) + .55 * n3(Vector((x / 1.9, z / 1.6, 0)), 1.0, 8.0)
    calm = max([min(1.0, max(0.0, 1.0 + arch(x, z, c) / 1.4)) for c in CAVES] + [0.0])
    bulge *= 1.0 - .75 * calm                              # attorno alle grotte la roccia e' spianata
    return step + bulge + 9.0 * (abs(x) / HALF) ** 5


def arch(x, z, cave):
    """Quanto il punto sta dentro l'apertura (m): positivo dentro, negativo fuori."""
    cx, z0, half, high, _ = cave
    if z < z0 - .05:
        return -(z0 - z)
    spring = z0 + high - half * .85
    if z <= spring:
        return half - abs(x - cx)
    return half - math.hypot(x - cx, (z - spring) / .85)


# ---------- la roccia: un solo corpo scolpito come campo di distanze, a strati, con le funzioni di rocks/make_strata.py
WALL_LOW, WALL_HIGH = (-HALF - .4, -7.6, -1.2), (HALF + .4, 20.4, 19.4)
CELL = np.array([.13, .13, .0625])                              # celle basse: servono gli strati sottili
WALL_TRIANGLES = (82000, 20600)
DECKED = 17.0                                                   # fin dove arrivano i ballatoi: qui i ripiani sono esatti
CAP = ((0.0, 0.0), (1.1, -.33), (3.6, -.27), (6.4, .35), (10.0, .62), (15.0, 1.05))   # dorso: (arretramento, calo)
VIOLET = (.36, .22, .24)
_wall = {}


def strata_pile(rng, thin):
    """Strati dal piede alla cima (quota, sporgenza, tinta, spessore, seme): banchi grossi, pacchi di lastre, strati teneri.
    Un giunto cade esatto su ogni ripiano dei ballatoi. Sotto `thin` metri uno strato si fonde col precedente (LOD)."""
    beds, made = [], 0
    for low, high in ((-1.6, FLOOR1 - .03), (FLOOR1 - .03, FLOOR2 - .03), (FLOOR2 - .03, 21.0)):
        part, total = [], 0.0
        while total < high - low:
            for tall, stand, tone in strata.bed_list(rng):
                if total < high - low:
                    total += tall * 1.18
                    made += 1
                    if part and (tall * 1.18 < thin or part[-1][0] < thin):
                        old = part.pop()
                        lead = (tall * 1.18, stand, tone, made) if tall * 1.18 > old[0] else old
                        part.append((old[0] + tall * 1.18, *lead[1:]))
                    else:
                        part.append((tall * 1.18, stand, tone, made))
        z = low
        for tall, stand, tone, seed in part:
            tall *= (high - low) / total
            beds.append((z, stand, tone, tall, seed))
            z += tall
    return beds


def body_tables(xs, zs):
    """La forma grande (front e crest) su una griglia, senza i gradoni."""
    bulge = np.array([[front(x, z) - (-3.2 if z < FLOOR1 else (-.6 if z < FLOOR2 else 2.0)) for x in xs] for z in zs])
    calm = np.array([[max([min(1.0, max(0.0, 1.0 + arch(x, z, c) / 1.1)) for c in CAVES]) for x in xs] for z in zs])
    top = np.array([crest(x) for x in xs])
    return bulge, calm, top, np.array([front(x, max(t, FLOOR2)) for x, t in zip(xs, top)])


def carved_wall():
    """Il corpo scolpito prima dello sfoltimento; i livelli lontani hanno gli stessi volumi senza lastre ne' schegge."""
    if LOD in _wall:
        return _wall[LOD]
    fine = (1.0, .45, .2)[LOD]
    rng = np.random.default_rng(151)
    smooth, broken = strata.smooth, strata.broken
    size = np.ceil((np.array(WALL_HIGH) - WALL_LOW) / CELL).astype(int) + 1
    xs, ys, zs = (WALL_LOW[i] + np.arange(size[i]) * CELL[i] for i in range(3))
    bulge, calm, top, brow = body_tables(xs, zs)
    x, y = np.meshgrid(xs, ys, indexing="ij")
    back = y - brow[:, None]
    big, middle, small = (strata.cliff.waves(rng, q) for q in (.35, 1.5, 5.0))
    beds = strata_pile(rng, (.13, .34, .34)[LOD])
    edges = np.array([b[0] for b in beds])
    # il dorso: come prima, ma rotto a gradoni nella pianta
    drop = np.interp(back, [c[0] for c in CAP], [c[1] for c in CAP])
    ends = .35 + .65 * smooth(HALF, HALF - 5, np.abs(x))
    turn = [(math.cos(a), math.sin(a)) for a in (.35, -.6, 1.2)]
    # la gobba alta del ciglio finisce a pianta rotta, non con un taglio dritto che corre fino a terra
    low_top = np.array([crest(q) - (2.0 * (1 - min(1.0, abs(q) / HALF) ** 6) if 3 < q < 18 else 0.0) for q in xs])
    shift = x + 1.3 * broken(rng, 1.2, 4.0, -10, 25)(y) + 1.0 * big(y, x)
    hump = 2.0 * smooth(2.4, 4.2, shift) * smooth(18.6, 16.4, shift + .6 * broken(rng, 1.0, 3.0, -10, 25)(y))
    crown = np.interp(shift, xs, low_top) + hump
    hill = crown * (1 - drop * .9) - .35 * smooth(0, 1.6, back) + ends * (
        .8 * big(x, y) + sum(q * broken(rng, 1.4, 5.0, -40, 40)(x * c + y * s) for q, (c, s) in zip((.7, .6, .5), turn)))
    hill -= 4.0 * smooth(15.5, 20, y) + 4.0 * smooth(22, 23.3, np.abs(x))        # i bordi vanno sotto terra
    # pianta spezzata di ogni strato, piu' i suoi giunti
    plans = []
    for _, stand, tone, tall, seed in beds:
        rng = np.random.default_rng([151, seed])                   # ogni strato ha il suo seme: uguale in ogni livello
        hard = min(1.0, .45 + tall)
        plan = stand + hard * sum(q * broken(rng, a, b, -40, 40)(x * c + y * s) for q, a, b, (c, s) in (
            (.30, .9, 3.6, turn[0]), (.24, .7, 2.6, turn[1]), (.09, .16, .6, (1, .5)), (.07, .2, .7, (.4, 1))))
        dark = np.zeros_like(x)
        for _ in range(rng.integers(5, 12)):
            c, s = (1.0, rng.uniform(-.5, .5)) if rng.random() < .7 else (rng.uniform(-.5, .5), 1.0)
            side = x * c + y * s - rng.uniform(-26, 26) - .12 * middle(y, x)
            near = smooth(5.0, 1.0, np.abs(side)) * rng.uniform(-.34, .34)
            crack = 1 - smooth(0, .13, np.abs(side))
            plan = plan + near * smooth(-.05, .05, side) - .22 * crack * hard
            dark = np.maximum(dark, crack * hard)
        plans.append((plan, dark, rng.uniform(.25, .8, 2), broken(rng, .3, 1.1, -30, 30)(x + .6 * y)))
    # rotture oblique che passano molti strati, e pezzi di strati caduti
    rng = np.random.default_rng(157)
    slants = [(rng.uniform(-22, 22), rng.uniform(-3.5, 14), rng.uniform(-.6, .6), rng.choice([-1, 1]) * rng.uniform(.2, .8),
               rng.uniform(2, 13), rng.uniform(1.6, 4.5), rng.choice([-1, 1]) * rng.uniform(.3, .8),
               broken(rng, .3, 1.1, -3, 22)) for _ in range(64)]
    falls = [(rng.uniform(-21, 21), rng.uniform(-4, 12), rng.uniform(.6, 2.0), rng.uniform(-.5, .5), rng.uniform(0, 16),
              rng.uniform(.35, 1.9), rng.uniform(.4, 1.15)) for _ in range(64)]
    field = np.empty(size, np.float32)
    fissure = np.zeros(size, np.float32)
    lean = strata.cliff.waves(rng, .22)(x, y)
    for k, z in enumerate(zs):
        # gli strati ondulano; dove passa la gente i ripiani restano al loro posto
        pin = smooth(.0, 1.7, min(abs(z - FLOOR1), abs(z - FLOOR2)))
        free = np.maximum(pin, np.maximum(smooth(DECKED + .8, DECKED + 4, np.abs(x)), smooth(3.0, 7.0, back)))
        level = z - free * (.42 * lean + .05 * middle(x * .5, y * .5))
        mine = np.clip(np.searchsorted(edges, level, "right") - 1, 0, len(beds) - 1)
        out, dark, flat = np.empty_like(x), np.zeros_like(x), np.empty_like(x)
        for i in np.unique(mine):
            here = mine == i
            low, _, _, tall, _ = beds[i]
            up = (level[here] - low) / tall
            plan, joints, laminae, chips = plans[i]
            near = np.minimum(up, 1 - up) * tall
            worn = (.20 + .06 * fine) * (1 - smooth(0, .22, near)) * np.maximum(.10, .55 + .8 * chips[here])
            if tall > .6 and LOD == 0:
                worn = worn + sum(.09 * (1 - smooth(0, .09, np.abs(up - q) * tall)) for q in laminae)
            out[here] = plan[here] - worn
            dark[here] = joints[here]
            flat[here] = low + tall * (.5 + .22 * (up - .5))     # dentro uno strato la parete e' a piombo: gradini
        at = np.clip(np.rint((flat - WALL_LOW[2]) / CELL[2]).astype(int), 0, size[2] - 1)
        col = np.arange(size[0])[:, None]
        quiet = np.maximum(calm[k][:, None] * smooth(6.5, 4.0, back + 0 * x),
                           .85 * smooth(.7, .35, min(abs(z - FLOOR1 + .35), abs(z - FLOOR2 + .35)))
                           * smooth(DECKED + 1.5, DECKED, np.abs(x)) * smooth(4, 2, back))
        wall = lerp(bulge[at, col], bulge[k][:, None], quiet)
        wall = wall + np.where(level < FLOOR1 - .03, -3.2, np.where(level < FLOOR2 - .03, -.6, 2.0))
        push = out
        for ax, ay, slope, slant, mid, tall, gain, wander in slants:
            if abs(z - mid) < tall:
                side = (x - ax) + slope * (y - ay) - slant * (z - mid) - .18 * wander(z)
                reach = smooth(tall, tall * .7, abs(z - mid)) * smooth(6.5, 3.0, np.abs(y - ay))
                push = push + gain * reach * smooth(-.06, .06, side) * smooth(3.4, .3, np.abs(side))
                crack = (1 - smooth(0, .13, np.abs(side))) * reach
                push = push - .30 * crack
                dark = np.maximum(dark, crack)
        for ax, ay, wide, tip, mid, tall, deep in falls:
            if abs(z - mid) < tall + .4:
                gone = np.abs(beds_mid(beds, mine) - mid) < tall
                side = wide - np.abs(x - ax - tip * (z - mid) + .3 * (y - ay))
                push = push - deep * smooth(-.05, .06, side) * gone * smooth(5, 3, np.abs(y - ay))
        push = push * (1 - .82 * quiet) + .03 * fine * small(x + z, y - z)
        body = np.maximum(wall - push - y, (flat - hill - push * .8) * .75)
        for cave in CAVES:                                        # le grotte: vani veri scavati nel corpo
            cx, z0, half, high, _ = cave
            if z0 - .1 < z < z0 + high + .3:
                inside = np.array([arch(q, z, cave) if z > z0 - .03 else -9.0 for q in xs])
                inside = inside + .05 * broken_rim(xs, z)
                depth = front(cx, z0 + 1.0) + 3.4 - y
                room = np.minimum(inside[:, None], depth)
                body = np.maximum(body, room)
        field[:, :, k], fissure[:, :, k] = np.clip(body, -1.5, 1.5), dark
    near = np.argwhere(np.abs(field) < .75)
    for start in range(0, len(near), 400000):                     # facce rotte: ogni pezzo pende a modo suo
        at = near[start:start + 400000]
        spot = at * CELL + WALL_LOW
        lift = (.8 * planes(spot, 1.3) + .4 * (LOD == 0) * planes(spot + 50, .6)) * fine
        keep = 1 - .85 * calm[at[:, 2], at[:, 0]] * (spot[:, 1] < 6)
        level_ground = np.minimum(np.abs(spot[:, 2] - FLOOR1), np.abs(spot[:, 2] - FLOOR2)) < .4
        keep = np.where(level_ground & (np.abs(spot[:, 0]) < DECKED + 1) & (spot[:, 1] < 4), .15, keep)
        field[tuple(at.T)] += lift * keep
    points, faces = strata.netted(field, np.array(WALL_LOW), CELL)
    _wall[LOD] = dict(points=points, faces=faces, field=field, fissure=fissure, beds=beds, edges=edges, brow=(xs, brow),
                      lean=lean, middle=middle, tree=BVHTree.FromPolygons(points.tolist(), faces.tolist()))
    return _wall[LOD]


def beds_mid(beds, mine):
    return np.array([b[0] + b[3] / 2 for b in beds])[mine]


def broken_rim(xs, z):
    return np.sin(xs * 5.1 + 2.3 * z) * np.sin(z * 4.3 + xs)


def planes(spots, size):
    """Piani inclinati a caso su celle di Voronoi larghe `size` m, schiacciate come si spacca l'arenaria."""
    p = spots / [size, size, size * .62]
    home = np.floor(p).astype(int)
    near, best = np.full(len(p), np.inf), np.zeros(len(p))
    for step in np.ndindex(3, 3, 3):
        cell = home + np.array(step) - 1
        h = (cell * [73856093, 19349663, 83492791]).sum(1)
        r = [np.modf(np.abs(np.sin(h * q % 100003) * 43758.5453))[0] for q in (.013, .017, .019, .023, .029, .031, .037)]
        away = p - cell - np.stack(r[:3], 1)
        far = (away ** 2).sum(1)
        lift = ((r[3] - .5) * .34 + ((np.stack(r[4:], 1) - .5) * away).sum(1) * .55) * size * .8
        best = np.where(far < near, lift, best)
        near = np.minimum(near, far)
    return best


def sample(volume, spots):
    at = np.rint((spots - np.array(WALL_LOW)) / CELL).astype(int)
    return volume[tuple(np.clip(at, 0, np.array(volume.shape) - 1).T)]


def wall_colour(points, normals):
    """Tinta di ogni vertice: strato (crema, ocra, ruggine), polvere sui piani, violetto dove l'aria non arriva."""
    w = _wall[LOD]
    smooth = strata.smooth
    xs, brow = w["brow"]
    inner = points - normals * [.05, .05, .045]
    x, y, z = inner.T
    back = y - np.interp(x, xs, brow)
    pin = smooth(.0, 1.7, np.minimum(np.abs(z - FLOOR1), np.abs(z - FLOOR2)))
    free = np.maximum(pin, np.maximum(smooth(DECKED + .8, DECKED + 4, np.abs(x)), smooth(3.0, 7.0, back)))
    at = np.rint((inner[:, :2] - WALL_LOW[:2]) / CELL[:2]).astype(int)
    lean = w["lean"][tuple(np.clip(at, 0, np.array(w["lean"].shape) - 1).T)]
    level = z - free * (.42 * lean + .05 * w["middle"](x * .5, y * .5))
    mine = np.clip(np.searchsorted(w["edges"], level, "right") - 1, 0, len(w["beds"]) - 1)
    tone = np.array([b[2] for b in w["beds"]])[mine]
    tall = np.array([b[3] for b in w["beds"]])[mine]
    up = np.clip((level - w["edges"][mine]) / tall, 0, 1)
    wash, streak = strata.cliff.waves(np.random.default_rng(5), .8), strata.cliff.waves(np.random.default_rng(6), 1.0)
    tone = np.clip(tone + .10 * wash(x + y, z) + .10 * np.sin(level * 13 + 2 * wash(x, y)), 0, 1)
    ramp = [np.interp(tone, (0, .42, 1), q) for q in zip((1.0, .80, .48), (.91, .62, .31), (.70, .36, .19))]
    colour = np.stack(ramp, -1) * (1 + .09 * np.sin(mine * 12.9898)[:, None])
    stain = smooth(.25, .8, streak((x + y) * 1.6, z * .16))[:, None] * (tall > .5)[:, None]
    colour = colour * (1 - .30 * stain) + np.array(BROWN_BED) * .30 * stain
    flat = smooth(.55, .85, normals[:, 2])[:, None]
    colour = colour * (1 - .62 * flat) + np.array(DUST) * .62 * flat * (.90 + .16 * wash(x * 1.7, y * 1.7))[:, None]
    lip = ((1 - flat[:, 0]) * smooth(.88, 1.0, up) * (tall > .3))[:, None]
    colour = colour * (1 - .4 * lip) + np.array(PALE_BED) * .4 * lip
    # aria aperta davanti al punto: vicino (giunti) e lontano (sotto le sporgenze)
    close = np.clip(sample(w["field"], points + normals * .22) / .16, 0, 1)
    wide = np.clip(sample(w["field"], points + normals * .8 + [0, 0, .25]) / .6, 0, 1)
    crack = sample(w["fissure"], points) * (1 - flat[:, 0])
    dim = ((1 - .55 * (1 - close)) * (1 - .42 * (1 - wide)) * (1 - .45 * crack))[:, None]
    under = smooth(-.2, -.7, normals[:, 2])[:, None]
    dim = dim * (1 - .3 * under)
    colour = colour * dim + np.array(VIOLET) * (1 - dim) * .42
    foot = np.clip(1 - (z + .2) / 1.5, 0, 1)[:, None] * .4
    colour = colour * (1 - foot) + np.array((.80, .56, .28)) * dim * foot
    return colour


def cave_colour(points, colour):
    """Il buio delle grotte e la luce del focolare."""
    for i, p in enumerate(points):
        for cave in CAVES:
            cx, z0, half, high, lit = cave
            if abs(p[0] - cx) > half + .3 or not z0 - .15 < p[2] < z0 + high + .3:
                continue
            mouth = front(cx, z0 + 1.0)
            if arch(p[0], max(p[2], z0), cave) > -.22 and p[1] > mouth - .1 and p[1] < mouth + 3.7:
                k = min(1.0, max(0.0, (p[1] - mouth) / 1.5))
                glow = (.23, .12, .11)
                if lit:
                    h = max(0.0, min(1.0, (p[2] - z0) / high))
                    side = max(0.0, 1.0 - abs(p[0] - cx) / half) ** .6
                    glow = tuple(lerp(a, b, (1.0 - h) ** 1.6 * side) for a, b in zip((.36, .18, .12), (1.0, .72, .32)))
                colour[i] = [a * (1 - k) + b * k for a, b in zip(colour[i], glow)]
            break
    return colour


def far_wall(w, nx=34):
    """Il livello lontano (e l'ombra di tutti): il corpo rilevato con raggi su una griglia che segue gli strati, due
    righe per strato davanti e una dietro. Lo sfoltimento a cosi' pochi triangoli lo accartoccerebbe."""
    tree, points, normals, faces = w["tree"], [], [], []
    xs = np.linspace(-HALF + .1, HALF - .1, nx + 1)
    tops = []
    for x in xs:
        hits = [tree.ray_cast(Vector((x, y, 30)), Vector((0, 0, -1)))[0] for y in np.arange(-7, 19, .3)]
        tops.append(max([h.z for h in hits if h] + [-1.1]) - .08)
    inner = [(b[0], b[3]) for b in w["beds"] if b[0] < WALL_HIGH[2] - .5]
    for side, marks in ((1, [z + f * t for z, t in inner for f in (.06, .94)]), (-1, [z + .5 * t for z, t in inner])):
        first, marks = len(points), [-1.1] + [z for z in marks if z > -1.0] + [30.0]
        for z in marks:
            for x, top in zip(xs, tops):
                hit = tree.ray_cast(Vector((x, -25 * side, min(z, top))), Vector((0, side, 0)))[0]
                points.append((x, hit.y if hit else 9.0, min(z, top)))
                normals.append((0, -1, 0) if side > 0 else (0, .72, .69))
        for j in range(len(marks) - 1):
            for i in range(nx):
                a = first + j * (nx + 1) + i
                for tri in ((a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)):
                    p, q, r = (Vector(points[k]) for k in tri)
                    if (q - p).cross(r - p).length > 1e-3:
                        faces.append(tri if side > 0 else tri[::-1])
    return np.array(points), faces, np.array(normals, float)


def even_rows(points, colour, reach=5.0):
    """Da lontano ogni strato e' una fascia: la tinta di un vertice e' la media dei vicini alla stessa quota.
    Con un vertice ogni metro e mezzo giunti e macchie diventerebbero strisce verticali sfocate."""
    even = np.empty_like(colour)
    for i, p in enumerate(points):
        near = (np.abs(points[:, 2] - p[2]) < .04) & (np.abs(points[:, 0] - p[0]) < reach)
        even[i] = colour[near].mean(0)
    return .8 * even + .2 * colour


def rock_wall(mb):
    w = carved_wall()
    points, faces, normals = far_wall(w) if LOD == 2 else strata.thinned(w["points"], w["faces"], WALL_TRIANGLES[LOD])
    print("parete", LOD, len(w["faces"]) * 2, "->", len(faces), flush=True)
    colour = wall_colour(points, normals)
    if LOD == 2:
        colour = even_rows(points, colour)
    colour = cave_colour(points, colour)
    pts = [Vector(p) for p in points]
    mb.add(pts, [tuple(int(i) for i in f) for f in faces], [box_uv(p) for p in pts], [linear(c) for c in colour],
           mat=ROCK_SLOT, smooth=True)


def ground_at(x, y):
    """Quota e pendenza della roccia sotto il cielo, None fuori."""
    hit, normal, _, _ = _wall[LOD]["tree"].ray_cast(Vector((x, y, 30)), Vector((0, 0, -1)))
    return (hit.z, normal.z) if hit else (None, 0.0)


_slabs = {}


def fallen_slab(mb, r, x, y, z, size, tip=.12):
    """Un pezzo di strato caduto, spaccato come quelli di make_strata (split_block), `size` = lato lungo in metri."""
    if LOD not in _slabs:
        _slabs[LOD] = []
        for seed, (wide, deep, thick) in enumerate(((1, .75, .30), (1, .9, .42), (1, .6, .22), (1, .8, .55), (1, .7, .16))):
            rng = np.random.default_rng(300 + seed)
            slab = strata.split_block(rng, np.zeros(3), (wide, deep, thick), corners=5 + seed % 3)
            reach = np.array([wide, deep, thick]) * .62
            shape = strata.carved([slab], (-reach, reach), voxel=.03)
            _slabs[LOD].append(strata.thinned(*shape, (240, 80, 24)[LOD]))
    points, faces, normals = _slabs[LOD][r.randrange(5)]
    M = Matrix.Translation((x, y, z)) @ (Matrix.Rotation(r.uniform(-3, 3), 4, 'Z') @ Matrix.Rotation(r.uniform(-tip, tip), 4, 'X')
                                         @ Matrix.Rotation(r.uniform(-tip, tip), 4, 'Y')) @ Matrix.Scale(size, 4)
    side = r.choice(((1.0, .82, .53), (.93, .64, .33), (.91, .62, .31), (.74, .40, .22)))
    pts, cols = [M @ Vector(p) for p in points], []
    for p, n in zip(pts, normals):
        up = (M.to_3x3() @ Vector(n)).normalized().z
        c = mixed(side, DUST, max(0.0, min(1.0, (up - .5) * 2.2)) * .6)
        cols.append(linear(mixed(c, VIOLET, max(0.0, min(.6, .6 - (p.z - z + .1 * size) / (.35 * size))) + max(0.0, -up) * .3)))
    mb.add(pts, [tuple(int(i) for i in f) for f in faces], [box_uv(p) for p in pts], cols, mat=ROCK_SLOT, smooth=True)


def cap_rubble(mb):
    """Detriti sulla cima e sulle cenge del dorso: solo dove il piano li tiene."""
    r = random.Random(77)
    left = 90
    for _ in range(3000):
        x, back, s = r.uniform(-HALF + 1.5, HALF - 1.5), r.uniform(.3, 13), r.uniform(.25, .5) * r.choice((1, 1, 1.5, 2.6))
        y = front(x, crest(x)) + back
        z, flat = ground_at(x, y)
        seed = r.random()
        if z is None or flat < .8 or z < .3 or left == 0:
            continue
        left -= 1
        if (LOD == 2 and s < 1.0) or (LOD == 1 and s < .4):
            continue
        fallen_slab(mb, random.Random(seed), x, y, z + s * .10, s)


def hearth_room(mb, R):
    """La grotta abitata al centro: focolare, orci, tavola e stuoia."""
    cx, z0 = CAVES[5][0], CAVES[5][1]
    back = front(cx, z0 + 1.0) + 3.0
    for i in range(9):
        a = 2 * math.pi * i / 9
        stone(mb, R, (cx + .55 * math.cos(a), back - 1.1 + .4 * math.sin(a), z0 + .12), (.34, .28, .24), yaw=a, n=(4, 3, 2))
    for i in range(7):
        x, y, h = cx + R.uniform(-.28, .28), back - 1.1 + R.uniform(-.2, .2), R.uniform(.35, .75)
        lathe(mb, (x, y, z0 + .1), [(.13, 0), (.10, h * .4), (.01, h)], PLASTER,
              R.choice(((1.0, .80, .22), (1.0, .55, .10))), seg=(8, 6, 4))
    for dx, h, tint in ((-2.6, .95, (.80, .46, .28)), (-2.0, .6, (.55, .70, .66)), (2.4, .8, (.80, .46, .28))):
        lathe(mb, (cx + dx, back - .9, z0), [(.16, 0), (.30, .14), (.34, h * .55), (.19, h * .85), (.13, h * .92), (.18, h)],
              PLASTER, tint)
    r = random.Random(R.random())
    plank(mb, r, (cx + 1.6, back - 1.0, z0 + .55), (1.3, .7, .09), Matrix.Rotation(.2, 4, 'Z'))
    for x in (1.1, 2.1):
        log(mb, r, (cx + x, back - 1.0, z0), (cx + x, back - 1.0, z0 + .52), .07, .06)
    cloth(mb, R, (cx - 2.9, front(cx, z0 + 3.0) + .2, z0 + 3.3), (cx - 1.7, front(cx, z0 + 3.0) + .2, z0 + 3.5), 2.6, RED,
          ragged=.3)


def deck(mb, R, x0, x1, level, foot):
    """Ballatoio di assi davanti a un gradone, con travi, pali fino a `foot` e ringhiera di fune."""
    r = random.Random(R.random())
    x = x0
    while x < x1:
        y = front(x, level - .2)
        plank(mb, r, (x, y - .4, level + r.uniform(-.02, .02)), (.34, 1.5 + r.uniform(-.15, .2), .09),
              Matrix.Rotation(r.uniform(-.05, .05), 4, 'Z'))
        x += .37
    posts = []
    x = x0 + .2
    while x <= x1:
        y = front(x, level - .2) - 1.05
        log(mb, r, (x + r.uniform(-.12, .12), y, foot - .2), (x, y, level + 1.0), .11, .08, wob=.14)
        log(mb, r, (x, y + .1, level - .14), (x, front(x, level - .2) + .3, level - .14), .09, .08, wob=.08)
        lashing(mb, R, (x, y, level - .1), .095, .14)
        posts.append(Vector((x, y, level + .92)))
        x += 3.7
    for a, b in zip(posts, posts[1:]):
        rope(mb, R, a, b, sag=.2, r=.03)


def ladder(mb, R, x, z0, z1, lean=1.1):
    r = random.Random(R.random())
    y0, y1 = front(x, z0 + .3) - 2.0 - lean, front(x, z1 - .3) - 1.6
    a, b = Vector((x, y0, z0 - .1)), Vector((x, y1, z1 + .8))
    for side in (-.34, .34):
        log(mb, r, a + Vector((side, 0, 0)), b + Vector((side * .85, 0, 0)), .065, .05, wob=.07)
    steps = int((b - a).length / .36)
    for i in range(1, steps):
        p = a.lerp(b, i / steps)
        log(mb, r, p + Vector((-.36, 0, 0)), p + Vector((.36, 0, 0)), .032, .032, wob=.1, seg=(6, 4, 3)[LOD])


def cave_cliff(mb, R):
    rock_wall(mb)
    cap_rubble(mb)
    hearth_room(mb, R)
    for _ in range(46):                                            # ciuffi sul dorso
        x, back = R.uniform(-HALF + 2, HALF - 2), R.uniform(2.5, 11.0)
        y = front(x, crest(x)) + back
        grass_clump(mb, R, x, y, 14, R.uniform(.45, .95), spread=.25, ears=False, z=(ground_at(x, y)[0] or 0.0) - .12)
    deck(mb, R, -16.5, -2.5, FLOOR1, 0.0)
    deck(mb, R, -3.0, 18.0, FLOOR1, 0.0)
    deck(mb, R, -10.5, 11.0, FLOOR2, FLOOR1)
    ladder(mb, R, -10.0, 0.0, FLOOR1)
    ladder(mb, R, 3.6, 0.0, FLOOR1)
    ladder(mb, R, 12.5, 0.0, FLOOR1, .7)
    ladder(mb, R, -4.0, FLOOR1, FLOOR2, .5)
    ladder(mb, R, 5.8, FLOOR1, FLOOR2, .5)
    for x, level, drop, tint in ((-12.0, FLOOR1, 2.4, RED), (-1.8, FLOOR1, 1.3, LINEN), (8.2, FLOOR1, 2.6, BLUE),
                                 (13.0, FLOOR1, 2.2, RUST), (-9.0, FLOOR2, 1.7, LINEN), (5.0, FLOOR2, 1.9, RUST)):
        y = front(x, level - .2) - 1.22
        cloth(mb, R, (x, y, level - .1), (x + 1.0, y, level - .1), drop, tint, ragged=.45)
    spots = [(cx + side * (half + .55), z0, half) for cx, z0, half, _, _ in CAVES for side in (-1, 1)]
    for x, z0, half in spots:
        if R.random() < .5 and abs(x) < 18:
            h = R.uniform(.5, .85)
            y = front(x, z0 + .5) - .7
            lathe(mb, (x, y, z0 + (.05 if z0 else 0)), [(.16, 0), (.29, .14), (.33, h * .55), (.19, h * .85),
                                                       (.13, h * .92), (.18, h)], PLASTER,
                  R.choice(((.86, .52, .34), (.62, .42, .30), (.55, .70, .66))))
    for _ in range(46):                                            # massi franati al piede
        x = R.uniform(-HALF, HALF)
        s = R.uniform(.4, 1.9)
        if any(abs(x - c[0]) < c[2] + s for c in CAVES if c[1] == 0):
            continue
        r = random.Random(R.random())
        r.choice((0, 1))
        if LOD == 2 and s < .9:
            continue
        fallen_slab(mb, r, x, front(x, 1.0) - R.uniform(.3, 2.4), s * .12, s * 1.45, .3)
    for _ in range(84):                                            # erba secca su ciglio, gradoni e piede
        x = R.uniform(-HALF + 1, HALF - 1)
        where = R.random()
        if where < .5:
            top = crest(x)
            y = front(x, top) + R.uniform(.3, 2.0)
            grass_clump(mb, R, x, y, 16, R.uniform(.4, .9), spread=.2, ears=False, z=(ground_at(x, y)[0] or 0.0) - .12)
        else:
            grass_clump(mb, R, x, front(x, .5) - R.uniform(.4, 3.0), 18, R.uniform(.35, .8), spread=.16, ears=False)


def stone_arch(mb, R):
    """L'arco di roccia lontano della tavola: un pilastro alto, uno basso e l'architrave."""
    def mass(c, size, tint, tilt=0.0):
        rock(mb, random.Random(R.random()), c, size, tint, sq=3.4, chips=9, rough=.16, n=(14, 8, 4), period=9.0,
             rot=Matrix.Rotation(tilt, 4, 'Y'))
    for k in range(11):                                              # spalla alta
        z = 3 + k * 6.2
        w = 34 - k * 3.0 if k < 6 else 17 + (k - 8) ** 2 * .8
        mass((-17 + R.uniform(-1.5, 1.5) + k * .35, R.uniform(-2, 2), z), (w, w * .6, 11), (SALMON, CREAM, RED)[k % 3])
    for k in range(7):                                               # spalla bassa
        w = 24 - k * 2.2 if k < 4 else 15
        mass((24 + R.uniform(-1.5, 1.5) - k * .4, R.uniform(-2, 2), 2 + k * 6.0), (w, w * .65, 10), (CREAM, RED, SALMON)[k % 3])
    for k, x in enumerate((-8, 1, 10, 18)):                          # architrave
        mass((x, R.uniform(-1, 1), 53 - k * 4.6), (17, 12, 13 - k), (CREAM, SALMON)[k % 2], .42)
    for x in range(-52, 60, 9):
        s = R.uniform(9, 20)
        mass((x, R.uniform(-8, 8), -s * .12), (s * 1.6, s, s * .7), R.choice((CREAM, SALMON)))
    for _ in range(40):
        grass_clump(mb, R, R.uniform(-55, 55), R.uniform(-22, -10), 8, R.uniform(2, 4), spread=1.5, ears=False, z=-1.0)


def cave_boxes():
    """Collisioni: il piano terra fra un'apertura e l'altra, il fondo delle grotte e il corpo alto."""
    boxes, edge = [], -19.0
    for cx, z0, half, _, _ in sorted(c for c in CAVES if c[1] == 0):
        boxes.append(((edge, -3.4, 0), (cx - half, 3.0, FLOOR1)))
        edge = cx + half
    boxes.append(((edge, -3.4, 0), (19.0, 3.0, FLOOR1)))
    boxes.append(((-19.0, .4, 0), (19.0, 3.0, FLOOR1)))
    boxes.append(((-HALF, 2.0, 0), (-19.0, 9.0, 8.0)))
    boxes.append(((19.0, 2.0, 0), (HALF, 9.0, 8.0)))
    boxes.append(((-19.0, 3.0, 0), (19.0, 11.0, 13.0)))
    return boxes


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "cave_cliff": (cave_cliff, cave_boxes(), 151),
    "stone_arch": (stone_arch, None, 157),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "gorge_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
finish_pieces(OUT)
