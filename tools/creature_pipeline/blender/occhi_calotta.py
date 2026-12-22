"""Occhi modellati a parte per le basi image-to-3D: una calotta liscia per occhio, posata sul bulbo della base, con texture propria.

Il contorno segue il taglio delle palpebre della base (mandorla con angoli stretti), la calotta e' un paraboloide adattato alla superficie
sotto e il bordo rientra nella pelle, quindi l'occhio e' pulito anche dove la texture della base e' sgranata. Stessi oggetti per i tre LOD.
Uso: blender -b <id>.blend --python occhi_calotta.py -- <id> occhi.json textures/T_<Id>_Occhi.png [salva.blend]
occhi.json: {"nome", "maglia" (spicchi e anelli della calotta, predefinito [64, 14]), "colori": {bianco, iride, bordo, pupilla, palpebra}, "occhi": [{"c": [x, z], "a", "su", "giu",
"gira" (gradi), "iride": [dx, dz, raggio], "pupilla": [rx, rz], "az" (gradi, direzione di vista; 0 = davanti), "alza" (sporgenza, frazioni di a), "campo" (parte del contorno usata per adattare la curva), "soglia" (metri: dove la pelle sta piu' indietro di cosi' la calotta rientra), "rima": 0-1,
"specchia": true = calotta speculare a quella dell'occhio prima}]}
"""
import bpy, sys, json, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; ID, cfg, tex = A[0], json.load(open(A[1])), A[2]; save = A[3] if len(A) > 3 else bpy.data.filepath
for o in list(bpy.data.objects):
    if "_Occhio_" in o.name: bpy.data.objects.remove(o)
ob = bpy.data.objects[ID]; dg = bpy.context.evaluated_depsgraph_get(); mw = ob.matrix_world
t = BVHTree.FromPolygons([mw @ v.co for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])
h = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
st = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
K = {k: h(v) for k, v in cfg["colori"].items()}; N = 1024; E = cfg["occhi"]; W = N * len(E); T = np.zeros((N, W, 3)); fuori = []
for i, e in enumerate(E):
    az = math.radians(e.get("az", 0)); D = Vector((math.sin(az), -math.cos(az), 0)); R = Vector((math.cos(az), math.sin(az), 0)); U = Vector((0, 0, 1))
    g = math.radians(e.get("gira", 0)); X = R * math.cos(g) + U * math.sin(g); Z = U * math.cos(g) - R * math.sin(g)
    a, su, giu, esp = e["a"], e["su"], e["giu"], e.get("angolo", 1.15); c = Vector((*e["c"][:1], 0, e["c"][1])) if len(e["c"]) == 2 else Vector(e["c"])
    def prof(u, k=1.0):
        q = math.sin(u); return a * k * math.cos(u), (su if q > 0 else giu) * k * math.copysign(abs(q) ** esp, q)
    def colpo(x, z):
        p = c + X * x + Z * z; r = t.ray_cast(p + D * 50 * a, -D, 100 * a)[0]; return None if r is None else (r - c).dot(D)
    P = np.array([(x, z, d) for k in np.linspace(.05, e.get("campo", .82), 9) for u in np.linspace(0, 2 * math.pi, 36, endpoint=False) for x, z in [prof(u, k)] for d in [colpo(x, z)] if d is not None])
    M = lambda x, z: np.stack([np.ones_like(x), x / a, z / a, (x / a) ** 2, x * z / a / a, (z / a) ** 2], -1)
    w = np.ones(len(P), bool)
    for _ in range(5): f = np.linalg.lstsq(M(P[w, 0], P[w, 1]), P[w, 2], rcond=None)[0]; r = np.abs(P[:, 2] - M(P[:, 0], P[:, 1]) @ f); w = r <= np.quantile(r, .8)
    print("OCCHIO", i, "coeff", f.round(4), "scarto", float(r[w].max()).__round__(5))
    f[3], f[5] = min(f[3], -.12 * a), min(f[5], -.12 * a)      # sempre convesso
    if e.get("specchia"): f = prima * np.array([1, -1, 1, 1, -1, 1]); print("  specchiato")
    prima = f.copy(); AN, GI = cfg.get("maglia", [64, 14]); vs, fs = [], []; alz = e.get("alza", .035) * a
    for j in range(GI + 1):
        k = math.sin(j / GI * math.pi / 2) if j else 0
        for u in np.linspace(0, 2 * math.pi, AN, endpoint=False) if j else [0]:
            x, z = prof(u, k * 1.03); d = float(M(np.array(x), np.array(z)) @ f) + alz
            if j == GI: q = colpo(x, z); d = max(min(d, (q if q is not None else d)), d - .25 * a) - .06 * a
            elif "soglia" in e and k > .4:                              # fuori dal bulbo la calotta rientra sotto la pelle, senza spuntare sulla guancia
                q = colpo(x, z)
                if q is not None and q < d - alz - e["soglia"]: d = q - .03 * a
            vs.append((x, z, d))
    for s in range(AN): fs.append((0, 1 + s, 1 + (s + 1) % AN))
    for j in range(1, GI):
        A0, B0 = 1 + (j - 1) * AN, 1 + j * AN
        for s in range(AN): fs.append((A0 + s, B0 + s, B0 + (s + 1) % AN, A0 + (s + 1) % AN))
    me = bpy.data.meshes.new(f"{ID}_Occhio_{i + 1}"); me.from_pydata([c + X * x + Z * z + D * d for x, z, d in vs], [], fs); o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); me.update()
    if sum(p.normal.dot(D) for p in me.polygons) < 0: me.flip_normals()
    L = 2.2 * max(a, su, giu); uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        p.use_smooth = True
        for l in p.loop_indices: x, z, _ = vs[me.loops[l].vertex_index]; uv.data[l].uv = ((i + .5 + x / L) / len(E), .5 + z / L)
    fuori.append(o)
    yy, xx = np.mgrid[0:N, 0:N]; x = (xx + .5) / N * L - L / 2; z = (yy + .5) / N * L - L / 2; dx, dz, ri = e["iride"]; q = np.hypot(x - dx, z - dz) / ri; an = np.arctan2(z - dz, x - dx)
    mix = lambda c0, c1, k: c0 * (1 - k[..., None]) + c1 * k[..., None]
    s = np.sqrt(np.clip(1 - (x / a) ** 2, 0, 1)) ** esp; bordo = np.where(z > 0, z / (su * s + 1e-9), -z / (giu * s + 1e-9))           # 1 sul taglio delle palpebre
    im = np.ones((N, N, 3)) * K["bianco"]; im = mix(im, K["bianco"] * .72, st(.45, .95, np.abs(x) / a))
    fib = .5 + .5 * np.sin(an * 44 + 3 * np.sin(an * 7)); ir = K["iride"] * (1.06 - .34 * st(-.3, .9, (z - dz) / ri) + .15 * fib * st(.35, .85, q))[..., None]; ir = mix(ir, K["bordo"], .85 * st(.78, .98, q)); im = mix(im, ir, st(1.02, .98, q))
    pr = np.hypot((x - dx) / e["pupilla"][0], (z - dz) / e["pupilla"][1]); im = mix(im, K["pupilla"], st(1.05, .95, pr))
    im = im * (1 - .45 * st(.45, 1, np.where(z > 0, bordo, 0)))[..., None]; im = mix(im, K["palpebra"], e.get("rima", 1) * st(.86, .97, bordo))                # ombra e rima della palpebra
    for lx, lz, lr, kf in ((-.38, .42, .20, 1), (.36, -.38, .10, .5)):                                        # riflessi: stesso lato nei due occhi
        lx, lz = lx * math.cos(g) + lz * math.sin(g), lz * math.cos(g) - lx * math.sin(g)
        im = mix(im, np.array([1, .97, .91]), kf * st(1.1, .8, np.hypot(x - dx - lx * ri, z - dz - lz * ri) / (lr * ri)))
    T[:, i * N:(i + 1) * N] = im
n = cfg["nome"]; im = bpy.data.images.new(f"T_{n}_Occhi", W, N); im.pixels.foreach_set(np.dstack([T.clip(0, 1), np.ones((N, W))]).astype(np.float32).ravel()); im.filepath_raw = tex; im.file_format = "PNG"; im.save(); im.pack()
m = bpy.data.materials.new(f"M_{n}_Occhi"); m.use_nodes = True; nt = m.node_tree; p = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); x = nt.nodes.new("ShaderNodeTexImage"); x.image = im
nt.links.new(x.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .22
for o in fuori: o.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=save); print("OCCHI", len(fuori), sum(len(p.vertices) - 2 for o in fuori for p in o.data.polygons), "tri")
