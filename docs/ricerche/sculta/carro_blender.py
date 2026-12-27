# Carro a vela (tavola 222) in bpy: stesso disegno della versione Sculta
import bpy, bmesh, math, random, sys
from mathutils import Vector, noise
OUT = sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True)
MAT = bpy.data.materials.new("kit")
def R(x,y,w,h): return ((x+6)/4096, 1-(y+h-6)/4096, (x+w-6)/4096, 1-(y+6)/4096)
def wood(i): return R(2048*(i%2), 256*((i//2)%4), 2048, 256)
IRON, SAIL, ROPE, THATCH = R(2048,3584,512,512), R(0,2048,2048,1024), R(3584,3072,512,512), R(0,3072,2048,1024)
def finish(bm, name, rect, col=(1,1,1), smooth=False, loc=(0,0,0), rot=(0,0,0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = bm.loops.layers.uv.new("UVMap"); cl = bm.loops.layers.float_color.new("Col")
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); a, b = [i for i in range(3) if i != ax]
        pts = [(l.vert.co[a], l.vert.co[b]) for l in f.loops]
        u0, v0 = min(p[0] for p in pts), min(p[1] for p in pts); du = max(p[0] for p in pts)-u0 or 1; dv = max(p[1] for p in pts)-v0 or 1
        if du < dv: pts = [(q, p) for p, q in pts]; u0, v0, du, dv = v0, u0, dv, du
        for l, p in zip(f.loops, pts):
            l[uv].uv = (rect[0]+(rect[2]-rect[0])*(p[0]-u0)/du, rect[1]+(rect[3]-rect[1])*(p[1]-v0)/dv); l[cl] = (*col, 1)
        f.smooth = smooth
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(MAT); me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
def tint(t): return (t, t*.96, t*.9)
def box(name, size, loc, rect, col=(1,1,1), bev=.01):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=1, affect='EDGES')
    return finish(bm, name, rect, col, loc=loc)
def tube(name, pts, r, rect, col=(1,1,1), n=8):
    bm = bmesh.new(); pts = [Vector(p) for p in pts]; rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); s = d.orthogonal().normalized(); t = d.cross(s)
        rings.append([bm.verts.new(p+(s*math.cos(2*math.pi*k/n)+t*math.sin(2*math.pi*k/n))*r) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k+1)%n], b[(k+1)%n], b[k]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); return finish(bm, name, rect, col, smooth=True)
def beam(name, p0, p1, r, i): return tube(name, [p0, p1], r, wood(i), tint(.9))
def sheet(name, grid, t, rect, col=(1,1,1)):
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in row] for row in grid]
    for a, b in zip(V, V[1:]):
        for k in range(len(a)-1): bm.faces.new((a[k], a[k+1], b[k+1], b[k]))
    bm.normal_update(); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=t); return finish(bm, name, rect, col)
ST = [(-2.45,.62,1.05,1.95),(-1.9,.85,.8,1.62),(-.9,.98,.68,1.42),(.4,.98,.66,1.38),(1.4,.82,.74,1.48),(2.15,.5,.95,1.72),(2.6,.12,1.3,2.05)]
def sect(w, zb, zt): return [(-w,zt),(-w*.93,zb+.22),(-w*.55,zb),(w*.55,zb),(w*.93,zb+.22),(w,zt)]
sheet("hull", [[(x, y, z) for y, z in sect(w, zb, zt)] for x, w, zb, zt in ST], .07, wood(2), tint(.92))
for i, (s, dz, r, col) in enumerate([(1,0,.06,tint(.8)),(-1,0,.06,tint(.8)),(1,-.2,.035,(.75,.32,.2)),(-1,-.2,.035,(.75,.32,.2))]):
    tube(f"rail{i}", [(x, s*(w*(1 if dz > -.1 else .965)+.03), zt+dz) for x, w, zb, zt in ST], r, wood(i), col)
for k in range(8): box(f"deck{k}", (3.9,.2,.05), (0,-.72+.205*k,.98), wood(1), tint(.95))
def ring(name, ro, ri, th, loc, rect, col, n=24):
    bm = bmesh.new()
    V = [[bm.verts.new((r*math.cos(2*math.pi*k/n), y, r*math.sin(2*math.pi*k/n))) for r, y in ((ro,-th/2),(ro,th/2),(ri,th/2),(ri,-th/2))] for k in range(n)]
    for k in range(n):
        for q in range(4): bm.faces.new((V[k][q], V[k][(q+1)%4], V[(k+1)%n][(q+1)%4], V[(k+1)%n][q]))
    return finish(bm, name, rect, col, loc=loc)
for w, p in enumerate([(-1.5,-1.12,.7),(1.45,-1.12,.7),(-1.5,1.12,.7),(1.45,1.12,.7)]):
    P = Vector(p); ring(f"felloe{w}", .66, .54, .13, p, wood(4), tint(.85)); ring(f"tire{w}", .7, .65, .15, p, IRON, (1,1,1))
    tube(f"hub{w}", [P+Vector((0,-.15,0)), P+Vector((0,.15,0))], .14, wood(6), tint(.75), 12); tube(f"cap{w}", [P+Vector((0,-.19,0)), P+Vector((0,.19,0))], .07, IRON, n=10)
    for k in range(10):
        a = math.radians(36*k); d = Vector((math.sin(a), 0, math.cos(a))); tube(f"spoke{w}_{k}", [P+d*.11, P+d*.57], .04, wood(2), tint(.95))
beam("axle_a", (-1.5,-1.2,.7), (-1.5,1.2,.7), .08, 0); beam("axle_f", (1.45,-1.2,.7), (1.45,1.2,.7), .08, 2)
beam("mast", (.25,0,.8), (.25,0,5.6), .09, 1); beam("yard_top", (.42,-1.75,5.1), (.42,1.75,4.75), .055, 3); beam("yard_low", (.42,-1.6,2.75), (.42,1.6,2.65), .045, 5); beam("bowsprit", (2.2,0,1.6), (3.35,0,2.3), .06, 4)
def sail_pt(i, j): return (.45+.55*math.sin(math.pi*i/12)*math.sin(math.pi*j/12*.9+.15), (-1.65+3.3*j/12)*(1-.04*math.sin(math.pi*i/12)), 5.05-.02*j*1.2-(2.35-.1*j/12)*i/12)
sheet("sail", [[sail_pt(i, j) for j in range(13)] for i in range(13)], .015, SAIL, (.98,.68,.36))
for n_, (i0, j0, c) in enumerate([(2,2,(.85,.45,.25)), (6,8,(.92,.8,.55))]):
    sheet(f"patch{n_}", [[(sail_pt(i0+a, j0+b)[0]+.018, *sail_pt(i0+a, j0+b)[1:]) for b in range(3)] for a in range(4)], .008, SAIL, c)
def rope(name, a, b): a, b = Vector(a), Vector(b); return tube(name, [a, (a+b)/2-Vector((0,0,.08)), b], .016, ROPE, n=5)
for k, (a, b) in enumerate([((.25,0,5.55),(3.35,0,2.3)),((.25,0,5.55),(-2.4,0,1.95)),((.25,0,5.55),(-.4,.98,1.42)),((.25,0,5.55),(-.4,-.98,1.42)),((.42,-1.6,2.75),(1.6,-.75,1.5)),((.42,1.6,2.65),(1.6,.75,1.5))]): rope(f"rope{k}", a, b)
for k, (x, y) in enumerate([(x, y) for x in (-2.0,-.75) for y in (-.68,.68)]): tube(f"post{k}", [(x,y,1.0),(x,y,2.1)], .05, wood(0), tint(.8))
for s in (1, -1):
    sheet(f"roof{s}", [[(-2.2+1.6*i/6, s*.95*j/4, 2.55-.42*j/4+noise.noise(Vector((i*.8, j*.8, 0)))*.035) for j in range(5)] for i in range(7)], .1, THATCH)
beam("ridge", (-2.3,0,2.62), (-.5,0,2.62), .05, 6)
for s in (1, -1): box(f"wall{s}", (1.2,.05,.55), (-1.38,.7*s,1.6), wood(3), tint(.85))
bm = bmesh.new(); prof = [(0,0),(.55,0),(.55,.75),(.12,.95),(0,.95)]
a = [bm.verts.new((x,-.03,z)) for x, z in prof]; b = [bm.verts.new((x,.03,z)) for x, z in prof]; bm.faces.new(a); bm.faces.new(b)
for k in range(5): bm.faces.new((a[k], a[(k+1)%5], b[(k+1)%5], b[k]))
finish(bm, "rudder", wood(7), tint(.85), loc=(-3.0,0,.75))
beam("tiller", (-2.55,0,1.7), (-2.1,0,2.0), .035, 1)
tube("shank", [(-2.9,-.95,.08),(-2.3,-.9,.55)], .045, IRON)
tube("arms", [(-3.15,-.75,.3),(-3.05,-.95,.08),(-2.9,-.95,.06),(-2.75,-1.1,.08),(-2.62,-1.2,.3)], .04, IRON)
rope("chain", (-2.3,-.9,.55), (-2.05,-.8,1.55))
def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True, export_animations=False)
bpy.context.view_layer.update(); obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in obs: o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); export(OUT)
