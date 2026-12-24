"""Gola di arenaria con le case nella roccia (tavola concept 134), in Blender, zero crediti (D-055):
parete a tre quote con grotte ad arco, ballatoi di assi, scale a pioli, teli appesi; arco naturale lontano.
Uso: python hollow_plains_gorge.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in gorge_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())
TURF = K["TURF"]

HALF, FLOOR1, FLOOR2 = 23.0, 5.2, 10.2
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
    bed = .22 * math.sin(z * 4.1 + n3(Vector((x / 7, z, 0)), 1.0, 4.0) * 2.0)
    return step + bulge + bed + 9.0 * (abs(x) / HALF) ** 5


def arch(x, z, cave):
    """Quanto il punto sta dentro l'apertura (m): positivo dentro, negativo fuori."""
    cx, z0, half, high, _ = cave
    if z < z0 - .05:
        return -(z0 - z)
    spring = z0 + high - half * .85
    if z <= spring:
        return half - abs(x - cx)
    return half - math.hypot(x - cx, (z - spring) / .85)


def strata(x, z):
    t = (z + 1.3 * n3(Vector((x / 11, z / 5, 0)), 1.0, 6.0)) * .75 + 12.0
    bands = (CREAM, SALMON, CREAM, CREAM, RED, SALMON)
    f = min(1.0, max(0.0, (t % 1.0 - .7) / .3))                 # passaggio morbido fra gli strati, senza scalini
    base = tuple(lerp(a, b, f) for a, b in zip(bands[int(t) % 6], bands[(int(t) + 1) % 6]))
    crack = max(0.0, 1.0 - abs(n3(Vector((x / 2.6, z / 11, 0)), 1.0, 12.0)) * 9.0)      # fessure verticali
    shade = -.34 * crack + .90 + .14 * n3(Vector((x / 2.3, z / 2.3, 0)), 1.0, 9.0)
    return tuple(min(1, c * shade) for c in base)


def levels(top, counts):
    """Quote di una colonna della parete: i due ripiani cadono sempre su una riga, cosi' il bordo e' dritto."""
    out = []
    edges = (-1.2, FLOOR1 - .04, FLOOR1 + .04, FLOOR2 - .04, FLOOR2 + .04, max(top, FLOOR2 + .05))
    for (a, b), n in zip(zip(edges, edges[1:]), counts):
        out += [a + (b - a) * k / n for k in range(n)]
    out.append(edges[-1])
    return [min(z, top) for z in out]


def snap(x, z, step):
    """Sposta il punto sul profilo dell'arco piu' vicino (bocca, fondo, ghiera): bocche tonde, non a gradini."""
    for cave in CAVES:
        inside = arch(x, z, cave)
        for iso in (0.0, .28, -.62, -.36):
            if abs(inside - iso) < step:
                e = .02
                gx = (arch(x + e, z, cave) - arch(x - e, z, cave)) / (2 * e)
                gz = (arch(x, z + e, cave) - arch(x, z - e, cave)) / (2 * e)
                g = gx * gx + gz * gz
                if g > .1 and z > cave[1] + step:
                    return x - (inside - iso) * gx / g, z - (inside - iso) * gz / g, cave, iso
    return x, z, None, None


def rock_wall(mb, R):
    nx = (248, 96, 36)[LOD]
    counts = ((34, 1, 26, 1, 30), (13, 1, 10, 1, 12), (5, 1, 4, 1, 5))[LOD]
    nz = sum(counts)
    stone_r = STONES[13]
    pts, cols, us = [], [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            x = -HALF + 2 * HALF * i / nx
            top = crest(x)
            z = levels(top, counts)[j]
            iso = cave_at = None
            if 0 < j < nz and abs(z - FLOOR1) > .1 and abs(z - FLOOR2) > .1:
                x, z, cave_at, iso = snap(x, z, .55 * 2 * HALF / nx)
            y = front(x, z)
            col = strata(x, z)
            for cave in CAVES:
                inside = arch(x, z, cave)
                if cave is cave_at:
                    inside = iso                                      # sul profilo: niente errori di arrotondamento
                if inside > 1e-4 and z < top - .4:
                    deep = min(1.0, inside / .28)
                    y = front(cave[0], cave[1] + 1.0) + 3.4 * deep
                    glow = (1.0, .50, .18) if cave[4] else (.10, .065, .055)
                    if cave[4]:                                   # la luce del focolare: viva in basso, spenta in volta
                        h = max(0.0, min(1.0, (z - cave[1]) / cave[3]))
                        side = max(0.0, 1.0 - abs(x - cave[0]) / cave[2]) ** .6
                        glow = tuple(lerp(a, b, (1.0 - h) ** 1.6 * side) for a, b in zip((.16, .08, .05), (1.0, .66, .26)))
                    k = min(1.0, inside / .5)
                    col = tuple(a * (1 - k) * .45 + b * k for a, b in zip(col, glow))
                    break
                if inside > -.62 and z >= cave[1] - .05:           # la ghiera chiara attorno all'arco, smussata
                    ramp = min(1.0, (inside + .62) / .26)
                    y -= .55 * ramp
                    col = tuple(lerp(a, min(1, b * 1.10), ramp) for a, b in zip(col, CREAM))
            pts.append(Vector((x, y, z)))
            cols.append(col)
            us.append(uv(stone_r, tri_wave(x / 5.5), tri_wave((z + y * .4) / 5.5)))
    faces = []                  # una sola superficie a vertici condivisi: sfaccettature separate davano riquadri scuri
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    mb.add(pts, faces, us, cols, smooth=True)
    # cappello erboso: dal ciglio scende dietro fino a terra
    nc = (64, 32, 14)[LOD]
    rows = []
    for k, (back, drop) in enumerate(((0.0, 0.0), (1.6, -.35), (5.5, .35), (10.0, .62), (15.0, 1.05))):
        row = []
        for i in range(nc + 1):
            x = -HALF + 2 * HALF * i / nc
            top = crest(x)
            rough = n3(Vector((x / 5, back / 4, 0)), 1.0, 7.0) if k else 0.0
            row.append(Vector((x, front(x, top) + back + rough, max(-1.4, top * (1 - drop * .9) + rough * .8 - (.35 if k == 1 else 0)))))
        rows.append(row)
    for turf, lo, hi in ((False, 0, 2), (True, 2, len(rows) - 1)):   # roccia dietro il ciglio, poi la zolla
        verts = [p for row in rows[lo:hi + 1] for p in row]
        reg = TURF if turf else stone_r
        tone = [(1.0, .92, .70) if turf else strata(p.x, p.z) for p in verts]
        coords = [uv(reg, tri_wave(p.x / 7), tri_wave(p.y / 5)) for p in verts]
        faces = [(k * (nc + 1) + i, k * (nc + 1) + i + 1, (k + 1) * (nc + 1) + i + 1, (k + 1) * (nc + 1) + i)
                 for k in range(hi - lo) for i in range(nc)]
        mb.add(verts, faces, coords, tone, smooth=True)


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
    rock_wall(mb, R)
    hearth_room(mb, R)
    for _ in range(46):                                            # ciuffi sul dorso
        x, back = R.uniform(-HALF + 2, HALF - 2), R.uniform(2.5, 11.0)
        top = crest(x)
        z = max(-1.0, top * (1 - (.02 if back < 5.5 else .02 + (back - 5.5) / 9.5) * .9) - .25)
        grass_clump(mb, R, x, front(x, top) + back, 14, R.uniform(.6, 1.2), spread=.4, ears=False, z=z)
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
        rock(mb, r, (x, front(x, 1.0) - R.uniform(.3, 2.4), s * .25), (s * 1.5, s * 1.1, s * .8),
             r.choice((CREAM, CREAM, SALMON)), sq=3.6, chips=6, ground=0.0, n=(6, 3, 2), period=.9,
             rot=Matrix.Rotation(r.uniform(-3, 3), 4, 'Z'))
    for _ in range(84):                                            # erba secca su ciglio, gradoni e piede
        x = R.uniform(-HALF + 1, HALF - 1)
        where = R.random()
        if where < .5:
            top = crest(x)
            grass_clump(mb, R, x, front(x, top) + R.uniform(.3, 2.0), 16, R.uniform(.5, 1.1), spread=.3, ears=False,
                        z=top - .5)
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
