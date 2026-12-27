"""Attrezzi da aia e da granaio delle Hollow Plains (tavola approvata hollow-plains-dettagli-2-strumenti), in Blender,
zero crediti (D-055): correggiato, falce e falcetto appoggiati a un palo, forcone, vaglio di vimini, macina a mano
sul telaio, secchio di grano, carretto col sacco, mola.
Uso: python hollow_plains_granai_tools.py [cartella uscita] [nome ...]   (Blender 5.3 come modulo bpy)
Uscita predefinita: assets/art/3d/environments/hollow_plains/<nome>/<nome>{,_LOD1,_LOD2,_collision}.glb.
Primitive di hollow_plains_granai.py (lette, non modificate), atlante di hp_house_kit: nessuna texture nuova.
X = larghezza, Z in alto, -Y davanti, origine a terra. Misure a portata di Wren (1,70 m): in granai_tools_stats.json."""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(f"{HERE}/hollow_plains_granai.py", encoding="utf-8").read()
exec(compile(_src[:_src.index("\n# nome: (funzione")], "hollow_plains_granai.py", "exec"), globals())

# Godot tiene i colori dei vertici a 8 bit: nessuna tinta oltre 1, la luminosita' viene dalla zona dell'atlante
STEEL = K["rect"](2070, 3600, 130, 130)          # ferro dell'atlante senza chiodi (cerchi, perni, cerniere)
BRIGHT = STONES[5]                                # lame: la pietra chiara tinta di grigio freddo fa l'acciaio
STRAW_R = K["rect"](330, 3150, 260, 380)          # steli di paglia: vimini e corde
STEEL_T = (.40, .43, .52)
EDGE_T = (.68, .72, .82)
IRON_T = (1.0, .82, .68)                          # ferro arrugginito
GOLD = (1.0, .84, .36)
OAK = (1.0, .78, .54)


# ---------- primitive degli attrezzi
def spline(points, per=(6, 3, 1)):
    """Catmull-Rom per i punti dati, `per` tratti per intervallo secondo il LOD."""
    p = [Vector(q) for q in points]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    n, out = per[LOD], []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    out.append(p[-2])
    return out


def tube(mb, pts, radius, region, tint, sides=(9, 6, 4), caps=True, closed=False, twist=0.0):
    """Tubo lungo una spezzata; `radius` numero o funzione di t; `twist` > 0 lo costolona come una corda."""
    pts = [Vector(p) for p in pts]
    n, m = sides[LOD], len(pts)
    lens = [0.0]
    for a, b in zip(pts, pts[1:]):
        lens.append(lens[-1] + (b - a).length)
    total = max(lens[-1], 1e-6)
    vs, cs, sx = [], [], None
    for i, p in enumerate(pts):
        ax = (pts[(i + 1) % m if closed else min(m - 1, i + 1)] - pts[i - 1 if (i or closed) else 0]).normalized()
        if sx is None:
            sx = ax.orthogonal().normalized()
        sx = (sx - ax * sx.dot(ax)).normalized()
        sy = ax.cross(sx)
        t = lens[i] / total
        r = radius(t) if callable(radius) else radius
        for j in range(n + 1):
            a = 2 * math.pi * j / n
            q = r * (1 + (.18 * math.sin(3 * a + lens[i] * 190) if twist and LOD == 0 else 0))
            vs.append(p + sx * math.cos(a) * q + sy * math.sin(a) * q)
            cs.append(tuple(c * (.86 + .14 * math.sin(a + 1.2)) for c in tint))
    faces, us = [], []
    w = n + 1
    rings = m if closed else m - 1
    for i in range(rings):
        k = (i + 1) % m
        u0, u1 = lens[i] / 2.2, (lens[i + 1] if i + 1 < m else total) / 2.2
        for j in range(n):
            faces.append((i * w + j, i * w + j + 1, k * w + j + 1, k * w + j))
            v0, v1 = .06 + .88 * (1 - abs(2 * j / n - 1)), .06 + .88 * (1 - abs(2 * (j + 1) / n - 1))
            us.append([uv(region, u0, v0), uv(region, u0, v1), uv(region, u1, v1), uv(region, u1, v0)])
    table = {(k, v): us[k][q] for k, f in enumerate(faces) for q, v in enumerate(f)}
    mb.add(vs, faces, lambda fi, i: table[(fi, i)], cs)
    if caps and not closed:
        for end, order in ((0, -1), (m - 1, 1)):
            ring = vs[end * w:end * w + n][::order]
            mb.add(ring, [tuple(range(n))], [uv(region, .02 + .03 * math.cos(j * 6.283 / n),
                                                .5 + .3 * math.sin(j * 6.283 / n)) for j in range(n)],
                   [tuple(c * .7 for c in tint)] * n)


def ring(mb, c, radius, thick, axis, region, tint, seg=(18, 10, 6), sides=(6, 4, 3), twist=0.0):
    """Anello chiuso attorno ad `axis`."""
    axis = Vector(axis).normalized()
    a = axis.orthogonal().normalized()
    b = axis.cross(a)
    n = seg[LOD]
    tube(mb, [Vector(c) + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * radius
              for i in range(n)], thick, region, tint, sides=sides, closed=True, twist=twist)


def wrap(mb, a, b, radius, coils=5, r=.008):
    """Legatura di corda: giri stretti fra due punti di un'asta."""
    a, b = Vector(a), Vector(b)
    coils = (coils, 3, 1)[LOD]
    for i in range(coils):
        ring(mb, a.lerp(b, (i + .5) / coils), radius, r if LOD == 0 else (b - a).length / coils * .5, b - a, STRAW_R,
             (.82, .66, .42), seg=(10, 7, 5), sides=(5, 4, 3))


def steel(mb, spine, widths, normal, thick=.008):
    """Lama: dorso, due costole e filo lungo `spine`; il filo sta dalla parte di tangente x normale."""
    spine = [Vector(p) for p in spine]
    normal = Vector(normal).normalized()
    m = len(spine)
    vs, cs = [], []
    for i, p in enumerate(spine):
        tg = (spine[min(m - 1, i + 1)] - spine[max(0, i - 1)]).normalized()
        out = tg.cross(normal).normalized()
        t = i / (m - 1)
        w = widths(t)
        th = thick * (1 - .7 * t)
        vs += [p - out * w * .5, p + normal * th * .5, p + out * w * .5, p - normal * th * .5]
        rust = .80 + .20 * math.sin(i * 2.3) * math.sin(i * .9)
        cs += [(.55 * rust, .40 * rust, .30 * rust), tuple(c * rust for c in STEEL_T), EDGE_T,
               tuple(c * rust for c in STEEL_T)]
    faces = []
    for i in range(m - 1):
        for j in range(4):
            faces.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j))
    faces += [(3, 2, 1, 0), tuple((m - 1) * 4 + j for j in range(4))]
    # verso delle facce: tangente x normale decide la mano
    probe = (vs[1] - vs[0]).cross(vs[4] - vs[0])
    if probe.dot(normal) < 0:
        faces = [f[::-1] for f in faces]
    us = [uv(BRIGHT, (k // 4) / (m - 1), (0, .5, 1, .5)[k % 4]) for k in range(len(vs))]
    mb.add(vs, faces, us, cs, smooth=False)


def kernel(mb, p, size, yaw, tint, tilt=0.0):
    """Chicco: ottaedro allungato."""
    p = Vector(p)
    a = Vector((math.cos(yaw), math.sin(yaw), tilt)).normalized() * size
    b = Vector((-math.sin(yaw), math.cos(yaw), 0)) * size * .48
    c = Vector((0, 0, size * .42))
    vs = [p + a, p + b, p - a, p - b, p + c, p - c]
    fs = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]
    us = [uv(THATCH, x, y) for x, y in ((.30, .55), (.32, .57), (.34, .55), (.32, .53), (.32, .56), (.32, .54))]
    mb.add(vs, fs, us, [tint] * 6, smooth=False)


def grains(mb, R, count, height, size=.016):
    """Manciata di chicchi: `height(r)` rende (x, y, z) da un generatore proprio."""
    r = random.Random(R.random())
    for i in range((count, count // 4, 0)[LOD]):
        k = r.uniform(.85, 1.2)
        kernel(mb, height(r), size * (1, 1.8, 1)[LOD] * r.uniform(.8, 1.2), r.uniform(0, 6.28),
             (GOLD[0] * k, GOLD[1] * k, GOLD[2] * k), r.uniform(-.3, .3))


def straws(mb, R, cx, cy, rx, ry, count, z=.008, length=(.10, .26)):
    """Paglia sparsa a terra (superficie a due facce, serve anche all'export)."""
    r = random.Random(R.random())
    for i in range((count, count // 2, max(6, count // 5))[LOD]):
        a, d = r.uniform(0, 6.28), math.sqrt(r.random())
        p = Vector((cx + rx * d * math.cos(a), cy + ry * d * math.sin(a), z + r.uniform(0, .014)))
        yaw, ln = r.uniform(0, 6.28), r.uniform(*length)
        along = Vector((math.cos(yaw), math.sin(yaw), r.uniform(-.02, .08))) * ln / 2
        side = Vector((-math.sin(yaw), math.cos(yaw), 0)) * .006 * (1, 1.7, 3)[LOD]
        u = r.uniform(.05, .9)
        mb.add([p - along - side, p - along + side, p + along], [(0, 1, 2)],
               [uv(THATCH, u, .25), uv(THATCH, u + .04, .25), uv(THATCH, u + .02, .6)], [(1.0, .92, .72)] * 3, mat=1)


def wheel(mb, R, c, radius, width, spokes=8):
    """Ruota di carro nel piano XZ: gavelli di legno, cerchione di ferro, raggi e mozzo."""
    c = Vector(c)
    n = (24, 14, 9)[LOD]
    for r0, r1, half, region, tint in ((radius * .80, radius * .95, width / 2, K["WOODS"][1], (.90, .70, .50)),
                                       (radius * .95, radius, width * .56, STEEL, IRON_T)):
        vs, us, cs, fs = [], [], [], []
        prof = ((r0, -half), (r1, -half), (r1, half), (r0, half), (r0, -half))
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            for k, (rr, y) in enumerate(prof):
                vs.append(c + Vector((rr * math.cos(a), y, rr * math.sin(a))))
                us.append(uv(region, abs((i / n * 4) % 2 - 1), (.1, .4, .6, .9, .1)[k]))
                cs.append(tint)
        for i in range(n):
            for k in range(4):
                q = i * 5 + k
                fs.append((q, q + 5, q + 6, q + 1))
        mb.add(vs, fs, us, cs, smooth=False)
    r = random.Random(R.random())
    for i in range(spokes):
        a = 2 * math.pi * (i + .5) / spokes
        d = Vector((math.cos(a), 0, math.sin(a)))
        tube(mb, [c + d * radius * .12, c + d * radius * .82], lambda t: .026 - .006 * t, K["WOODS"][2], OAK,
             sides=(7, 5, 3), caps=False)
    tube(mb, [c + Vector((0, -width * 1.2, 0)), c + Vector((0, width * 1.2, 0))], radius * .17, K["WOODS"][5],
         (.85, .66, .46), sides=(12, 8, 5))
    for s in (-1, 1):
        ring(mb, c + Vector((0, s * width * .95, 0)), radius * .175, .012, (0, 1, 0), STEEL, IRON_T, seg=(14, 9, 6))
    tube(mb, [c + Vector((0, -width * 1.5, 0)), c + Vector((0, width * 1.5, 0))], radius * .06, STEEL, IRON_T,
         sides=(8, 6, 4))


def disc(mb, c, radius, thick, hole, axis, tint, region):
    """Pietra da macina: disco forato con gli spigoli smussati, faccia in texture di pietra piana."""
    n = (28, 16, 10)[LOD]
    axis = Vector(axis).normalized()
    a = axis.orthogonal().normalized()
    b = axis.cross(a)
    c = Vector(c)
    h, bev = thick / 2, .018
    prof = [(hole, -h), (radius - bev, -h), (radius, -h + bev), (radius, h - bev), (radius - bev, h), (hole, h),
            (hole, -h)]
    for k, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
        vs, us, cs = [], [], []
        for i in range(n + 1):
            t = 2 * math.pi * i / n
            d = a * math.cos(t) + b * math.sin(t)
            for rr, z in ((r0, z0), (r1, z1)):
                wob = 1 + (.012 * math.sin(5 * t) + .008 * math.sin(11 * t + 2) if rr > hole * 1.5 else 0)
                vs.append(c + d * rr * wob + axis * z)
                if k in (0, 4):
                    us.append(uv(region, .5 + .48 * rr / radius * math.cos(t), .5 + .48 * rr / radius * math.sin(t)))
                else:
                    us.append(uv(region, abs((i / n * 6) % 2 - 1), .3 + .25 * (z / thick + .5)))
                shade = .45 if k == 5 else (.82 if k in (1, 3) else 1.0)
                cs.append(tuple(j * shade for j in tint))
        fs = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
        mb.add(vs, fs, us, cs, smooth=k == 2)


def slab(mb, R, c, size, rot=None, long=0):
    """Asse dal colore caldo della tavola."""
    base = len(mb.c)
    plank(mb, R, c, size, rot, long=long)
    mb.c[base:] = [(min(1, v[0] * 1.10), v[1] * .90, v[2] * .68) for v in mb.c[base:]]


def cylinder(mb, a, b, r, region, tint, sides=(10, 7, 5)):
    tube(mb, [a, b], r, region, tint, sides=sides)


# ---------- 1. palo con correggiato, falce fienaia e falcetto appoggiati
def tools_post(mb, R):
    r = random.Random(R.random())
    straws(mb, R, 0, -.05, .75, .5, 110)
    log(mb, r, (0, 0, -.2), (.01, .01, 1.46), .085, .072, wob=.10)
    for i in range(4):
        a = i * 1.57 + .6
        stone(mb, R, (.14 * math.cos(a), .14 * math.sin(a), .03), (.17, .13, .11), yaw=a, ground=None, n=(4, 3, 2))
    # falce: manico curvo di 1,7 m, due pioli, lama di 70 cm posata a terra
    heel = Vector((-.50, -.30, .085))
    snath = spline([heel, (-.42, -.27, .38), (-.24, -.17, .80), (-.13, -.11, 1.22), (-.085, -.085, 1.50),
                    (.02, -.09, 1.66)])
    tube(mb, snath, lambda t: .029 - .006 * t, K["WOODS"][4], OAK)
    for p, d in (((-.29, -.20, .70), (.14, -.07, .05)), ((-.125, -.11, 1.26), (.15, -.06, -.02))):
        p = Vector(p)
        cylinder(mb, p, p + Vector(d), .019, K["WOODS"][6], OAK)
    spine = spline([heel + Vector((.0, -.03, -.03)), (-.62, -.44, .035), (-.86, -.49, .028), (-1.08, -.42, .025),
                    (-1.21, -.29, .022)], (7, 3, 1))
    steel(mb, spine, lambda t: .115 * (1 - t ** 1.6) + .004, (0, 0, 1), .012)
    cylinder(mb, heel + Vector((-.02, -.05, -.035)), heel + Vector((.02, .03, .01)), .024, STEEL, IRON_T)
    wrap(mb, snath[0], snath[0].lerp(Vector((-.42, -.27, .38)), .42), .036, coils=6, r=.009)
    # correggiato: manico di 1,35 m, anello, fune e vetta che pende
    foot, top = Vector((.66, -.10, .02)), Vector((.085, -.035, 1.36))
    tube(mb, [foot, top], lambda t: .026 - .003 * t, K["WOODS"][1], OAK)
    d = (top - foot).normalized()
    wrap(mb, top - d * .13, top - d * .02, .030, coils=5)
    ring(mb, top + d * .025, .032, .008, (0, 1, .2), STEEL, IRON_T, seg=(12, 8, 5))
    cord = spline([top + d * .03, (.15, -.11, 1.37), (.27, -.17, 1.21), (.33, -.19, 1.03), (.36, -.20, .94)], (7, 3, 2))
    tube(mb, cord, .017, PLASTER, (.70, .55, .34), sides=(8, 5, 3), twist=1)
    ring(mb, (.362, -.20, .915), .034, .009, (0, 1, 0), STEEL, IRON_T, seg=(12, 8, 5))
    a, b = Vector((.368, -.20, .875)), Vector((.43, -.215, .46))
    tube(mb, [a, a.lerp(b, .06), a.lerp(b, .94), b], lambda t: .058 if .03 < t < .97 else .047, K["WOODS"][5],
         (1.0, .74, .50), sides=(12, 8, 5))
    for t in (.14, .86):
        ring(mb, a.lerp(b, t), .059, .006, b - a, STEEL, IRON_T, seg=(14, 9, 6))
    # falcetto: manico fasciato a terra, lama a mezza luna
    f0, f1 = Vector((-.27, -.42, .025)), Vector((-.23, -.29, .25))
    tube(mb, [f0, f1], .022, K["WOODS"][2], OAK)
    ring(mb, f0, .018, .011, f1 - f0, K["WOODS"][5], OAK, seg=(10, 7, 5))
    wrap(mb, f0.lerp(f1, .45), f1, .025, coils=6, r=.006)
    up = (f1 - f0).normalized()
    tang = f1 + up * .08
    cylinder(mb, f1 - up * .01, tang, .011, STEEL, IRON_T)
    side = Vector((1, .15, 0)).normalized()
    normal = side.cross(up).normalized()
    u2 = normal.cross(side).normalized()
    cen = tang + side * .11 + u2 * .10
    arc = []
    n = (22, 11, 6)[LOD]
    a0, a1 = math.radians(222), math.radians(-18)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        arc.append(cen + (side * math.cos(a) + u2 * math.sin(a)) * .15)
    steel(mb, arc, lambda t: (.018 + .040 * math.sin(math.pi * min(1, t * 1.15)) ) * (1 - t ** 4) + .003, -normal
          if (arc[1] - arc[0]).cross(-normal).dot(arc[0] - cen) > 0 else normal, .009)


# ---------- 2. forcone a quattro rebbi piantato nella paglia
def pitchfork(mb, R):
    straws(mb, R, 0, 0, .46, .40, 170, z=.01, length=(.12, .34))
    lathe(mb, (0, 0, -.02), [(.24, 0), (.19, .025), (.09, .05), (.001, .06)], THATCH, (.95, .84, .60), seg=(14, 9, 6))
    axis = Vector((.20, .06, 1)).normalized()
    wide = Vector((1, -.15, 0))
    wide = (wide - axis * wide.dot(axis)).normalized()
    bend = wide.cross(axis).normalized()                        # la curva dei rebbi
    base = Vector((0, 0, .02))

    def at(s, w=0.0, b=0.0):
        return base + axis * s + wide * w + bend * b

    for w in (-.13, -.044, .044, .13):
        tube(mb, spline([at(0, w * .92, .035), at(.12, w, -.012), at(.25, w, -.035), at(.33, w * .96, -.012),
                         at(.37, w * .80, 0)]), lambda t: .004 + .008 * min(1, t * 2.2), BRIGHT, STEEL_T,
             sides=(7, 5, 3))
    tube(mb, spline([at(.37, -.106), at(.40, -.06), at(.41, 0), at(.40, .06), at(.37, .106)]), .014, STEEL, IRON_T)
    cylinder(mb, at(.40), at(.56), .019, STEEL, IRON_T)
    cylinder(mb, at(.53), at(.66), .026, STEEL, IRON_T)
    tube(mb, spline([at(.63), at(1.05, 0, -.012), at(1.45, 0, -.012), at(1.78)]), .022, K["WOODS"][1], OAK)
    ring(mb, at(1.79), .016, .012, axis, K["WOODS"][5], OAK, seg=(10, 7, 5))


# ---------- 3. vaglio di vimini con la pula
def winnow_basket(mb, R):
    n = (44, 24, 14)[LOD]
    rx, ry, front = .40, .37, -.25

    def rim(a):
        x, y = rx * math.cos(a), max(front, ry * math.sin(a))
        z = .055 + .175 * max(0, (y - front) / (ry - front)) ** .8
        return Vector((x, y, z))

    def sheet(levels, lift, inward, tint):
        vs, us, cs, fs = [], [], [], []
        for q, (s, k) in enumerate(levels):
            for i in range(n + 1):
                p = rim(2 * math.pi * i / n)
                v = Vector((p.x * s, p.y * s, .012 + lift + (p.z - .012) * k))
                vs.append(v)
                us.append(uv(STRAW_R, .5 + v.x * 1.15, .5 + v.y * 1.15))
                shade = .80 + .30 * k
                cs.append(tuple(c * shade for c in tint))
        w = n + 1
        for q in range(len(levels) - 1):
            for i in range(n):
                f = (q * w + i, q * w + i + 1, (q + 1) * w + i + 1, (q + 1) * w + i)
                fs.append(f[::-1] if inward else f)
        mb.add(vs, fs, us, cs)

    levels = [(.001, 0), (.55, 0), (.80, .10), (.92, .42), (1.0, 1.0)]
    sheet(levels, .012, False, (1.0, .86, .60))                # dentro (visto dall'alto)
    sheet(levels, -.008, True, (.66, .52, .34))                # fuori
    edge = [rim(2 * math.pi * i / n) + Vector((0, 0, .008)) for i in range(n)]
    tube(mb, edge, .028, STRAW_R, (.90, .72, .44), sides=(8, 5, 3), closed=True, twist=1)
    if LOD < 2:
        for k in (.45, .75):                                     # cordoli dell'intreccio
            s = .80 + .2 * k
            pts = [Vector((p.x * s * .985, p.y * s * .985, .028 + (p.z - .012) * k * .9)) for p in edge]
            tube(mb, pts, .008, STRAW_R, (.72, .57, .36), sides=(5, 4, 3), closed=True)
    for i in range((16, 8, 0)[LOD]):                             # stecche radiali
        a = 2 * math.pi * (i + .5) / (16, 8, 1)[LOD]
        p = rim(a)
        tube(mb, [Vector((0, 0, .028)), Vector((p.x * .55, p.y * .55, .028)), Vector((p.x * .86, p.y * .86,
                  .028 + p.z * .22)), Vector((p.x * .98, p.y * .98, p.z * .88))], .0065, STRAW_R, (.70, .54, .34),
             sides=(5, 4, 3), caps=False)
    wrap(mb, (-.40, -.02, .11), (-.38, .07, .14), .036, coils=4, r=.008)
    wrap(mb, (.38, .07, .14), (.40, -.02, .11), .036, coils=4, r=.008)

    def inside(r):
        d, a = math.sqrt(r.random()), r.uniform(0, 6.28)
        return (.04 + .22 * d * math.cos(a), -.05 + .18 * d * math.sin(a), .036 + .028 * (1 - d * d) + r.random() * .008)
    grains(mb, R, 260, inside, .012)
    straws(mb, R, .02, -.03, .24, .18, 70, z=.045, length=(.07, .17))
    straws(mb, R, .30, -.36, .24, .13, 46)
    straws(mb, R, -.33, -.24, .12, .12, 16)


# ---------- 4. macina a mano sul suo telaio
QX, QY, QH = .36, .31, .50


def quern(mb, R):
    r = random.Random(R.random())
    for x in (-QX, QX):
        for y in (-QY, QY):
            slab(mb, r, (x, y, QH / 2 + .01), (.085, .085, QH + .02), long=2)
    for y in (-QY, QY):
        slab(mb, r, (0, y, QH - .08), (2 * QX - .07, .05, .14))
        slab(mb, r, (0, y, .16), (2 * QX - .07, .04, .07))
    for x in (-QX, QX):
        slab(mb, r, (x, 0, QH - .08), (.05, 2 * QY - .07, .14), long=1)
        slab(mb, r, (x, 0, .16), (.04, 2 * QY - .07, .07), long=1)
    for i in range(5):                                           # piano sotto la macina
        x = -QX + .072 + i * (2 * QX - .144) / 4
        slab(mb, r, (x, 0, QH - .035), (.140, 2 * QY - .06, .05), long=1)
    disc(mb, (-.02, 0, QH + .035), .315, .09, .05, (0, 0, 1), (.80, .72, .58), STONES[3])
    disc(mb, (-.02, 0, QH + .175), .285, .18, .052, (0, 0, 1), (.98, .88, .70), STONES[9])
    cylinder(mb, (-.02, 0, QH), (-.02, 0, QH + .19), .030, K["ENDS"][0], (.6, .5, .4))
    # cassetta della farina sul fianco destro
    x0, x1, z = QX + .045, QX + .235, QH - .12
    slab(mb, r, ((x0 + x1) / 2, 0, z), (x1 - x0, .46, .030), long=1)
    for y in (-.235, .235):
        slab(mb, r, ((x0 + x1) / 2, y, z + .055), (x1 - x0, .028, .11))
    slab(mb, r, (x1, 0, z + .055), (.028, .50, .11), long=1)
    lathe(mb, ((x0 + x1) / 2, 0, z + .012), [(.085, 0), (.06, .022), (.03, .035), (.001, .040)], PLASTER,
          (1.0, .96, .80), seg=(12, 8, 5))
    # manovella davanti a sinistra: perno nella pietra, gomito e impugnatura di legno
    pin = Vector((-.17, -.24, QH + .14))
    elbow = Vector((-.24, -.43, QH + .13))
    low = Vector((-.24, -.435, QH - .14))
    tube(mb, [pin, elbow, low, low + Vector((-.04, -.02, 0))], .014, STEEL, IRON_T, sides=(8, 6, 4))
    cylinder(mb, pin + Vector((0, .02, 0)), pin + (elbow - pin) * .2, .028, STEEL, IRON_T)
    cylinder(mb, low + Vector((-.03, -.015, 0)), low + Vector((-.17, -.08, 0)), .028, K["WOODS"][2], OAK)

    def spill(r_):
        return ((x0 + x1) / 2 + r_.gauss(0, .035), r_.gauss(0, .07), z + .022 + r_.random() * .02)
    grains(mb, R, 70, spill, .011)
    straws(mb, R, .1, -.05, .65, .52, 60)


QUERN_BOXES = [aabb((-.40, -.36, 0), (.40, .36, QH)), box((-.02, 0, QH + .14), (.52, .52, .28)),
               box((-.02, 0, QH + .14), (.52, .52, .28), math.pi / 4), aabb((.40, -.26, QH - .14), (.61, .26, QH))]


# ---------- 5. secchio colmo di grano
def grain_bucket(mb, R):
    r = random.Random(R.random())
    H, r0, r1 = .44, .215, .255
    staves = (20, 14, 9)[LOD]
    for i in range(staves):
        a = 2 * math.pi * (i + .5) / staves
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        h = H + r.uniform(-.008, .012)
        tint = r.uniform(.82, 1.02)
        pts = []
        for rad, z in ((r0, 0), (r1, h), (r1 - .028, h), (r0 - .028, .03)):
            half = math.pi * rad / staves * .97
            pts.append((d * rad - s * half + Vector((0, 0, z)), d * rad + s * half + Vector((0, 0, z))))
        region = K["WOODS"][i % 8]
        col = (min(1, tint), tint * .78, tint * .56)
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            K["quad"](mb, [tuple(p[0]), tuple(p[1]), tuple(q[1]), tuple(q[0])], region,
                      tuple(c * (1, .9, .55)[k] for c in col), [(.1, .1), (.1, .25), (.6, .25), (.6, .1)])
    for z, rad in ((.075, r0 + .012), (.33, r0 + (r1 - r0) * .75 + .006)):
        lathe(mb, (0, 0, z - .024), [(rad, 0), (rad + .007, .003), (rad + .011, .045), (rad + .004, .048)], STEEL,
              IRON_T, seg=(28, 18, 10))
    lathe(mb, (0, 0, H - .045), [(r1 - .022, 0), (.19, .035), (.10, .075), (.001, .092)], THATCH, (1.0, .80, .40),
          seg=(24, 14, 9))

    def heap(r_):
        d, a = math.sqrt(r_.random()) * .225, r_.uniform(0, 6.28)
        t = d / .23
        return (d * math.cos(a), d * math.sin(a), H - .040 + .092 * (1 - t ** 1.7) + r_.random() * .012)
    grains(mb, R, 360, heap, .015)

    def spill(r_):
        return (.25 + abs(r_.gauss(0, .09)), -.18 + r_.gauss(0, .09), .007)
    grains(mb, R, 40, spill, .016)
    # manico di ferro calato davanti, col rullo di legno
    bail = spline([(-r1 - .012, 0, .35), (-.22, -.19, .27), (0, -.29, .225), (.22, -.19, .27), (r1 + .012, 0, .35)],
                  (8, 4, 2))
    tube(mb, bail, .011, STEEL, IRON_T, sides=(7, 5, 3))
    cylinder(mb, (.085, -.272, .236), (.20, -.215, .262), .030, K["WOODS"][2], OAK)
    for x in (-1, 1):
        cylinder(mb, (x * (r1 - .01), 0, .35), (x * (r1 + .025), 0, .35), .030, STEEL, IRON_T)
    straws(mb, R, 0, 0, .46, .40, 40)


# ---------- 6. carretto a mano col sacco
WR, AXLE_X = .36, .12


def handcart(mb, R):
    r = random.Random(R.random())
    bed = .46                                                    # piano di carico
    for i in range(5):
        y = -.28 + i * .14
        slab(mb, r, (.08, y, bed), (1.10, .132, .035))
    for y in (-.37, .37):
        slab(mb, r, (.08, y, bed), (1.20, .065, .085))
        for x in (-.46, .08, .62):
            slab(mb, r, (x, y, bed + .15), (.060, .060, .27), long=2)
        slab(mb, r, (.08, y, bed + .25), (1.22, .055, .075))
        slab(mb, r, (.08, y, bed + .13), (1.10, .025, .065))
        # stanga con l'impugnatura tonda
        tube(mb, spline([(-.45, y, bed - .02), (-.70, y, bed + .02), (-.90, y, bed + .06), (-1.02, y, bed + .065)]),
             .029, K["WOODS"][1], OAK)
        ring(mb, (-1.02, y, bed + .065), .024, .012, (1, 0, -.1), K["WOODS"][5], OAK, seg=(10, 7, 5))
        slab(mb, r, (-.56, y * .92, bed / 2 - .005), (.060, .060, bed + .01), long=2)
    for x in (-.50, .66):
        for z in (.09, .21):
            slab(mb, r, (x, 0, bed + z), (.030, .70, .085), long=1)
    slab(mb, r, (AXLE_X, 0, WR + .02), (.10, .76, .07), long=1)
    cylinder(mb, (AXLE_X, -.55, WR), (AXLE_X, .55, WR), .022, STEEL, IRON_T)
    for y in (-.47, .47):
        wheel(mb, R, (AXLE_X, y, WR), WR, .062, spokes=8)
    # sacco coricato: cuscino gonfio, collo legato verso le stanghe, cuciture
    n, m = (26, 16, 10)[LOD], (16, 10, 6)[LOD]
    vs, us, cs, fs = [], [], [], []
    cen = Vector((.13, 0, bed + .165))

    def bag(t, a):
        x = -math.cos(t)
        s = max(0, math.sin(t)) ** .55
        ca, sa = math.cos(a), math.sin(a)
        y = math.copysign(abs(ca) ** .8, ca) * .30 * s
        z = math.copysign(abs(sa) ** .8, sa) * (.17 if sa > 0 else .15) * s
        fold = .010 * math.sin(a * 5 + x * 7) + .007 * math.sin(x * 17 + a * 2)
        return cen + Vector((x * .43, y * (1 + fold * 3), z + fold * s - (.02 if sa < 0 else 0) * s))

    for j in range(m + 1):
        t = math.pi * j / m
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            vs.append(bag(t, a))
            us.append(uv(PLASTER, abs((i / n * 2) % 2 - 1) * .5, j / m))
            shade = .78 + .24 * max(0, math.sin(a))
            cs.append((.92 * shade, .72 * shade, .46 * shade))
    w = n + 1
    for j in range(m):
        for i in range(n):
            q = j * w + i
            fs.append((q, q + w, q + w + 1, q + 1))
    mb.add(vs, fs, us, cs)
    tube(mb, [cen + Vector((-.40, 0, .01)), cen + Vector((-.47, 0, .05)), cen + Vector((-.54, 0, .085))],
         lambda t: .055 - .03 * math.sin(math.pi * t) + .012 * t, PLASTER, (.86, .66, .42))
    wrap(mb, cen + Vector((-.49, 0, .058)), cen + Vector((-.45, 0, .038)), .043, coils=3, r=.009)
    if LOD < 2:                                                  # cuciture a croce
        for tc, ac in ((1.95, 1.35), (1.15, 2.0)):
            seam = [bag(tc + .075 * k, ac + .06 * math.sin(k)) + Vector((0, 0, .007)) for k in range(-3, 4)]
            tube(mb, seam, .004, K["WOODS"][2], (.75, .55, .36), sides=(4, 3, 3))
            for p in seam[1:-1:1 + LOD]:
                for s in (-1, 1):
                    cylinder(mb, p + Vector((-.016, -.018 * s, -.002)), p + Vector((.016, .018 * s, -.002)), .0035,
                             K["WOODS"][2], (.75, .55, .36), sides=(4, 3, 3))
    straws(mb, R, .08, 0, .54, .32, 90, z=bed + .022)
    for i in range((30, 15, 6)[LOD]):                            # paglia che pende dalla sponda dietro
        y, ln = R.uniform(-.3, .3), R.uniform(.10, .24)
        p = Vector((.67, y, bed + .03))
        mb.add([p + Vector((0, -.008, 0)), p + Vector((0, .008, 0)), p + Vector((ln * .6, R.uniform(-.05, .05), -ln))],
               [(0, 1, 2)], [uv(THATCH, .1, .3), uv(THATCH, .14, .3), uv(THATCH, .12, .7)], [(1.0, .92, .72)] * 3, mat=1)


HANDCART_BOXES = [aabb((-.52, -.41, .30), (.70, .41, .76)), aabb((-1.04, -.40, .46), (-.52, -.34, .56)),
                  aabb((-1.04, .34, .46), (-.52, .40, .56)), aabb((-.60, -.38, 0), (-.52, .38, .46)),
                  aabb((AXLE_X - WR, -.51, 0), (AXLE_X + WR, -.43, 2 * WR)),
                  aabb((AXLE_X - WR, .43, 0), (AXLE_X + WR, .51, 2 * WR))]


# ---------- 7. mola con la vasca dell'acqua e il pedale
GH, GR, GX = .50, .34, -.20


def grindstone(mb, R):
    r = random.Random(R.random())
    for x in (-.50, .50):
        for y in (-.21, .21):
            slab(mb, r, (x, y, (GH + .05) / 2), (.080, .080, GH + .05), long=2)
        slab(mb, r, (x, 0, .17), (.045, .36, .065), long=1)
    for y in (-.21, .21):
        slab(mb, r, (0, y, GH - .075), (1.10, .060, .11))
    slab(mb, r, (0, 0, .17), (.96, .050, .060))
    # vasca di pietra con l'acqua, a destra della mola
    slab(mb, r, (.20, 0, GH - .10), (.60, .36, .035))
    for y in (-.165, .165):
        slab(mb, r, (.20, y, GH - .03), (.62, .035, .12))
    for x in (-.095, .495):
        slab(mb, r, (x, 0, GH - .03), (.035, .30, .12), long=1)
    K["quad"](mb, [(-.08, -.15, GH - .01), (.48, -.15, GH - .01), (.48, .15, GH - .01), (-.08, .15, GH - .01)],
              K["rect"](3656, 3656, 360, 360), (.85, .92, .95))
    zc = GH + .20
    disc(mb, (GX, 0, zc), GR, .11, .035, (0, 1, 0), (.62, .60, .62), STONES[12])
    # supporti dell'asse, asse di ferro, mozzo e manovella
    for y in (-.15, .15):
        slab(mb, r, (GX, y * 1.35, GH + .03), (.20, .075, .09))
        slab(mb, r, (GX, y * 1.35, zc - .075), (.090, .060, .17), long=2)
        cylinder(mb, (GX, y * 1.35 - .035, zc), (GX, y * 1.35 + .035, zc), .055, K["WOODS"][5], OAK)
    cylinder(mb, (GX, -.30, zc), (GX, .27, zc), .022, STEEL, IRON_T)
    cylinder(mb, (GX, -.10, zc), (GX, .10, zc), .065, K["WOODS"][5], OAK, sides=(12, 8, 6))
    elbow = Vector((GX - .10, -.30, zc - .09))
    tube(mb, [(GX, -.29, zc), elbow, elbow + Vector((0, -.04, 0))], .016, STEEL, IRON_T, sides=(8, 6, 4))
    cylinder(mb, elbow + Vector((0, -.02, 0)), elbow + Vector((0, -.14, 0)), .027, K["WOODS"][2], OAK)
    # pedale e tirante
    slab(mb, r, (GX - .12, -.33, .065), (.34, .11, .030), Matrix.Rotation(.12, 4, 'Y'))
    cylinder(mb, (GX - .02, -.20, .15), (GX - .24, -.36, .045), .016, K["WOODS"][1], OAK)
    tube(mb, [(GX - .22, -.335, .08), (elbow.x, -.335, elbow.z)], .009, STEEL, IRON_T, sides=(6, 4, 3))
    for x in (-.50, .50):
        for y in (-.21, .21):
            cylinder(mb, (x, y - math.copysign(.02, y), GH - .075), (x, y + math.copysign(.052, y), GH - .075), .014,
                     STEEL, IRON_T, sides=(8, 6, 4))
    pebbles(mb, R, 18, (-.62, .10, -.30, .26), tint=GREY)
    straws(mb, R, 0, 0, .68, .40, 40)


GRIND_BOXES = [aabb((-.55, -.25, 0), (.55, .25, GH + .05)), aabb((GX - GR, -.07, GH), (GX + GR, .07, GH + .20 + GR)),
               aabb((GX - .09, -.26, GH), (GX + .09, .26, GH + .25))]


# nome: (funzione, scatole di collisione, seme)
PIECES = {
    "granai_tools_post": (tools_post, None, 401),
    "granai_pitchfork": (pitchfork, None, 409),
    "granai_winnow_basket": (winnow_basket, None, 419),
    "granai_quern": (quern, QUERN_BOXES, 421),
    "granai_grain_bucket": (grain_bucket, None, 431),
    "granai_handcart": (handcart, HANDCART_BOXES, 433),
    "granai_grindstone": (grindstone, GRIND_BOXES, 439),
}

_base = open(f"{HERE}/hollow_plains_roadside.py", encoding="utf-8").read()
_tail = _base[_base.index("def build(name, fn"):].replace("roadside_stats.json", "granai_tools_stats.json")
_old = """        for a, b in boxes:
            k = len(vs)
            vs.extend((x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2]))"""
assert _old in _tail
_tail = _tail.replace(_old, """        for corners in boxes:
            k = len(vs)
            vs.extend(corners)""")
exec(compile(_tail, "hollow_plains_roadside.py", "exec"), globals())
