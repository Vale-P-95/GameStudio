"""Cibo, attrezzi e lucerne delle Pianure (tavole concept 124, 125, 128), in Blender, zero crediti (D-055).
Uso: python hollow_plains_food.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_entry.py e hollow_plains_roadside.py (lette, non modificate), atlante di hp_house_kit:
nessuna texture nuova. X = larghezza, Z in alto, -Y davanti. Misure in food_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_entry.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_entry.py", "exec"), globals())

# tinte sull'intonaco (sotto .92 perche' lathe schiarisce fino a 1.08)
CHEESE, CRUMB = (.92, .66, .20), (.92, .84, .52)
BREAD, CRUST = (.90, .60, .24), (.72, .40, .16)
CLAY = (.80, .42, .22)
SACK = (.76, .66, .50)
GRAIN = (.96, .74, .26)
OCHRE, CREAM = (.93, .62, .24), (.96, .86, .62)
STEEL = (.34, .43, .56)
PEWTER = (.56, .55, .50)
ROPEC = (.84, .66, .38)


def wood(mb, R, a, b, r0, r1=None, wob=.10, seg=None):
    log(mb, random.Random(R.random()), a, b, r0, r1 or r0 * .9, wob=wob, seg=seg)


def board(mb, R, c, size, rot=None, long=0):
    plank(mb, random.Random(R.random()), c, size, rot, long)


def lashing(mb, R, c, radius, height, coils=4):
    """Giri di corda ad anello: molto piu' leggeri di quelli a tronchetti, qui ce ne sono tanti."""
    if LOD == 2:
        return
    for k in range(coils):
        ring(mb, (c[0], c[1], c[2] + (k / coils - .5) * height), radius, .016, ROPEC,
             rot=rx(.07 if k % 2 else -.07), seg=(12, 8, 5))


def base_grass(mb, R, rx, ry, count=12, h=(.14, .34), ears=True):
    for i in range(count):
        a = 2 * math.pi * i / count + R.uniform(-.3, .3)
        grass_clump(mb, R, rx * math.cos(a), ry * math.sin(a), 12, R.uniform(*h), spread=.07, ears=ears and i % 4 == 0)


def place(mb, first, c, rot=None):
    """Ruota e sposta i vertici aggiunti dopo `first` (costruiti attorno all'origine)."""
    M = Matrix.Translation(Vector(c)) @ (rot or Matrix())
    for i in range(first, len(mb.v)):
        mb.v[i] = M @ mb.v[i]


def rx(a):
    return Matrix.Rotation(a, 4, 'X')


def ry(a):
    return Matrix.Rotation(a, 4, 'Y')


def rz(a):
    return Matrix.Rotation(a, 4, 'Z')


def solid(mb, c, profile, tint, region=None, seg=(20, 12, 7), rot=None, scale=(1, 1, 1)):
    """Solido di rotazione ruotato e schiacciato."""
    first = len(mb.v)
    lathe(mb, (0, 0, 0), profile, region or PLASTER, tint, seg=seg)
    for i in range(first, len(mb.v)):
        mb.v[i] = Vector((mb.v[i].x * scale[0], mb.v[i].y * scale[1], mb.v[i].z * scale[2]))
    place(mb, first, c, rot)


def ring(mb, c, radius, thick, tint, rot=None, region=None, seg=(20, 12, 7), arc=(0, 2 * math.pi)):
    """Toro (o arco) a sezione tonda, nel piano XY prima di `rot`."""
    n, m = seg[LOD], (6, 5, 3)[LOD]
    closed = arc[1] - arc[0] > 6.2
    first = len(mb.v)
    vs, cs, fs = [], [], []
    for i in range(n + 1):
        a = arc[0] + (arc[1] - arc[0]) * i / n
        for j in range(m):
            b = 2 * math.pi * j / m
            d = radius + thick * math.cos(b)
            vs.append(Vector((d * math.cos(a), d * math.sin(a), thick * math.sin(b))))
            t = .80 + .22 * max(0, math.sin(b)) + (.06 if i % 2 and not closed else 0)
            cs.append(tuple(min(1, q * t) for q in tint))
    for i in range(n):
        for j in range(m):
            k, k1 = i * m + j, i * m + (j + 1) % m
            fs.append((k, k + m, k1 + m, k1))
    r = region or CLOTH
    mb.add(vs, fs, [uv(r, (k // m) / n, (k % m) / m) for k in range(len(vs))], cs)
    place(mb, first, c, rot)


def cord(mb, R, pts, r, tint=None):
    """Spezzata tonda (corda colorata, manici di metallo)."""
    for p, q in zip(pts, pts[1:]):
        p, q = Vector(p), Vector(q)
        d = q - p
        rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        solid(mb, p, [(r, -r * .5), (r, d.length + r * .5)], tint or ROPEC, CLOTH, seg=(7, 5, 3), rot=rot)


def wrap(mb, a, b, t0, t1, radius, coils=5, tint=None):
    """Legatura di corda attorno a un manico inclinato, fra le frazioni t0 e t1."""
    a, b = Vector(a), Vector(b)
    rot = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    if LOD == 2:
        coils = 2
    for k in range(coils):
        p = a.lerp(b, lerp(t0, t1, k / max(1, coils - 1)))
        ring(mb, p, radius, .013, tint or ROPEC, rot=rot @ rx(.09 if k % 2 else -.07), seg=(12, 8, 5))


def grains(mb, R, count, c, rad, height, tint=GRAIN, size=.022):
    """Chicchi (o scaglie) sparsi su un monticello."""
    for i in range((count, count // 3, count // 10)[LOD]):
        a, d = R.uniform(0, 6.28), math.sqrt(R.random())
        p = Vector((c[0] + rad * d * math.cos(a), c[1] + rad * d * math.sin(a), c[2] + height * (1 - d * d)))
        s = size * R.uniform(.7, 1.3) * (1, 1.5, 2.4)[LOD]
        q = R.uniform(0, 3.14)
        u, v = Vector((math.cos(q), math.sin(q), 0)) * s, Vector((-math.sin(q), math.cos(q), 0)) * s * .5
        pts = [p + u, p + v, p - u, p - v, p + Vector((0, 0, s * .6))]
        t = R.uniform(.82, 1.0)
        mb.add(pts, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [uv(PLASTER, .2 + .1 * k, .4) for k in range(5)],
               [tuple(min(1, j * t) for j in tint)] * 5, smooth=False)


def mound_of(mb, R, c, rad, h, tint, count, size=.022):
    solid(mb, c, [(rad, 0), (rad * .78, h * .55), (rad * .42, h * .90), (.001, h)], tuple(j * .88 for j in tint))
    grains(mb, R, count, c, rad * .95, h, tint, size)


def loaf(mb, R, c, l=.13, yaw=0.0):
    solid(mb, c, [(.001, 0), (.8, .05), (1.0, .35), (.82, .75), (.45, .95), (.001, 1.0)], BREAD,
          scale=(l, l * .62, l * .62), rot=rz(yaw), seg=(14, 9, 6))
    if LOD == 0:
        for k in (-1, 0, 1):
            solid(mb, (c[0] + k * l * .38 * math.cos(yaw), c[1] + k * l * .38 * math.sin(yaw), c[2] + l * .55),
                  [(.001, 0), (1, .5), (.001, 1)], CRUST, scale=(l * .09, l * .34, l * .10), rot=rz(yaw + .3), seg=(8, 6, 4))


def basket(mb, R, c, r, h):
    """Cesto intrecciato basso, con giri di vimini."""
    solid(mb, c, [(.001, 0), (r * .78, 0), (r * .95, h * .5), (r, h), (r * .88, h), (r * .6, h * .45), (.001, h * .4)],
          (.62, .40, .18), STRAW[0])
    for k, z in enumerate((h * .22, h * .55, h * .86, h * 1.04)):
        ring(mb, (c[0], c[1], c[2] + z), r * (.86 + .05 * k), h * .11, (.66, .44, .20) if k % 2 else (.52, .33, .15))


def onion(mb, c, r, tint=(.90, .48, .20), rot=None):
    solid(mb, c, [(.001, -r), (r * .72, -r * .78), (r, 0), (r * .70, r * .72), (r * .20, r * .98), (r * .08, r * 1.45),
                  (.001, r * 1.5)], tint, seg=(12, 8, 5), rot=rot)


def onion_string(mb, R, x, y, top, low, tint, r=.058):
    cord(mb, R, [(x, y, top), (x, y, low)], .012)
    z, k = low + r, 0
    while z < top - .14:
        for side in (-1, 1):
            onion(mb, (x + side * r * .62, y + (.02 if k % 2 else -.02), z + (side > 0) * r * .7), r * R.uniform(.82, 1.05),
                  tint, rot=ry(side * .7))
        z += r * 1.45
        k += 1


def jug(mb, c, r, h, tint=CLAY):
    solid(mb, c, [(.001, 0), (r * .7, 0), (r, h * .30), (r * .86, h * .55), (r * .42, h * .74), (r * .46, h * .93),
                  (r * .62, h), (r * .46, h), (r * .30, h * .82), (.001, h * .80)], tint)
    ring(mb, (c[0] + r * .72, c[1], c[2] + h * .66), h * .21, .018, tuple(j * .9 for j in tint), rot=rx(math.pi / 2),
         region=PLASTER, arc=(-1.9, 1.9), seg=(10, 7, 4))


def bowl(mb, c, r, tint=CLAY):
    solid(mb, c, [(.001, 0), (r * .6, 0), (r, r * .55), (r * .84, r * .55), (r * .5, r * .2), (.001, r * .18)], tint)


def cheese_wheel(mb, R, c, r, h, cut=0.0, yaw=0.0):
    """Forma di formaggio; `cut` = angolo dello spicchio mancante (facce di taglio chiare)."""
    n = (28, 16, 9)[LOD]
    a0, a1 = yaw + cut, yaw + 2 * math.pi
    prof = [(r * .93, 0), (r, h * .16), (r, h * .84), (r * .93, h)]
    angles = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    cx, cy, cz = c
    P = lambda a, rr, z: Vector((cx + rr * math.cos(a), cy + rr * math.sin(a), cz + z))

    def face(pts, tint):
        us = [uv(PLASTER, .2 + .3 * ((i + 1) // 2 % 2), .3 + .3 * (i // 2 % 2)) for i in range(len(pts))]
        mb.add(pts, [tuple(range(len(pts)))], us, [tuple(min(1, j) for j in tint)] * len(pts), smooth=False)

    for a, b in zip(angles, angles[1:]):
        t = .80 + .22 * max(0, math.cos((a + b) / 2 + 2.2))
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            face([P(a, r0, z0), P(b, r0, z0), P(b, r1, z1), P(a, r1, z1)], tuple(j * t for j in CHEESE))
        face([P(a, r * .93, h), P(b, r * .93, h), P(a, 0, h)], (1.0, .76, .28))
        face([P(b, r * .93, 0), P(a, r * .93, 0), P(a, 0, 0)], CHEESE)
    if cut:
        for a, flip in ((a0, False), (a1, True)):
            q = [P(a, 0, 0), P(a, r * .93, 0), P(a, r, h * .16), P(a, r, h * .84), P(a, r * .93, h), P(a, 0, h)]
            face(q[::-1] if flip else q, (1.0, .88, .48))
    if LOD == 0:
        for z in (h * .16, h * .84):
            ring(mb, (cx, cy, cz + z), r * .995, .007, (.80, .52, .14), region=PLASTER, arc=(a0, a1), seg=(28, 16, 9))


def wedge(mb, R, c, l, h, yaw):
    """Spicchio tagliato."""
    first = len(mb.v)
    cheese_wheel(mb, R, (0, 0, 0), l, h, cut=2 * math.pi - .75, yaw=-.375 - (2 * math.pi - .75))
    place(mb, first, c, rz(yaw))


def patch_cloth(mb, R, c, w, h, tint, rot=None):
    """Toppa cucita (quadretto con punti), rivolta verso -Y."""
    if LOD == 2:
        return
    first = len(mb.v)
    q = [Vector((-w / 2, 0, -h / 2)), Vector((w / 2, 0, -h / 2)), Vector((w / 2, 0, h / 2)), Vector((-w / 2, 0, h / 2))]
    mb.add(q, [(0, 1, 2, 3)], [uv(CLOTH, .2, .2), uv(CLOTH, .8, .2), uv(CLOTH, .8, .8), uv(CLOTH, .2, .8)],
           [tint] * 4, smooth=False)
    if LOD == 0:
        for k in range(-1, 2):
            for x, z, sx, sz in ((k * w * .3, h / 2, .008, .035), (k * w * .3, -h / 2, .008, .035),
                                 (w / 2, k * h * .3, .035, .008), (-w / 2, k * h * .3, .035, .008)):
                p = [Vector((x - sx / 2, -.004, z - sz / 2)), Vector((x + sx / 2, -.004, z - sz / 2)),
                     Vector((x + sx / 2, -.004, z + sz / 2)), Vector((x - sx / 2, -.004, z + sz / 2))]
                mb.add(p, [(0, 1, 2, 3)], [uv(CLOTH, .5, .5)] * 4, [(.34, .20, .10)] * 4, smooth=False)
    place(mb, first, c, rot)


def folded(mb, R, c, w, d, tint, yaw, layers=2):
    """Panni piegati a strati."""
    for k in range(layers):
        board_first = len(mb.v)
        solid(mb, (0, 0, 0), [(.001, 0), (1.0, 0), (1.04, .5), (.96, 1.0), (.001, 1.05)], tint, CLOTH,
              seg=(4, 4, 4), rot=rz(math.pi / 4), scale=(1, 1, 1))
        for i in range(board_first, len(mb.v)):
            v = mb.v[i]
            mb.v[i] = Vector((v.x * w * .707, v.y * d * .707, v.z * .035))
        place(mb, board_first, (c[0] + R.uniform(-.02, .02), c[1], c[2] + k * .037), rz(yaw + R.uniform(-.1, .1)))


# ---------- 1. banco del formaggio e del cibo (tavola 124)
def stall_food(mb, R):
    posts = [(-.98, -.46, 2.12), (.98, -.46, 2.16), (-.98, .46, 2.46), (.98, .46, 2.50)]
    for x, y, h in posts:
        wood(mb, R, (x * 1.02, y * 1.02, -.15), (x, y, h + .16), .065, .052)
        for z in (.80, h - .02):
            lashing(mb, R, (x, y, z), .074, .14)
    for y, z in ((-.46, 2.10), (.46, 2.44)):
        wood(mb, R, (-1.20, y - .06 * (y < 0), z), (1.20, y - .06 * (y < 0), z + .04), .045)
    # tenda a strisce, con pancia e orlo ondulato
    nx, ny = (32, 16, 8)[LOD], (6, 4, 2)[LOD]
    vs, cs, us = [], [], []
    for j in range(ny + 1):
        v = j / ny
        for i in range(nx + 1):
            u = i / nx
            z = lerp(2.16, 2.54, v) - .11 * math.sin(math.pi * v) * (.6 + .4 * math.sin(math.pi * u)) + .02 * math.sin(u * 23)
            vs.append(Vector((-1.12 + 2.24 * u, -.56 + 1.08 * v, z + .04)))
            us.append(uv(CLOTH, u, v))
    for i in range(nx):                                 # una striscia per colonne, colori netti
        tint = (RUST, (.96, .70, .30))[(i * 8 // nx) % 2]
        for j in range(ny):
            f = [j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i]
            col = tuple(min(1, c * (.90 + .10 * math.sin(j * 2.1))) for c in tint)
            mb.add([vs[k] for k in f], [(0, 1, 2, 3)], [us[k] for k in f], [col] * 4)
            mb.add([vs[k] - Vector((0, 0, .014)) for k in f], [(3, 2, 1, 0)], [us[k] for k in f],
                   [tuple(c * .8 for c in col)] * 4)
        drop = .13 + .06 * ((i % 4) in (1, 2))          # orlo davanti
        a, b = vs[i], vs[i + 1]
        low = [a + Vector((0, -.01, -drop)), b + Vector((0, -.01, -drop))]
        q = [low[0], low[1], b, a]
        mb.add(q, [(0, 1, 2, 3)], [uv(CLOTH, 0, 0), uv(CLOTH, 1, 0), uv(CLOTH, 1, 1), uv(CLOTH, 0, 1)], [tint] * 4)
        mb.add([p + Vector((0, .012, 0)) for p in q], [(3, 2, 1, 0)],
               [uv(CLOTH, 0, 0), uv(CLOTH, 1, 0), uv(CLOTH, 1, 1), uv(CLOTH, 0, 1)], [tint] * 4)
    # piano del banco a tre assi, traverse e cassa sotto
    for k, y in enumerate((-.34, -.01, .32)):
        board(mb, R, (0, y, .84 + .004 * (k % 2)), (2.22, .325, .09))
    for y in (-.46, .46):
        wood(mb, R, (-1.12, y, .72), (1.12, y, .72), .045)
    for x in (-.98, .98):
        wood(mb, R, (x, -.52, .72), (x, .52, .72), .045)
    for z in (.10, .25, .40):
        board(mb, R, (-.40, -.30, z), (.86, .05, .14))
        for x in (-.83, .03):
            board(mb, R, (x, -.06, z), (.05, .46, .14), long=1)
    for x in (-.81, -.38, .01):
        board(mb, R, (x, -.33, .25), (.07, .06, .50), long=2)
    for i in range(7):                                                      # panetti nella cassa
        board(mb, R, (-.67 + (i % 4) * .19, -.17 + .02 * (i % 2), .53 + .09 * (i // 4)), (.17, .24, .085),
              rot=rz(R.uniform(-.12, .12)))
    for x, y, z in ((.45, -.22, .13), (.72, -.12, .13), (.58, -.18, .34)):  # fagotti legati
        solid(mb, (x, y, z - .13), [(.001, 0), (.85, .06), (1.0, .5), (.8, .92), (.001, 1.0)], SACK, CLOTH,
              scale=(.19, .19, .24), rot=rz(R.uniform(-.4, .4)))
        ring(mb, (x, y, z - .01), .188, .010, ROPEC)
        ring(mb, (x, y, z - .01), .150, .010, ROPEC, rot=rx(math.pi / 2), seg=(16, 10, 6))
    # merce sul banco
    t = .895
    for x, y, r in ((-.70, .08, .23), (.05, .18, .20)):
        basket(mb, R, (x, y, t), r, .14)
        for i, (dx, dy, dz) in enumerate(((-.09, -.05, .09), (.09, -.04, .09), (0, .08, .09), (0, -.01, .16))):
            loaf(mb, R, (x + dx * r / .22, y + dy, t + dz), r * .52, R.uniform(-.6, .6))
    for x, y, tint in ((-.34, -.16, CRUMB), (-.25, .16, CHEESE), (-.02, -.20, CREAM)):
        bowl(mb, (x, y, t), .11)
        mound_of(mb, R, (x, y, t + .045), .085, .06, tint, 30, .012)
    jug(mb, (.50, .18, t), .14, .40)
    wedge(mb, R, (.72, -.02, t), .24, .15, math.pi * .86)
    cheese_wheel(mb, R, (.80, .22, t), .15, .11)
    cloth(mb, R, (.73, -.512, t + .02), (.98, -.512, t + .02), .30, CREAM, ragged=.1)
    board(mb, R, (.30, -.20, t), (.50, .42, .012))
    cloth(mb, R, (.06, -.525, t + .012), (.62, -.525, t + .012), .44, RUST, ragged=.08)
    folded(mb, R, (.32, -.28, t), .52, .46, RUST, 0, layers=1)
    loaf(mb, R, (.32, -.28, t + .04), .10, .4)
    # cesto appeso al centro, mestolo di rame
    cord(mb, R, [(.06, -.46, 2.08), (.06, -.46, 1.86)], .012)
    ring(mb, (.06, -.46, 1.72), .14, .014, (.55, .36, .16), rot=rx(math.pi / 2), arc=(0, math.pi), seg=(12, 8, 5))
    basket(mb, R, (.06, -.46, 1.54), .17, .17)
    cord(mb, R, [(-.42, -.46, 2.08), (-.42, -.46, 1.68), (-.40, -.47, 1.46)], .016, COPPER)
    bowl(mb, (-.40, -.47, 1.39), .085, COPPER)
    # trecce di cipolle e aglio sul braccio di sinistra
    wood(mb, R, (-1.55, -.53, 1.90), (-.86, -.53, 1.93), .038)
    lashing(mb, R, (-.98, -.50, 1.91), .085, .10, coils=3)
    onion_string(mb, R, -1.42, -.55, 1.88, 1.04, (.90, .46, .20), .064)
    onion_string(mb, R, -1.22, -.55, 1.88, 1.16, (.92, .74, .42), .050)
    onion_string(mb, R, -1.04, -.55, 1.88, 1.22, (.86, .42, .20), .052)
    base_grass(mb, R, 1.25, .68, 16)


def crumple(mb, first, c, amount, h):
    """Pieghe della tela: spinge i vertici in fuori e in dentro, di piu' verso la bocca."""
    c = Vector(c)
    for i in range(first, len(mb.v)):
        v = mb.v[i] - c
        a = math.atan2(v.y, v.x)
        k = 1 + amount * (math.sin(a * 5 + v.z * 9) * .6 + math.sin(a * 11 - v.z * 23) * .4)
        top = max(0, v.z / h - .75) * 4
        mb.v[i] = c + Vector((v.x * k, v.y * k, v.z + top * h * .06 * math.sin(a * 3 + c.x * 7)))


# ---------- 2. sacchi aperti di granaglie (tavola 124)
def sack_open(mb, R, c, r, h, yaw=0.0, lean=0.0, fill=True):
    rot = rz(yaw) @ ry(lean)
    first = len(mb.v)
    solid(mb, c, [(.001, 0), (r * .92, .01), (r * 1.10, h * .20), (r * 1.02, h * .52), (r * .84, h * .80),
                  (r * .90, h), (r * .76, h * .98), (r * .70, h * .86), (.001, h * .84)], SACK, CLOTH,
          rot=rot, scale=(1.04, .93, 1))
    M = Matrix.Translation(Vector(c)) @ rot
    ring(mb, M @ Vector((0, 0, h * .97)), r * .87, r * .085, (.84, .72, .52), rot=rot @ Matrix.Scale(.93, 4, (0, 1, 0)))
    crumple(mb, first, c, .065, h)
    ring(mb, M @ Vector((0, 0, h * .74)), r * .94, .011, (.56, .40, .22), rot=rot)
    if fill:
        mound_of(mb, R, M @ Vector((0, 0, h * .88)), r * .76, r * .50, GRAIN, int(260 * r / .25))
    patch_cloth(mb, R, M @ Vector((R.uniform(-.08, .08), -r * 1.03, h * .42)), r * .52, r * .48, (.74, .52, .30),
                rot=rot @ rx(-.06))


def sack_lying(mb, R, c, l, r, yaw, open_mouth=False):
    """Sacco coricato: asse lungo X locale, bocca (o cucitura) verso +X."""
    prof = [(.001, 0), (r * .80, l * .04), (r * 1.05, l * .25), (r * 1.08, l * .55), (r * .90, l * .80)]
    if open_mouth:
        prof += [(r * .66, l * .92), (r * .76, l), (r * .60, l * .97), (r * .50, l * .86), (.001, l * .84)]
    else:
        prof += [(r * .46, l * .95), (.001, l)]
    first = len(mb.v)
    lathe(mb, (0, 0, 0), prof, CLOTH, SACK, seg=(20, 12, 7))
    M = ry(math.pi / 2)
    for i in range(first, len(mb.v)):
        v = M @ (mb.v[i] - Vector((0, 0, l / 2)))
        mb.v[i] = Vector((v.x, v.y, max(-r * .62, v.z * .72)))              # schiacciato a terra
    place(mb, first, (c[0], c[1], r * .62), rz(yaw))
    for i in range(first, len(mb.v)):                                       # tela sgualcita
        v = mb.v[i]
        mb.v[i] = v + Vector((0, 0, .022 * math.sin(v.x * 31 + v.y * 17) * min(1, max(0, v.z / r))))
    if not open_mouth:                                                      # orecchie legate in punta
        d = Vector((math.cos(yaw), math.sin(yaw), 0))
        end = Vector((c[0], c[1], r * .55)) + d * l * .50
        for side in (-1, 1):
            solid(mb, end, [(.045, 0), (.030, .07), (.001, .13)], SACK, CLOTH,
                  rot=rz(yaw + side * .7) @ ry(math.pi / 2), seg=(8, 6, 4))
        ring(mb, end, .050, .011, (.56, .40, .22), rot=rz(yaw) @ ry(math.pi / 2), seg=(12, 8, 5))
    patch_cloth(mb, R, (c[0] + .05 * math.sin(yaw), c[1] - r * 1.07 * math.cos(yaw), r * .68), r * .55, r * .50,
                (.72, .50, .30), rot=rz(yaw))
    if open_mouth:
        d = Vector((math.cos(yaw), math.sin(yaw), 0))
        mouth = Vector((c[0], c[1], 0)) + d * l * .48
        ring(mb, mouth + Vector((0, 0, r * .60)), r * .62, r * .11, (.90, .76, .52),
             rot=rz(yaw) @ ry(math.pi / 2) @ Matrix.Scale(.80, 4, (1, 0, 0)))
        mound_of(mb, R, mouth + d * .02, r * .55, r * .80, GRAIN, 220)
        for k, (dist, rad) in enumerate(((.17, .24), (.34, .17))):
            p = mouth + d * dist
            mound_of(mb, R, (p.x, p.y, -.01), rad, .09 - .03 * k, GRAIN, 180)
        grains(mb, R, 160, (mouth.x + d.x * .4, mouth.y + d.y * .4, .006), .38, 0)


def grain_sacks(mb, R):
    global BLADES
    sack_open(mb, R, (.05, .28, -.02), .29, .72, yaw=.1)
    sack_open(mb, R, (-.52, .20, -.02), .24, .56, yaw=-.3, lean=-.06)
    sack_open(mb, R, (.58, .24, -.02), .23, .42, yaw=.35, lean=.07)
    sack_lying(mb, R, (-.55, -.30, 0), .66, .22, math.radians(-22), open_mouth=True)
    sack_lying(mb, R, (.38, -.22, 0), .62, .22, math.radians(24))
    old, BLADES = BLADES, STRAW                                             # mannello di spighe
    for i in range(14):
        x, y = -.95 + R.uniform(-.05, .05), .20 + R.uniform(-.05, .05)
        top = Vector((x + R.uniform(-.28, .10), y + R.uniform(-.16, .10), R.uniform(.55, .88)))
        stalk(mb, Vector((x, y, -.02)), top, .009, 3)
        ear(mb, top, (top - Vector((x, y, 0))).normalized(), .16, .042, 3, LOD == 0)
    for i in range(4):                                                      # spighe cadute
        p = Vector((-.85 + .12 * i, -.62 + R.uniform(-.06, .06), .02))
        d = Vector((1, R.uniform(-.5, .5), .02)).normalized()
        stalk(mb, p, p + d * .30, .009, 3)
        ear(mb, p + d * .30, d, .15, .045, 3, LOD == 0)
    BLADES = old
    base_grass(mb, R, 1.0, .65, 9)


# ---------- 3. cassetta di forme di formaggio su paglia (tavola 124)
def cheese_crate(mb, R):
    w, d = .98, .80
    for x in (-w / 2, w / 2):
        for y in (-d / 2, d / 2):
            board(mb, R, (x, y, .17), (.11, .11, .36), long=2)
    for z in (.08, .22):
        for y in (-d / 2, d / 2):
            board(mb, R, (0, y, z), (w - .08, .055, .12))
        for x in (-w / 2, w / 2):
            board(mb, R, (x, 0, z), (.055, d - .08, .12), long=1)
    board(mb, R, (0, 0, .15), (w - .08, d - .08, .05))
    for i in range((380, 150, 40)[LOD]):                                    # paglia sparsa
        inside = i % 4 != 0
        x = R.uniform(-.5, .5) if inside else R.uniform(-.75, .75)
        y = R.uniform(-.40, .40) if inside else R.uniform(-.65, .65)
        z = (R.uniform(.20, .30) if abs(x) < .46 and abs(y) < .36 else .29) if inside else R.uniform(0, .02)
        a = R.uniform(0, 3.14)
        u = Vector((math.cos(a), math.sin(a), R.uniform(-.2, .2) if inside else 0)) * R.uniform(.05, .11)
        s = Vector((-math.sin(a), math.cos(a), 0)) * .006 * (1, 2, 4)[LOD]
        p = Vector((x, y, z))
        tint = R.choice(((.96, .74, .30), (.90, .66, .24), (1.0, .82, .42)))
        mb.add([p - u - s, p + u - s, p + u + s, p - u + s], [(0, 1, 2, 3)],
               [uv(STRAW[1], .2, .2), uv(STRAW[1], .8, .2), uv(STRAW[1], .8, .8), uv(STRAW[1], .2, .8)], [tint] * 4)
    solid(mb, (0, 0, .17), [(.62, 0), (.56, .07), (.001, .10)], (.86, .62, .24), STRAW[2], seg=(4, 4, 4),
          rot=rz(math.pi / 4), scale=(1, .80, 1))
    cheese_wheel(mb, R, (-.20, .03, .27), .235, .19, cut=1.0, yaw=-1.55)
    cheese_wheel(mb, R, (.24, .10, .27), .215, .15)
    cheese_wheel(mb, R, (.23, .12, .425), .175, .19, cut=.9, yaw=-2.2)
    wedge(mb, R, (.30, -.24, .27), .18, .12, 2.6)
    mound_of(mb, R, (-.08, -.25, .265), .17, .095, (.80, .78, .50), 160, .016)
    folded(mb, R, (.80, -.30, 0), .42, .36, RUST, .25, layers=1)
    folded(mb, R, (.77, -.32, .037), .36, .30, OCHRE, -.15, layers=1)
    base_grass(mb, R, .78, .62, 11, (.12, .30))


# ---------- 4. ceppo con piccone e scure (tavola 125)
def blade_shape(mb, pts, th, tint, c, rot):
    """Lama piatta: contorno (x, z) antiorario visto da -Y, con il filo assottigliato."""
    first = len(mb.v)
    n = len(pts)
    mid = Vector((sum(p[0] for p in pts) / n, 0, sum(p[1] for p in pts) / n))
    outer = [Vector((x, 0, z)) for x, z in pts]
    vs = [mid.lerp(p, .72) + Vector((0, -th / 2, 0)) for p in outer] + outer + \
         [mid.lerp(p, .72) + Vector((0, th / 2, 0)) for p in outer]
    us = lambda i: uv(PLASTER, .2 + .5 * ((i * 3) % n) / n, .2 + .5 * (i % n) / n)
    light = tuple(min(1, j * 1.32) for j in tint)
    for k in range(n):
        j = (k + 1) % n
        for f, col in (((k, j, n + j, n + k), (tint, tint, light, light)),
                       ((n + k, n + j, 2 * n + j, 2 * n + k), (light, light, tint, tint))):
            mb.add([vs[i] for i in f], [(0, 1, 2, 3)], [us(i) for i in f], list(col), smooth=False)
    mb.add(vs[:n], [tuple(range(n))], [us(i) for i in range(n)], [tint] * n, smooth=False)
    mb.add(vs[2 * n:], [tuple(range(n))[::-1]], [us(i) for i in range(n)], [tint] * n, smooth=False)
    place(mb, first, c, rot)


def rivet(mb, c, r=.022):
    solid(mb, c, [(r, 0), (r * .8, r * .6), (.001, r * .9)], COPPER, seg=(10, 6, 4), rot=rx(math.pi / 2))


def stump_tools(mb, R):
    wood(mb, R, (0, 0, -.12), (.02, 0, .56), .34, .30, wob=.10, seg=4)
    for k in range(5):
        a = k * 1.26 + .4
        wood(mb, R, (.22 * math.cos(a), .22 * math.sin(a), .20), (.56 * math.cos(a), .56 * math.sin(a), -.05),
             .11, .035, wob=.2)
    # scure: manico appoggiato a sinistra davanti, lama in alto
    a, b = Vector((-.66, -.50, .04)), Vector((-.24, -.27, .86))
    wood(mb, R, a, b, .038, .032, wob=.04)
    d = (b - a).normalized()
    rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    head = a.lerp(b, .90)
    face_rot = rz(.35) @ ry(math.atan2(d.x, d.z))
    blade_shape(mb, [(-.27, -.15), (-.10, -.055), (.03, -.06), (.09, -.045), (.09, .05), (.0, .065), (-.12, .07),
                     (-.27, .13), (-.31, 0)], .045, STEEL, head, face_rot)
    wrap(mb, a, b, .84, .96, .043, 4)
    wrap(mb, a, b, .08, .34, .043, 9, (.72, .56, .34))
    solid(mb, a.lerp(b, .38), [(.047, 0), (.047, .07)], (.62, .28, .14), CLOTH, rot=rot, seg=(12, 8, 5))
    for x in (-.04, .045):
        rivet(mb, head + face_rot @ Vector((x, -.028, 0)))
    # piccone: a destra, con la testa a due punte
    a, b = Vector((.74, -.36, .04)), Vector((.26, -.18, .90))
    wood(mb, R, a, b, .040, .034, wob=.04)
    d = (b - a).normalized()
    head = a.lerp(b, .93)
    face_rot = rz(-.30) @ ry(math.atan2(d.x, d.z))
    blade_shape(mb, [(-.36, -.11), (-.20, -.005), (-.05, -.05), (.06, -.05), (.18, -.035), (.34, -.13), (.24, .02),
                     (.09, .06), (-.05, .065), (-.22, .055)], .055, STEEL, head, face_rot)
    wrap(mb, a, b, .85, .97, .046, 4)
    wrap(mb, a, b, .10, .30, .045, 7, (.72, .56, .34))
    solid(mb, a.lerp(b, .80), [(.047, 0), (.047, .08)], (.62, .28, .14), CLOTH,
          rot=d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), seg=(12, 8, 5))
    for x in (-.05, .05):
        rivet(mb, head + face_rot @ Vector((x, -.032, .008)))
    # corno della cote, a terra davanti, e cesoie sul ceppo
    pts = [Vector((-.02 + .42 * t, -.62 + .06 * t, .075 - .05 * math.sin(t * 2.6) + .11 * t ** 2)) for t in
           (1, .75, .5, .25, 0)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        d = q - p
        solid(mb, p, [(.080 - .016 * i, 0), (.064 - .016 * i, d.length * 1.08)], (.86, .76, .54),
              rot=d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), seg=(12, 8, 5))
    top = pts[0]
    wood(mb, R, top + Vector((-.02, 0, .0)), top + Vector((.10, -.01, .09)), .040, .028)
    ring(mb, top, .086, .012, ROPEC, rot=ry(1.15), seg=(14, 10, 6))
    z = .585
    for side in (-1, 1):
        ring(mb, (-.10, .05 + side * .065, z), .055, .012, STEEL, region=PLASTER, seg=(16, 10, 6))
        cord(mb, R, [(-.05, .05 + side * .045, z), (.06, .05, z), (.22, .05 - side * .055, z)], .013, STEEL)
    rivet_at = (.06, .05, z + .02)
    solid(mb, rivet_at, [(.022, -.01), (.016, .008), (.001, .014)], COPPER, seg=(10, 6, 4))
    rubble(mb, R, 5, (-.6, .6, .2, .5), .08, .18)
    base_grass(mb, R, .72, .60, 13, (.14, .34))


# ---------- 5. lanterna di rame a terra (tavola 128)
def flame(mb, c, h, r):
    solid(mb, c, [(r * .2, 0), (r, h * .24), (r * .62, h * .6), (.001, h)], (.92, .60, .12), seg=(10, 7, 5))
    solid(mb, (c[0], c[1] - r * .55, c[2] + h * .06), [(r * .1, 0), (r * .52, h * .2), (.001, h * .55)],
          (.92, .90, .62), seg=(8, 6, 4))


def candle(mb, R, c, r, h):
    wax = (.92, .80, .54)
    solid(mb, c, [(r * 1.25, 0), (r, h * .14), (r * .96, h), (r * .80, h * 1.03), (.001, h * .95)], wax)
    for i in range((7, 4, 0)[LOD]):                                         # colature
        a = i * .9 + R.uniform(-.2, .2)
        low = R.uniform(.35, .8)
        solid(mb, (c[0] + r * .97 * math.cos(a), c[1] + r * .97 * math.sin(a), c[2] + h * low),
              [(.001, 0), (r * .22, h * .06), (r * .13, h * (1 - low))], wax, seg=(8, 5, 4))
    cord(mb, R, [(c[0], c[1], c[2] + h * .94), (c[0], c[1], c[2] + h + r * .35)], r * .07, (.20, .14, .10))
    flame(mb, (c[0], c[1], c[2] + h + r * .28), r * 2.3, r * .55)


def copper_lantern(mb, R):
    solid(mb, (0, 0, -.01), [(.001, 0), (.175, 0), (.175, .035), (.150, .05), (.145, .11), (.165, .125),
                             (.160, .14), (.001, .14)], PEWTER, seg=(24, 14, 8))
    for i in range((10, 6, 0)[LOD]):                                        # feritoie
        a = 2 * math.pi * i / 10
        solid(mb, (.146 * math.cos(a), .146 * math.sin(a), .058), [(.001, 0), (1, .25), (1, .75), (.001, 1)],
              (.16, .09, .05), scale=(.012, .012, .045), seg=(6, 5, 3))
    for a in (-2.2, -.9):                                                   # manopole
        solid(mb, (.15 * math.cos(a), .15 * math.sin(a), .085), [(.032, 0), (.032, .04), (.001, .048)], COPPER,
              rot=rz(a) @ ry(math.pi / 2), seg=(12, 8, 5))
    bowl(mb, (0, 0, .13), .075, COPPER)
    candle(mb, R, (0, 0, .15), .034, .085)
    for k in range(4):                                                      # montanti, gabbia aperta
        a = math.pi / 4 + math.pi / 2 * k + .25
        cord(mb, R, [(.135 * math.cos(a), .135 * math.sin(a), .13), (.135 * math.cos(a), .135 * math.sin(a), .385)],
             .016 if k != 2 else .010, COPPER)
    for z in (.145, .372):
        ring(mb, (0, 0, z), .137, .011, COPPER, region=PLASTER, seg=(24, 14, 8))
    solid(mb, (0, 0, .37), [(.001, 0), (.165, 0), (.168, .02), (.135, .035), (.095, .065), (.088, .07), (.088, .12),
                            (.105, .128), (.075, .155), (.020, .175), (.001, .178)], PEWTER, seg=(24, 14, 8))
    for i in range((9, 6, 0)[LOD]):
        a = 2 * math.pi * i / 9
        solid(mb, (.089 * math.cos(a), .089 * math.sin(a), .448), [(.001, 0), (1, .3), (1, .7), (.001, 1)],
              (.16, .09, .05), scale=(.008, .008, .032), seg=(6, 5, 3))
    ring(mb, (0, 0, .576), .030, .008, PEWTER, rot=rx(math.pi / 2), region=PLASTER, seg=(12, 8, 5))
    bail = [(-.165, 0, .34), (-.165, 0, .52), (-.12, 0, .62), (-.05, 0, .645), (.05, 0, .645), (.12, 0, .62),
            (.165, 0, .52), (.165, 0, .34)]
    cord(mb, R, bail, .009, PEWTER)
    wood(mb, R, (-.065, 0, .647), (.065, 0, .647), .022, .022)
    cord(mb, R, [(.168, -.01, .50), (.20, -.03, .34), (.205, -.04, .20), (.18, -.04, .22), (.168, -.01, .36)], .009)
    wrap(mb, (.165, 0, .44), (.165, 0, .54), 0, 1, .014, 3)
    for k in range(5):
        a = k * 1.3 + .5
        rock(mb, random.Random(R.random()), (.29 * math.cos(a), .27 * math.sin(a), .008), (.07, .06, .045), CHALK,
             chips=3, n=(3, 2, 2), ground=0.0)
    base_grass(mb, R, .27, .26, 5, (.05, .11), ears=False)


# ---------- 6. nicchia di pietra con candela (tavola 128)
def candle_niche(mb, R):
    pale, warm = (1.0, .96, .86), (1.0, .82, .56)
    for x, w in ((-.24, .46), (.245, .45)):                                 # soglia
        stone(mb, R, (x, -.02, .09), (w, .48, .20), pale)
    for side in (-1, 1):
        z = .185
        for h in (.19, .17, .18):
            stone(mb, R, (side * .315 + R.uniform(-.01, .01), .0, z + h / 2), (.18, .34, h * 1.04),
                  R.choice((pale, CHALK, WARM)), n=(6, 4, 2))
            z += h
    for i in range(7):                                                      # arco a conci
        a = math.pi * (i + .5) / 7
        stone(mb, R, (.315 * math.cos(a), 0, .73 + .315 * math.sin(a)), (.175, .35, .158), R.choice((pale, CHALK)),
              tilt=math.pi / 2 - a, ground=None, n=(5, 4, 2))
    for i, (x, z, w, h) in enumerate(((-.13, .29, .25, .20), (.12, .29, .24, .20), (-.02, .48, .46, .19),
                                      (-.11, .665, .24, .18), (.12, .665, .22, .18), (0, .84, .44, .19),
                                      (0, .96, .24, .08))):
        stone(mb, R, (x, .13, z), (w, .10, h), warm, ground=None, n=(5, 3, 2))
    bowl(mb, (0, -.11, .19), .125, COPPER)
    candle(mb, R, (0, -.11, .21), .058, .21)
    for k in range(9):                                                      # rametti di paglia
        side = 1 if k < 6 else -1
        p = Vector((side * R.uniform(.02, .10), -.19 + R.uniform(-.02, .02), .197))
        d = Vector((side, R.uniform(-.55, .2), R.uniform(0, .25))).normalized()
        cord(mb, R, [p, p + d * .15], .004, (.86, .64, .24))
        solid(mb, p + d * .15, [(.001, 0), (.011, .025), (.001, .07)], GRAIN,
              rot=d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), seg=(6, 5, 3))
    rubble(mb, R, 7, (-.52, .52, -.28, .26), .07, .15)
    base_grass(mb, R, .50, .32, 11, (.10, .28))


# ---------- 7. lucerna di coccio su mensola a palo (tavola 128)
def oil_lamp_shelf(mb, R):
    wood(mb, R, (0, .14, -.15), (0, .14, 1.45), .065, .055)
    for x in (-.17, .17):
        board(mb, R, (x, .075, 1.20), (.32, .045, .42), long=2)
    board(mb, R, (0, -.06, 1.04), (.66, .34, .055))
    for x in (-.23, .23):
        wood(mb, R, (x * .2, .11, .76), (x, -.14, 1.00), .028, .024)
    wood(mb, R, (-.30, .04, 1.015), (.30, .04, 1.015), .024)
    lashing(mb, R, (0, .14, .78), .072, .12)
    lashing(mb, R, (0, .14, 1.38), .068, .08, coils=3)
    z = 1.065
    solid(mb, (-.03, -.08, z), [(.001, 0), (.072, 0), (.122, .045), (.130, .075), (.110, .112), (.078, .128),
                                (.090, .148), (.070, .146), (.052, .122), (.001, .118)], CLAY, seg=(24, 14, 8))
    solid(mb, (.03, -.08, z + .075), [(.070, 0), (.045, .065), (.028, .11), (.020, .125), (.001, .122)], CLAY,
          rot=ry(1.22), scale=(.75, 1, 1), seg=(14, 9, 6))
    ring(mb, (-.155, -.08, z + .085), .048, .015, CLAY, rot=rx(math.pi / 2), region=PLASTER, seg=(16, 10, 6))
    flame(mb, (.150, -.08, z + .128), .11, .022)
    bowl(mb, (.23, -.02, z), .06)
    cloth(mb, R, (.12, -.235, z + .003), (.30, -.235, z + .003), .24, RUST, ragged=.2)
    rubble(mb, R, 6, (-.3, .3, -.05, .34), .09, .18)
    base_grass(mb, R, .34, .30, 9, (.10, .26))


def box(w, d, h):
    return [((-w / 2, -d / 2, 0), (w / 2, d / 2, h))]


# nome: (funzione, scatole di collisione (min, max), seme)
PIECES = {
    "stall_food": (stall_food, [((-1.12, -.52, 0), (1.12, .52, .92))] +
                   [((x - .07, y - .07, .92), (x + .07, y + .07, 2.2)) for x in (-.98, .98) for y in (-.46, .46)], 277),
    "grain_sacks": (grain_sacks, [((-.80, -.05, 0), (.85, .55, .75)), ((-.90, -.55, 0), (.70, -.05, .32))], 281),
    "cheese_crate": (cheese_crate, box(1.08, .90, .50), 283),
    "stump_tools": (stump_tools, box(.70, .64, .60), 293),
    "copper_lantern": (copper_lantern, None, 307),
    "candle_niche": (candle_niche, [((-.48, -.26, 0), (.48, .22, 1.12))], 311),
    "oil_lamp_shelf": (oil_lamp_shelf, [((-.33, -.23, 0), (.33, .21, 1.20))], 313),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "food_stats.json")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
