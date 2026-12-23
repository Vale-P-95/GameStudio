"""Il guscio di corteccia del leshy: il vecchio tronco spezzato che resta al suo posto quando smette di essere un uomo.

Parte dalla posa finale di `Vanish` (funzione `albero` di `clip_leshy.py`). Attorno a lui cresce una superficie unica: colonna, radici ai piedi, le
braccia diventano due rami spezzati, la cima scheggiata chiude il capo. Ogni punto ricorda il punto della sua pelle da cui è nato e quando la
corteccia ci arriva, e lo shader (`leshy_bark.gdshader`) lo fa crescere da lì: nessuna scala, nessuna dissolvenza.

Canali del GLB: UV corteccia; COLOR.r apertura (0 nelle fessure), .g altezza (0 terra, 1 a 1,2 m), .b muschio; TEXCOORD_2 e 3 (CUSTOM0 in Godot):
spostamento verso la pelle in metri (x, y, z di Godot) e momento 0-1.

Uso: python tronco.py <anim.blend> <uscita.glb> [triangoli=34000]
"""
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter, label
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

VOCE = 0.0125                                                        # passo della griglia, metri
CIMA = 2.42                                                          # la punta più alta del tronco spezzato
rng = np.random.default_rng(52)
arg = [a for a in sys.argv[1:] if a != "--"]
TRIS = int(arg[2]) if len(arg) > 2 else 34000


def posa(percorso):
    """La mesh nella posa finale e la testa delle ossa delle braccia, metri, davanti = -Y."""
    bpy.ops.wm.open_mainfile(filepath=percorso)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    a = bpy.data.actions["Vanish"]
    arm.animation_data.action = a
    arm.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(int(a.frame_range[1]))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, n = [], [], 0
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        v = np.array([o.matrix_world @ q.co for q in me.vertices])
        V.append(v)
        F.append(np.array([t.vertices for t in me.loop_triangles]) + n)
        n += len(v)
        if o.name == "leshy":
            corpo_n = n
    ossa = {b.name: np.array(arm.matrix_world @ b.head) for b in arm.pose.bones}
    return np.concatenate(V), np.concatenate(F), corpo_n, ossa


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def capsula(P, a, b, ra, rb):
    d = b - a
    h = np.clip(((P - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(P - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h), h


def rumore(p, seme):
    """Rumore liscio 3D ripetibile, circa -1..1."""
    g = np.random.default_rng(seme).uniform(-1, 1, (24, 24, 24))
    i = np.floor(p).astype(int)
    f = p - i
    f = f * f * (3 - 2 * f)
    r = 0
    for c in np.ndindex(2, 2, 2):
        w = np.prod([f[..., k] if c[k] else 1 - f[..., k] for k in range(3)], 0)
        r = r + w * g[tuple((i[..., k] + c[k]) % 24 for k in range(3))]
    return r


V, F, corpo_n, ossa = posa(arg[0])
pelle = V[:corpo_n]
albero_pelle = cKDTree(V)
print("altezza", V[:, 2].max().round(2), {k: ossa[k].round(2) for k in ("upper_arm.L", "forearm.L", "hand.L", "hand.R", "head")})

# --- linee: tronco, rami, radici ---
quote = np.array([-0.12, 0.05, 0.30, 0.60, 0.95, 1.30, 1.60, 1.85, 2.10, CIMA])
raggi = np.array([0.40, 0.355, 0.315, 0.300, 0.265, 0.262, 0.255, 0.225, 0.175, 0.125])
mezzo = []
for z in quote:                                                      # l'asse segue il corpo e lisciato si piega appena
    q = pelle[(abs(pelle[:, 2] - z) < 0.10) & (np.hypot(pelle[:, 0], pelle[:, 1]) < 0.42)]
    mezzo.append((q[:, :2].min(0) + q[:, :2].max(0)) / 2 if len(q) > 50 else (mezzo[-1] if mezzo else np.zeros(2)))
mezzo = np.array(mezzo)
mezzo = np.stack([np.convolve(np.pad(mezzo[:, k], 1, mode="edge"), [0.25, 0.5, 0.25], "valid") for k in (0, 1)], 1)
rami = []                                                            # (punti, raggi)
for lato, lungo in (("L", 0.34), ("R", 0.26)):
    s, g, h = (ossa[f"{o}.{lato}"] for o in ("upper_arm", "forearm", "hand"))
    v = (h - g) / np.linalg.norm(h - g)
    punta = V[np.argmax(np.where(np.linalg.norm(V - h, axis=1) < 0.36, (V - h) @ v, -9))]
    fuori = np.array([np.sign(h[0]), 0, 0])
    fine = punta + v * lungo * 0.40 - fuori * 0.10 + np.array([0, 0.05, 0.08])
    rami.append((np.array([s * [0.55, 1, 1], g, h, (h + punta) / 2, fine]), np.array([0.135, 0.105, 0.084, 0.088, 0.062])))
    # le dita restano come rametti storti
    for giro_, l, r in ((-0.75, 0.30, 0.024), (0.15, 0.40, 0.028), (0.95, 0.26, 0.022)):
        d = v * 0.8 + fuori * np.sin(giro_) * 0.9 + np.array([0, -np.cos(giro_) * 0.55, 0.25])
        a = (h + punta) / 2 + v * 0.04
        rami.append((np.array([a, a + d * l * 0.5 + [0, 0, -0.02], a + d * l + fuori * 0.04]), np.array([r * 1.5, r, r * 0.6])))
    # forcelle spezzate: una dal polso, una dal gomito
    for a, d, r, l in ((h * 0.6 + g * 0.4, fuori * 0.75 + [0, 0.35, 0.55], 0.042, 0.36), (g, fuori * 0.55 + [0, -0.30, -0.42], 0.05, 0.24)):
        d = np.array(d) / np.linalg.norm(d)
        rami.append((np.array([a, a + d * l * 0.55, a + d * l + [0, 0, 0.05]]), np.array([r * 1.25, r, r * 0.55])))
# rametti sul tronco
for z, az, l, r in ((1.22, 200, 0.34, 0.040), (0.80, 60, 0.20, 0.036), (1.95, 130, 0.36, 0.038)):
    d = np.array([np.sin(np.radians(az)), -np.cos(np.radians(az)), 0.62])
    c = np.array([*[np.interp(z, quote, mezzo[:, k]) for k in (0, 1)], z])
    rami.append((np.array([c, c + d * 0.24, c + d * (0.24 + l)]), np.array([r * 1.6, r, r * 0.5])))
radici = []
for k, az in enumerate(np.arange(8) * 45 + rng.uniform(-14, 14, 8)):
    a = np.radians(az)
    l = rng.uniform(0.34, 0.62)
    d, lato_ = np.array([np.sin(a), -np.cos(a), 0]), np.array([np.cos(a), np.sin(a), 0]) * rng.uniform(-0.16, 0.16)
    b = np.array([*mezzo[0], 0])
    radici.append((np.array([b + d * 0.22 + [0, 0, 0.30], b + d * 0.40 + [0, 0, 0.09], b + d * (0.40 + l * 0.5) + lato_ * 0.6 + [0, 0, 0.022], b + d * (0.40 + l) + lato_ * 1.6 + [0, 0, -0.07]]),
                   np.array([0.13, 0.092, 0.058, 0.03]) * rng.uniform(0.85, 1.2)))


def curva(p, r, n=14):
    """Linea spezzata -> Catmull-Rom con n tratti."""
    q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    t = np.linspace(0, len(p) - 1 - 1e-6, n + 1)
    i = t.astype(int)
    f = (t - i)[:, None]
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3), np.interp(t, np.arange(len(p)), r)


# --- campo ---
basso, alto = V.min(0) - [0.55, 0.62, 0.0], V.max(0) + [0.55, 0.62, 0.55]
basso[2], alto[0], alto[1] = -0.16, max(alto[0], 1.15), max(alto[1], 1.0)
basso[:2] = np.minimum(basso[:2], [-1.15, -1.0])
N = np.ceil((alto - basso) / VOCE).astype(int)
P = np.stack(np.meshgrid(*[basso[k] + VOCE * np.arange(N[k]) for k in range(3)], indexing="ij"), -1).astype(np.float32)
print("griglia", N)
zc = P[..., 2]
cx, cy = (np.interp(zc, quote, mezzo[:, k]) for k in (0, 1))
dx, dy = P[..., 0] - cx, P[..., 1] - cy
ang = np.arctan2(dx, -dy)
rr = np.hypot(dx, dy)
schiaccia = 1 + 0.10 * np.cos(2 * ang) * np.clip(1 - zc / 0.9, 0, 1) * -1    # ai piedi più largo che profondo
lobi = 0.035 * np.sin(3 * ang + 1.1 + 0.9 * zc) + 0.022 * np.sin(5 * ang + 2.0 - 1.6 * zc)
campo = (rr - (np.interp(zc, quote, raggi) + lobi) * schiaccia).astype(np.float32)
parte = np.zeros(campo.shape, np.int16)                              # 0 tronco, 1.. rami e radici
for k, (p, r) in enumerate(rami + radici):
    q, rq = curva(p, r)
    m = tuple(slice(max(0, int((lo - 0.30 - b) / VOCE)), int((hi + 0.30 - b) / VOCE) + 1) for lo, hi, b in zip(q.min(0), q.max(0), basso))
    d = np.full(campo[m].shape, 9.0, np.float32)
    for a, b, ra, rb in zip(q[:-1], q[1:], rq[:-1], rq[1:]):
        d = np.minimum(d, capsula(P[m], a, b, ra, rb)[0])
    if k < len(rami):                                                # spezzato, a schegge, non arrotondato
        t = (q[-1] - q[-3]) / np.linalg.norm(q[-1] - q[-3])
        w = P[m] - q[-1]
        lungo_ = w @ t
        d = np.where(np.linalg.norm(w, axis=-1) < 0.22, np.maximum(d, (lungo_ - 0.9 * rq[-1] * rumore((w - lungo_[..., None] * t) * 0.9 / rq[-1] + 9, 11 + k)) * 0.8), d)
    parte[m] = np.where(d < campo[m], k + 1, parte[m])
    campo[m] = smin(campo[m], d, 0.10 if len(p) == 5 else 0.045)
# il corpo resta sempre dentro: la corteccia passa almeno 1,5 cm sopra pelle e panno. Chioma, felci e corna possono spuntare come verde vivo.
vicino = campo < 0.40
dist = np.full(campo.shape, 9.0, np.float32)
dist[vicino] = cKDTree(pelle[pelle[:, 2] < 9]).query(P[vicino], distance_upper_bound=0.12, workers=4)[0].clip(0, 9)
campo = smin(campo, gaussian_filter(dist, 1.0) - 0.026, 0.05)

# --- corteccia: creste lunghe nel verso del legno, più strette sui rami ---
n1 = rumore(np.stack([np.sin(ang) * 2.2, np.cos(ang) * 2.2, zc * 1.3], -1) + 5, 1)
creste = np.sin(ang * 15 + 3.4 * n1 + 1.1 * np.sin(zc * 3.1)) * 0.6 + rumore(np.stack([dx * 17, dy * 17, zc * 4.2], -1), 2) * 0.9
placche = rumore(np.stack([dx * 6, dy * 6, zc * 5.0], -1), 3)
sul_tronco = (parte == 0)
forza = np.where(sul_tronco, 0.017, 0.010)
campo = campo - forza * creste.clip(-1.4, 1) - 0.014 * placche
# cima spezzata a schegge
taglio = CIMA - 0.10 + 0.16 * np.abs(np.sin(ang * 2.5 + 0.7)) - 0.20 * (dx * 2.2 + 0.4) + 0.05 * rumore(np.stack([dx * 30, dy * 30, zc * 0], -1), 4)
campo = np.where((parte == 0) & (zc > 2.0), np.maximum(campo, (zc - taglio) * 0.7), campo)
campo[..., 0] = 0.05
campo = gaussian_filter(campo, 0.6)

g = np.pad(campo, 1, constant_values=0.2)
fuori_, _ = label(g > 0)                                             # le cavità interne (il corpo) si riempiono
g[(g > 0) & (fuori_ != fuori_[0, 0, 0])] = -0.02
pieno, quanti = label(g < 0)
g[(g < 0) & (pieno != np.bincount(pieno[g < 0]).argmax())] = 0.02
v, f, _, _ = marching_cubes(g, 0.0, spacing=(VOCE,) * 3)
v = v + basso - VOCE
print("superficie", len(v), len(f))

# --- riduzione in Blender, a parità di sagoma ---
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
me = bpy.data.meshes.new("leshy_tronco")
me.from_pydata(v.tolist(), [], f[:, ::-1].tolist())
ob = bpy.data.objects.new("leshy_tronco", me)
bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
mod = ob.modifiers.new("d", "DECIMATE")
mod.ratio = TRIS / len(f)
bpy.ops.object.modifier_apply(modifier="d")
me = ob.data
me.shade_smooth()
v = np.array([q.co for q in me.vertices])
no = np.array([q.normal for q in me.vertices])
if (no * (v - [*mezzo[4], 1])).sum(1).mean() < 0:
    me.flip_normals()
    no = -no

# --- da dove nasce ogni punto, e quando ---
bvh = BVHTree.FromPolygons(V.tolist(), F.tolist())
da = np.array([bvh.find_nearest(p)[0] for p in v])
dentro = da - no * 0.012                                             # comincia appena sotto il panno
lungo = np.linalg.norm(v - da, axis=1)
spalla = {l: ossa[f"upper_arm.{l}"] for l in "LR"}
quando = 0.06 + 0.62 * da[:, 2] / 1.70
for l, s in (("L", 1), ("R", -1)):
    via = np.linalg.norm(da - spalla[l], axis=1)
    b = (da[:, 0] * s > abs(spalla[l][0]) + 0.02) & (da[:, 2] > 1.05)
    quando[b] = 0.06 + 0.62 * spalla[l][2] / 1.70 + 0.24 * (via[b] / 0.85).clip(0, 1)
q = pelle[pelle[:, 2] > ossa["head"][2]]
testa_ = (da[:, 2] > ossa["head"][2] - 0.02) & (np.hypot(da[:, 0] - ossa["head"][0], da[:, 1] - ossa["head"][1]) < 0.24)
quando[testa_] = 0.70 + 0.22 * ((da[testa_, 2] - ossa["head"][2]) / 0.40).clip(0, 1)
quando += 0.10 * (lungo - 0.05).clip(0, 0.6) / 0.6
quando += 0.035 * rumore(np.stack([v[:, 0] * 9, v[:, 1] * 9, v[:, 2] * 5], -1), 7)
vicini = cKDTree(v)                                                  # il fronte è continuo: media sui vicini
quando = quando[vicini.query(v, k=24)[1]].mean(1) * 0.75 + quando * 0.25
quando = np.interp(quando, [quando.min(), quando.max()], [0.0, 1.0])

# --- uv, apertura, muschio ---
idx = vicini.query(v, k=40)[1]
incavo = ((v[idx].mean(1) - v) * no).sum(1)                          # positivo nelle fessure
apre = np.interp(incavo, [-0.004, 0.0, 0.006], [1.0, 0.85, 0.25])
centro = np.stack([np.interp(v[:, 2], quote, mezzo[:, k]) for k in (0, 1)], 1)
linee = [curva(p, r) for p, r in rami + radici]
pr = np.full(len(v), -1)
md = np.hypot(*(v[:, :2] - centro).T) - np.interp(v[:, 2], quote, raggi) - 0.05
UVa, UVb = np.arctan2(v[:, 0] - centro[:, 0], -(v[:, 1] - centro[:, 1])), v[:, 2].copy()
giro = np.interp(v[:, 2], quote, raggi)
for k, (q, rq) in enumerate(linee):
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    d = np.linalg.norm(v[:, None] - q[None], axis=2)
    i = d.argmin(1)
    dd = d.min(1) - rq[i]
    t = np.gradient(q, axis=0)[i]
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    e1 = np.cross(t, [0.13, 0.97, 0.2])
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(t, e1)
    w = v - q[i]
    b = dd < np.minimum(md, 0.05)
    UVa[b] = np.arctan2((w * e2).sum(1), (w * e1).sum(1))[b]
    UVb[b] = (l[i] + (w * t).sum(1))[b]
    giro[b], pr[b], md[b] = 0.09, k, dd[b]
tri = np.array([p.vertices for p in me.polygons])
pt = np.array([np.bincount(pr[t] + 1).argmax() - 1 for t in tri])
RIPETE = lambda p: 4.0 if p < 0 else 1.0                             # giri di corteccia attorno al tronco e ai rami
su = no[:, 2]
verde = (0.55 * np.clip(su * 1.3, 0, 1) + 0.75 * np.clip(1 - v[:, 2] / 0.75, 0, 1) + 0.35 * np.clip(no[:, 1], 0, 1)).clip(0, 1)
uv = me.uv_layers.new(name="UVMap")
u3, u4, u5 = (me.uv_layers.new(name=n) for n in ("UV2", "UV3", "UV4"))
via = dentro - v
gd = np.stack([via[:, 0], via[:, 2], -via[:, 1]], 1)                 # assi di Godot
col = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
for p, t, parte_ in zip(me.polygons, tri, pt):
    a = UVa[t]
    a = np.where(a - a[0] > np.pi, a - 2 * np.pi, np.where(a - a[0] < -np.pi, a + 2 * np.pi, a))
    for li, vi, ai in zip(p.loop_indices, t, a):
        uv.data[li].uv = (ai / (2 * np.pi) * RIPETE(parte_), UVb[vi] / 0.95)
        u3.data[li].uv = (0, 0)
        u4.data[li].uv = (gd[vi, 0], 1 - gd[vi, 1])
        u5.data[li].uv = (gd[vi, 2], 1 - quando[vi])
        col.data[li].color_srgb = (apre[vi], min(1, max(0, v[vi, 2] / 1.2)), verde[vi], 1)
ma = bpy.data.materials.new("M_Leshy_Tronco")
me.materials.append(ma)
bpy.ops.export_scene.gltf(filepath=arg[1], use_selection=True, export_format="GLB", export_vertex_color="ACTIVE", export_all_vertex_colors=False)
TB = BVHTree.FromPolygons(v.tolist(), tri.tolist())
scoperti = []                                                        # pelle che la corteccia finita non copre, metri
for q in pelle[::15]:
    a, b = TB.find_nearest(q)[:2]
    scoperti.append((np.array(q) - np.array(a)) @ np.array(b))
scoperti = np.array(scoperti)
print("tris", len(tri), "vertici", len(v), "alto", v[:, 2].max().round(2), "pelle scoperta (quota, max cm)", (scoperti > 0.004).mean().round(4), (scoperti.max() * 100).round(1))
