"""Letti di fuoco riutilizzabili, 1 m di diametro, origine al centro e a terra: legna accesa, brace e focolare spento.
Un solo materiale (atlante di textures.py); colore del vertice: RGB tinta, A quanto quel punto puo' ardere.
Le fiamme e la luce le mette src/vfx/hearth_fire.gd, che scala il letto sulla misura del fuoco.
Uso: python tools/blender/fire_beds/build.py <cartella delle texture e dei glb>"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector, noise

OUT = os.path.abspath(sys.argv[1])
CHAR, WOOD, ASH, END = (0, 0), (1, 0), (0, 1), (1, 1)
INSET = .012


def smooth(a, b, x):
    t = max(0., min(1., (x-a)/(b-a)))
    return t*t*(3-2*t)


def n3(p, k=1., seed=0.):
    return noise.noise(Vector(p)*k+Vector((seed*7.3, seed*3.1, seed*5.7)))


def at(quad, u, v):
    """Coordinate nell'atlante: u, v da 0 a 1 dentro il quadrante."""
    f = lambda q: INSET+(1-2*INSET)*max(0., min(1., q))
    return ((quad[0]+f(u))/2, (quad[1]+f(v))/2)


class Shape:
    """Vertici con tinta e calore, facce con le loro UV."""

    def __init__(self):
        self.v, self.c, self.f, self.uv, self.soft = [], [], [], [], []

    def add(self, verts, colours, faces, uvs, soft=True):
        k = len(self.v)
        self.v += [Vector(p) for p in verts]
        self.c += colours
        self.f += [tuple(i+k for i in f) for f in faces]
        self.uv += uvs
        self.soft += [soft]*len(faces)


def log(s, R, a, b, r0, r1, burnt=(0., 1.), hot=.8, split=0., rings=22, sides=20, tone=1.):
    """Ceppo irregolare da a a b. `burnt`: tratto carbonizzato (0..1 lungo il ceppo); `split`: quanto e' spaccato a cuneo."""
    a, b = Vector(a), Vector(b)
    axis = (b-a).normalized()
    side = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < .9 else Vector((1, 0, 0))).normalized()
    up = side.cross(axis)
    seed, turn = R.uniform(0, 50), R.uniform(0, 6.28)
    bow = side*R.uniform(-.05, .05)*(b-a).length+up*R.uniform(-.03, .03)*(b-a).length
    verts, cols = [], []
    for j in range(rings+1):
        t = j/rings
        # Dove il fuoco ha mangiato di piu' il ceppo e' piu' sottile.
        eaten = smooth(burnt[0]-.06, burnt[0]+.12, t)*(1-smooth(burnt[1]-.12, burnt[1]+.06, t))
        r = (r0+(r1-r0)*t)*(1-.16*eaten)*(1+.10*n3((t*4, 0, 0), 1, seed))
        mid = a.lerp(b, t)+bow*math.sin(math.pi*t)
        for i in range(sides):
            q = turn+2*math.pi*i/sides
            k = 1.-split*max(0., math.cos(q-turn))**.7*.72-split*.4*max(0., math.cos(q-turn-2.2))**.8
            k *= 1+.12*n3((math.cos(q)*1.3, math.sin(q)*1.3, t*5), 1, seed)+.05*n3((math.cos(q)*3, math.sin(q)*3, t*16), 1, seed)
            jag = axis*r*.55*n3((math.cos(q)*2, math.sin(q)*2, 9), 1, seed)*(1 if j in (0, rings) else 0)
            verts.append(mid+(side*math.cos(q)+up*math.sin(q))*r*k+jag)
            under = .72+.28*smooth(-.9, .6, (side*math.cos(q)+up*math.sin(q)).z)
            far = min(abs(t-burnt[0]) if burnt[0] > .02 else 9, abs(t-burnt[1]) if burnt[1] < .98 else 9)
            wooden = t < burnt[0] or t > burnt[1]
            shade = (.10+.90*smooth(0, .20, far+.05*n3((q, t*9, 0), 1, seed)) if wooden else 1.)*under*tone
            cols.append((shade, shade, shade, 0. if wooden else hot*eaten))
    faces, uvs = [], []
    for j in range(rings):
        quad = WOOD if (j+.5)/rings < burnt[0] or (j+.5)/rings > burnt[1] else CHAR
        for i in range(sides):
            n = (i+1) % sides
            faces.append((j*sides+i, j*sides+n, (j+1)*sides+n, (j+1)*sides+i))
            uvs.append([at(quad, j/rings, i/sides), at(quad, j/rings, (i+1)/sides), at(quad, (j+1)/rings, (i+1)/sides), at(quad, (j+1)/rings, i/sides)])
    s.add(verts, cols, faces, uvs)
    for j, sign in ((0, -1), (rings, 1)):
        rim = [verts[j*sides+i] for i in range(sides)]
        middle = sum(rim, Vector())/sides+axis*sign*(-r0*.10)
        raw = (burnt[0] > .02) if j == 0 else (burnt[1] < .98)
        shade = .95 if raw else .34
        ring = [at(END, .5+.47*math.cos(6.2832*i/sides), .5+.47*math.sin(6.2832*i/sides)) for i in range(sides)]
        tris = [(i, (i+1) % sides, sides) if sign > 0 else ((i+1) % sides, i, sides) for i in range(sides)]
        s.add(rim+[middle], [(shade, shade, shade, 0. if raw else hot*.9)]*(sides+1), tris,
              [[(ring+[at(END, .5, .5)])[k] for k in t] for t in tris], soft=False)


def coal(s, R, p, size, heat, grey=0.):
    """Pezzo di brace: sasso spigoloso, tagliato da qualche piano."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.)
    seed = R.uniform(0, 90)
    cuts = [(Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(), R.uniform(.52, .80)) for _ in range(6)]
    turn = Matrix.Rotation(R.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(R.uniform(-.6, .6), 3, "X")
    scale = Vector((size*R.uniform(1., 1.45), size*R.uniform(.8, 1.05), size*R.uniform(.62, .9)))
    off = (R.random()*.6, R.random()*.6)
    verts, cols = [], []
    for v in bm.verts:
        q = v.co.copy()
        for d, far in cuts:
            over = q.dot(d)-far
            if over > 0:
                q -= d*over*.94
        q *= 1+.10*n3(q, 2.1, seed)
        w = turn @ Vector((q.x*scale.x, q.y*scale.y, q.z*scale.z))
        verts.append(Vector(p)+w)
        light = .74+.26*smooth(-size, size, w.z)
        top = grey*smooth(.0, size*.8, w.z)
        cols.append((light*(1+top*2.2), light*(1+top*2.1), light*(1+top*2.0), heat*(1-.35*top)))
    faces, uvs = [], []
    for f in bm.faces:
        faces.append(tuple(v.index for v in f.verts))
        n = f.normal
        k = max(range(3), key=lambda i: abs(n[i]))
        uvs.append([at(CHAR, off[0]+.18*(1+v.co[(k+1) % 3]), off[1]+.18*(1+v.co[(k+2) % 3])) for v in f.verts])
    s.add(verts, cols, faces, uvs, soft=False)
    bm.free()


def ash(s, R, radius, high, heat, tone=1.):
    """Mucchio di cenere: bordo frastagliato, cima morbida, un velo di calore al centro."""
    seed, n, m = R.uniform(0, 50), 40, 9
    verts, cols, uvs, faces = [], [], [], []
    for j in range(m+1):
        q = (j/m)**.85
        for i in range(n):
            a = 6.2832*i/n
            edge = radius*(1+.12*n3((math.cos(a)*1.6, math.sin(a)*1.6, 0), 1, seed)+.05*n3((math.cos(a)*5, math.sin(a)*5, 3), 1, seed))
            x, y = math.cos(a)*edge*q, math.sin(a)*edge*q
            z = high*(1-q*q)*(1+.45*n3((x*5, y*5, 1), 1, seed))+.012*n3((x*17, y*17, 5), 1, seed)*(1-q)-.012*smooth(.8, 1, q)
            verts.append((x, y, z))
            dark = tone*(.62+.38*smooth(.15, .85, q)+.12*n3((x*6, y*6, 8), 1, seed))
            cols.append((dark, dark, dark, heat*(1-smooth(.25, .85, q))))
    for j in range(m):
        for i in range(n):
            k = (j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n)
            faces.append(k)
            uvs.append([at(ASH, .5+verts[i_][0]*.95, .5+verts[i_][1]*.95) for i_ in k])
    s.add(verts, cols, faces, uvs)


def polar(r, deg, z=0.):
    return (r*math.cos(math.radians(deg)), r*math.sin(math.radians(deg)), z)


def coals(s, R, count, reach, high, size, heat, grey, floor=.02):
    """Carboni sparsi in un mucchio: fitti e caldi in mezzo, piccoli e freddi al bordo."""
    for i in range(count):
        q = reach*math.sqrt((i+.5)/count)
        a = i*137.508+R.uniform(-14, 14)
        k = q/reach
        z = floor+high*(1-k*k)*R.uniform(.35, 1.)
        warm = heat*(1-.55*k*k)*R.choice((1., 1., .8, .25))
        coal(s, R, polar(q, a, z), size*R.uniform(.55, 1.05)*(1-.35*k), warm, grey*R.uniform(.2, 1.))


def fire_bed_wood(R):
    s = Shape()
    ash(s, R, .45, .055, .35, .52)
    coals(s, R, 48, .36, .075, .052, 1., .35)
    log(s, R, polar(.49, 200, .085), polar(.42, 18, .10), .074, .068, (.20, 1.), .60, .25)
    log(s, R, polar(.46, 292, .095), polar(.45, 118, .17), .064, .072, (.0, .80), .55, .55)
    log(s, R, polar(.42, 250, .17), polar(.44, 62, .21), .066, .056, (.12, .90), .64, .5)
    log(s, R, polar(.37, 335, .09), polar(.05, 150, .33), .054, .042, (.28, 1.), .68, .4)
    log(s, R, polar(.36, 160, .08), polar(.07, 330, .35), .052, .038, (.22, 1.), .68, .45)
    log(s, R, polar(.34, 75, .10), polar(.05, 240, .30), .042, .032, (.30, 1.), .72, .2)
    return s


def fire_bed_coals(R):
    s = Shape()
    ash(s, R, .46, .070, .4, .50)
    coals(s, R, 104, .43, .120, .066, 1., .45, .03)
    log(s, R, polar(.34, 215, .13), polar(.30, 28, .15), .044, .034, (.0, 1.), .66, .5, 16, 14)
    log(s, R, polar(.30, 310, .14), polar(.26, 105, .17), .036, .030, (.0, 1.), .66, .3, 14, 12)
    return s


def fire_bed_cold(R):
    s = Shape()
    ash(s, R, .47, .070, 0., .66)
    coals(s, R, 30, .40, .045, .048, 0., .8, .045)
    log(s, R, polar(.49, 205, .095), polar(.10, 40, .150), .076, .056, (.40, 1.), 0., .3, tone=.9)
    log(s, R, polar(.48, 95, .095), polar(.08, 262, .200), .068, .050, (.44, 1.), 0., .5, tone=.9)
    log(s, R, polar(.46, 330, .090), polar(.08, 150, .240), .062, .046, (.36, 1.), 0., .45, tone=.9)
    log(s, R, polar(.18, 15, .115), polar(.38, 62, .085), .036, .030, (.0, 1.), 0., .3, 12, 12)
    return s


def export(name, s):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in s.v], [], s.f)
    layer = mesh.uv_layers.new(name="UVMap")
    for face, uvs in zip(mesh.polygons, s.uv):
        for loop, q in zip(face.loop_indices, uvs):
            layer.data[loop].uv = q
    paint = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(s.c):
        paint.data[i].color = tuple(max(0., min(1., q)) for q in c)
    mesh.color_attributes.render_color_index = 0
    mesh.polygons.foreach_set("use_smooth", s.soft)
    mesh.materials.append(MATERIAL)
    mesh.validate()
    body = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(body)
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", use_selection=True, export_format="GLB", export_yup=True,
                              export_vertex_color="ACTIVE", export_tangents=True, export_materials="PLACEHOLDER", export_animations=False)
    print(name, sum(len(f)-2 for f in s.f), "triangoli")


bpy.ops.wm.read_factory_settings(use_empty=True)
MATERIAL = bpy.data.materials.new("M_FireBed")
for k, (label, make) in enumerate((("fire_bed_wood", fire_bed_wood), ("fire_bed_coals", fire_bed_coals), ("fire_bed_cold", fire_bed_cold))):
    export(label, make(random.Random(410+k)))
