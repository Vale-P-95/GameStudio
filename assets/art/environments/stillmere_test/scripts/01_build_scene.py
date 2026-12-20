"""Scena di prova dello stile a Stillmere: riva del lago con canneto, rudere, rocce, torre storta lontana,
Bonnacon e una figura umana per la scala. Camera da action RPG in terza persona.

Uso (dopo il terreno della skill blender-environment-kits, vedi build_all.sh):
  blender -b terreno.blend --python 01_build_scene.py -- <repo> <out.blend>

Fonti: design/art/art-direction.md (palette e luce di Stillmere, sezione 3), design/levels/stillmere/
stillmere-level-design.md (lago basso a specchio, canne, torre come punto di riferimento), lore-stillmere.md
(la pietra dell'approdo, il santuario tra le canne).
Il terreno arriva dalla skill (terrain.py, colline); qui scavo il bacino del lago, aggiungo l'acqua, i pezzi
da spargere (canne, ciuffi d'erba sagomati, rocce) in collezioni sorgente per scatter.py, il rudere, la torre,
la riva lontana, la figura e il Bonnacon. Ogni oggetto ha la proprieta' "cat" che le varianti di stile usano.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, noise

argv = sys.argv[sys.argv.index("--") + 1:]
REPO, OUT = argv[0], argv[1]
random.seed(7)
scn = bpy.context.scene
WATER_Z = 0.0

def coll(name, parent=None, hide=False):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in (parent or scn.collection).children:
        (parent or scn.collection).children.link(c)
    if hide:
        bpy.context.view_layer.layer_collection.children[c.name].exclude = True
    return c

ENV = coll("Stillmere"); SRC = coll("Sorgenti_scatter")

def mesh_obj(name, bm, cat, c=ENV, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); c.objects.link(ob); ob["cat"] = cat
    for p in me.polygons: p.use_smooth = smooth
    return ob

# ---------------------------------------------------------------- terreno: bacino del lago e fango di riva
T = bpy.data.objects["Terreno"]; T["cat"] = "terreno"
ENV.objects.link(T)
for c in list(T.users_collection):
    if c != ENV: c.objects.unlink(T)
def shore_y(x):                                       # linea di riva: curva bassa e lunga
    return 12.5 + 1.8 * math.sin(x / 7.0) + 0.8 * math.sin(x / 2.6 + 1.0)
me = T.data
for v in me.vertices:
    x, y = v.co.x, v.co.y
    base = v.co.z * 0.55                              # colline dolci della skill, abbassate
    d = y - shore_y(x)                                # > 0 verso il lago
    if d > 0:
        k = min(1.0, d / 5.0)
        z = base * (1 - k) + (-0.55 - 0.15 * noise.noise(Vector((x / 5, y / 5, 0.2)))) * k
    else:
        rise = min(1.0, -d / 9.0)                     # la riva sale piano verso la camera
        z = 0.12 + base * (0.3 + 0.7 * rise) + 0.5 * rise
    if y < -4:                                        # alle spalle della camera il terreno sale un poco
        z += (-4 - y) * 0.06
    v.co.z = z
me.update()

# acqua: piano a specchio grande (lago basso, riva lontana nella nebbia)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=300)
bmesh.ops.translate(bm, vec=(0, 300, WATER_Z), verts=bm.verts)
mesh_obj("Acqua", bm, "acqua", smooth=False)

# riva lontana: colline basse e lunghe (orizzontali di Stillmere), tre quinte per la profondita' di valore
for i, (y0, h, amp) in enumerate([(70, 4.0, 3.0), (115, 9.0, 6.0), (170, 16.0, 9.0)]):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=120, y_segments=6, size=1)
    for v in bm.verts:
        u, w = v.co.x + 0.5, v.co.y + 0.5            # 0..1
        x = -260 + 520 * u; y = y0 + 25 * w
        z = (h + amp * noise.noise(Vector((x / 40 + i, 0.3, 0.1)))) * max(0.0, math.sin(math.pi * min(1, w * 1.6))) ** 0.7 - 0.6
        v.co = Vector((x, y, z))
    mesh_obj(f"Riva_lontana_{i}", bm, "colline")

# torre storta del villaggio: sagoma lontana sulla riva opposta, inclinata di 7 gradi
bm = bmesh.new()
bmesh.ops.create_cone(bm, segments=12, radius1=4.0, radius2=3.3, depth=15, cap_ends=True)
bmesh.ops.translate(bm, vec=(0, 0, 7.5), verts=bm.verts)
crown = bmesh.ops.create_cone(bm, segments=12, radius1=4.3, radius2=4.3, depth=2.2, cap_ends=True)    # cella campanaria
bmesh.ops.translate(bm, vec=(0.3, 0, 16.0), verts=crown["verts"])
roof = bmesh.ops.create_cone(bm, segments=12, radius1=5.2, radius2=0.0, depth=7, cap_ends=True)       # tetto a cono sporgente
bmesh.ops.translate(bm, vec=(0.9, 0, 20.5), verts=roof["verts"])
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(9), 3, 'Y'))   # storta
bmesh.ops.translate(bm, vec=(-14, 140, 1.5), verts=bm.verts)
mesh_obj("Torre_storta", bm, "torre", smooth=False)
# qualche casa bassa ai piedi della torre
bm = bmesh.new()
for k in range(6):
    t = bmesh.ops.create_cube(bm, size=1)
    sx, sy, sz = random.uniform(5, 8), random.uniform(4, 6), random.uniform(3, 4.5)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=t["verts"])
    bmesh.ops.translate(bm, vec=(-48 + k * 6.5 + random.uniform(-1, 1), 136 + random.uniform(-3, 3), sz / 2 + 0.6), verts=t["verts"])
    r = bmesh.ops.create_cone(bm, segments=4, radius1=max(sx, sy) * 0.72, radius2=0, depth=2.6, cap_ends=True)
    bmesh.ops.rotate(bm, verts=r["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(45), 3, 'Z'))
    bmesh.ops.translate(bm, vec=(-48 + k * 6.5, 136, sz + 1.9), verts=r["verts"])
mesh_obj("Villaggio_lontano", bm, "torre", smooth=False)

# ---------------------------------------------------------------- rudere: arco crollato di pietra (hard surface)
def stone(bm, c, s, rot=0.0):
    t = bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=s, verts=t["verts"])
    bmesh.ops.rotate(bm, verts=t["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(rot, 3, 'Z'))
    bmesh.ops.translate(bm, vec=c, verts=t["verts"])
bm = bmesh.new()
for side in (-1, 1):                                  # due piedritti di blocchi, uno piu' basso (crollato)
    rows = 7 if side < 0 else 4
    for r in range(rows):
        jitter = random.uniform(-0.04, 0.04)
        stone(bm, (side * 1.25 + jitter, 0, 0.22 + r * 0.44), (0.62, 0.7, 0.42), random.uniform(-0.04, 0.04))
for k in range(5):                                    # meta' arco ancora in piedi sul piedritto sinistro
    a = math.radians(170 - k * 19)
    t = bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(0.42, 0.7, 0.6), verts=t["verts"])
    bmesh.ops.rotate(bm, verts=t["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(-(a - math.pi / 2), 3, 'Y'))
    bmesh.ops.translate(bm, vec=(1.25 * math.cos(a), 0, 3.05 + 1.25 * math.sin(a)), verts=t["verts"])
for k in range(6):                                    # blocchi caduti a terra
    stone(bm, (random.uniform(0.6, 2.8), random.uniform(-1.4, 1.2), 0.18), (0.55, 0.68, 0.38), random.uniform(0, 3))
RUIN = mesh_obj("Rudere_arco", bm, "rudere", smooth=False)
RUIN.location = (4.4, 10.4, 0.0); RUIN.rotation_euler = (0, 0, math.radians(8))
bev = RUIN.modifiers.new("Bevel", 'BEVEL'); bev.width = 0.05; bev.segments = 2; bev.limit_method = 'ANGLE'
RUIN.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')

# pietra dell'approdo (oggetto da studiare: avra' il filo d'oro nella variante miscela)
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
for v in bm.verts:
    v.co.x *= 0.35; v.co.y *= 0.22; v.co.z *= 0.75
    v.co += 0.05 * noise.noise_vector(v.co * 3)
bmesh.ops.translate(bm, vec=(0, 0, 0.6), verts=bm.verts)
STELE = mesh_obj("Pietra_approdo", bm, "interagibile")
STELE.location = (3.3, 6.4, 0.0); STELE.rotation_euler = (0, math.radians(4), math.radians(15))

# ---------------------------------------------------------------- sorgenti da spargere (scatter.py)
def rock_mesh(name, r, seed):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in bm.verts:
        v.co.z *= 0.6
        v.co += r * 0.25 * noise.noise_vector(v.co * 2.2 / r + Vector((seed, 0, 0)))
    o = mesh_obj(name, bm, "rocce", SRC); return o
for i in range(3):
    rock_mesh(f"Roccia_{i}", random.uniform(0.35, 0.7), i * 3.1)
SRC_ROCKS = coll("Rocce_src", SRC)
for o in [o for o in SRC.objects if o.name.startswith("Roccia")]:
    SRC.objects.unlink(o); SRC_ROCKS.objects.link(o)

SRC_REEDS = coll("Canne_src", SRC)
for i in range(3):                                    # ciuffo di canne: fusti verticali e qualche pannocchia
    bm = bmesh.new()
    for k in range(18):
        a = random.uniform(0, 6.28); rr = random.uniform(0, 0.35)
        x, y = rr * math.cos(a), rr * math.sin(a); h = random.uniform(1.4, 2.4)
        lean = Vector((random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), 0))
        w = 0.018
        v1 = bm.verts.new((x - w, y, 0)); v2 = bm.verts.new((x + w, y, 0))
        v3 = bm.verts.new(Vector((x + w * 0.4, y, h)) + lean); v4 = bm.verts.new(Vector((x - w * 0.4, y, h)) + lean)
        bm.faces.new((v1, v2, v3, v4))
        if k % 4 == 0:                                # pannocchia
            t = bmesh.ops.create_cone(bm, segments=6, radius1=0.035, radius2=0.025, depth=0.22, cap_ends=True)
            bmesh.ops.translate(bm, vec=Vector((x, y, h - 0.05)) + lean, verts=t["verts"])
    o = mesh_obj(f"Canne_{i}", bm, "canne", SRC_REEDS, smooth=False)
for o in list(SRC.objects):
    pass

SRC_GRASS = coll("Erba_src", SRC)
for i in range(3):                                    # ciuffi d'erba sagomati (carte a ventaglio), non lame singole
    bm = bmesh.new()
    for k in range(7):
        a = math.radians(-60 + k * 20 + random.uniform(-6, 6)); h = random.uniform(0.28, 0.5)
        w = 0.06
        base = Vector((0, 0, 0)); tip = Vector((math.sin(a) * h * 0.5, random.uniform(-0.05, 0.05), h))
        side = Vector((math.cos(a) * w, 0, -math.sin(a) * w))
        v1 = bm.verts.new(base - side); v2 = bm.verts.new(base + side); v3 = bm.verts.new(tip)
        bm.faces.new((v1, v2, v3))
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(random.uniform(0, 3), 3, 'Z'))
    mesh_obj(f"Erba_{i}", bm, "erba", SRC_GRASS, smooth=False)
bpy.context.view_layer.layer_collection.children[SRC.name].exclude = True

# ---------------------------------------------------------------- figura umana semplice (scala: 1,70 m, 5 teste)
bm = bmesh.new()
body = bmesh.ops.create_cone(bm, segments=16, radius1=0.30, radius2=0.19, depth=1.05, cap_ends=True)   # cappotto lungo
bmesh.ops.translate(bm, vec=(0, 0, 0.62), verts=body["verts"])
legs = bmesh.ops.create_cone(bm, segments=10, radius1=0.16, radius2=0.18, depth=0.2, cap_ends=True)
bmesh.ops.translate(bm, vec=(0, 0, 0.1), verts=legs["verts"])
head = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.17)
bmesh.ops.translate(bm, vec=(0, 0, 1.36), verts=head["verts"])
bag = bmesh.ops.create_cube(bm, size=1)                                                  # borsa con il libro
bmesh.ops.scale(bm, vec=(0.1, 0.26, 0.3), verts=bag["verts"]); bmesh.ops.translate(bm, vec=(0.3, 0.05, 0.85), verts=bag["verts"])
for sx in (-1, 1):
    arm = bmesh.ops.create_cone(bm, segments=8, radius1=0.06, radius2=0.08, depth=0.62, cap_ends=True)
    bmesh.ops.rotate(bm, verts=arm["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(sx * 8), 3, 'Y'))
    bmesh.ops.translate(bm, vec=(sx * 0.29, 0, 0.74), verts=arm["verts"])
bmesh.ops.scale(bm, vec=(1.7 / 1.53,) * 3, verts=bm.verts)
FIG = mesh_obj("Figura_umana", bm, "figura")
FIG.location = (1.55, 2.0, 0.0); FIG.rotation_euler = (0, 0, math.radians(15))

# ---------------------------------------------------------------- Bonnacon (workflow B) dal repo
lib = os.path.join(REPO, "assets/art/creatures/bonnacon/Bonnacon_B.blend")
with bpy.data.libraries.load(lib, link=False) as (src, dst):
    dst.objects = ["Bonnacon"]
B = dst.objects[0]; ENV.objects.link(B); B["cat"] = "creatura"
texdir = os.path.join(REPO, "assets/art/creatures/bonnacon/textures")
for im in bpy.data.images:
    fn = os.path.basename(im.filepath.replace("\\", "/"))
    if fn.startswith("T_Bonnacon"):
        im.filepath = os.path.join(texdir, fn)
B.location = (-1.2, 4.9, 0.0); B.rotation_euler = (0, 0, math.radians(-125))   # di tre quarti verso la camera

# altezze sul terreno per gli oggetti appoggiati
dg = bpy.context.evaluated_depsgraph_get()
def ground_z(x, y):
    hit, loc, *_ = T.ray_cast(T.matrix_world.inverted() @ Vector((x, y, 50)), Vector((0, 0, -1)))
    return (T.matrix_world @ loc).z if hit else 0.0
for o in (RUIN, STELE, FIG, B):
    o.location.z = ground_z(o.location.x, o.location.y) - (0.08 if o is RUIN else 0.02)

# ---------------------------------------------------------------- camera da action RPG: alle spalle, un po' in alto
cd = bpy.data.cameras.new("Cam_terza_persona"); cd.lens = 32; cd.sensor_width = 36; cd.clip_end = 600
CAM = bpy.data.objects.new("Cam_terza_persona", cd); scn.collection.objects.link(CAM); scn.camera = CAM
eye = Vector((2.6, -3.6, ground_z(2.6, -3.6) + 2.7))
look = Vector((-0.2, 7.5, 2.0))
CAM.location = eye; CAM.rotation_euler = (look - eye).to_track_quat('-Z', 'Y').to_euler()
scn.render.resolution_x, scn.render.resolution_y = 1920, 1080
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("RESULT {\"ok\": true}")
