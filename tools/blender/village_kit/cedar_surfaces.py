# Superfici condivise della PR 682 sui pezzi forest_*: facce con un materiale proprio e texture ripetute.
# Uso, attorno alle chiamate che costruiscono la parte:   with surf(mb, "kiln_clay", "affumicato"): ...
# cyl=(x, y): UV cilindriche attorno a quell'asse verticale (cupole, tronchi in piedi).
from contextlib import contextmanager

sys.path.insert(0, f"{HERE}/../../art/material_maker")
import surface_library as CS_LIB

CS_BASE = 5                                        # dopo i materiali del kit
CS_SIDE = 2048                                     # lato delle copie in gioco: un tile copre 0.5-2 m


def cs_slot(name, variant):
    label = "M_surface_%s" % name + ("__%s" % variant if variant else "")
    for i, m in enumerate(MATS):
        if m.name == label:
            return i
    m = bpy.data.materials.new(label)
    m.use_nodes = True
    MATS.append(m)
    return len(MATS) - 1


@contextmanager
def surf(mb, name, variant=None, scale=1.0, cyl=None):
    f0, v0 = len(mb.f), len(mb.v)
    yield
    if C.lod and name in ("herb_bundle", "resin"):                 # minuti: da lontano basta la tinta del kit
        return
    slot, tile = cs_slot(name, variant), CS_LIB.tile(name) * scale
    for fi in range(f0, len(mb.f)):
        p = [mb.v[i] for i in mb.f[fi]]
        n = (p[1] - p[0]).cross(p[-1] - p[0]) if len(p) < 4 else (p[2] - p[0]).cross(p[3] - p[1])
        if cyl and abs(n.z) < 0.8 * n.length:
            ang = [math.atan2(q.y - cyl[1], q.x - cyl[0]) for q in p]
            ang = [a + 6.2831853 if max(ang) - a > 3.1416 else a for a in ang]
            radius = sum(math.hypot(q.x - cyl[0], q.y - cyl[1]) for q in p) / len(p)
            turns = max(1, round(6.2831853 * radius / tile))      # giri interi: nessuna giuntura
            uvs = [(a / 6.2831853 * turns, q.z / tile) for a, q in zip(ang, p)]
        elif abs(n.z) >= max(abs(n.x), abs(n.y)):
            uvs = [(q.x / tile, q.y / tile) for q in p]
        elif abs(n.x) >= abs(n.y):
            uvs = [(q.y / tile, q.z / tile) for q in p]
        else:
            uvs = [(q.x / tile, q.z / tile) for q in p]
        mb.uv[fi], mb.m[fi] = uvs, slot
    for i in range(v0, len(mb.v)):                                # la tinta del kit diventa sola ombra
        k = min(1.0, max(0.55, 0.55 + 0.7 * sum(mb.c[i][:3]) / 3))
        mb.c[i] = (k, k, k)


def cs_texture(out_root, source, side, keep_alpha):
    """Copia ridotta di una superficie in <out>/cedar_deep/surfaces/; torna il nome del file."""
    stem = os.path.splitext(os.path.basename(source))[0]
    name = stem + (".png" if keep_alpha else ".jpg")
    target = f"{out_root}/cedar_deep/surfaces/{name}"
    if not os.path.isfile(target):
        os.makedirs(os.path.dirname(target), exist_ok=True)
        im = PI.open(source).convert("RGBA" if keep_alpha else "RGB")
        im = im.resize((min(side, im.width), min(side, im.height)), PI.LANCZOS)
        im.save(target) if keep_alpha else im.save(target, quality=92)
    return name


def cs_inject(path, out_root):
    """Collega le superfici ai materiali M_surface_* del GLB, con file condivisi accanto ai pezzi."""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    if not any(m["name"].startswith("M_surface_") for m in j.get("materials", [])):
        return
    images, textures = j.setdefault("images", []), j.setdefault("textures", [])
    j.setdefault("samplers", [{}])

    def tex(name):
        uri = "../surfaces/" + name
        images.append({"mimeType": "image/png" if name.endswith("png") else "image/jpeg", "name": name[:-4], "uri": uri})
        textures.append({"sampler": 0, "source": len(images) - 1})
        return {"index": len(textures) - 1}

    for m in j["materials"]:
        if not m["name"].startswith("M_surface_"):
            continue
        surface, _, variant = m["name"][len("M_surface_"):].partition("__")
        files = CS_LIB.paths(surface, variant or None)
        _, roughness, metallic = CS_LIB.SPECS[surface]
        probe = PI.open(files["albedo"])
        cut = probe.mode == "RGBA" and probe.getextrema()[3][0] < 255
        m["pbrMetallicRoughness"] = {"baseColorTexture": tex(cs_texture(out_root, files["albedo"], CS_SIDE, cut)),
                                     "roughnessFactor": roughness, "metallicFactor": metallic}
        m["normalTexture"] = tex(cs_texture(out_root, files["normal"], CS_SIDE, False))
        if cut:
            m.update(alphaMode="MASK", alphaCutoff=0.5, doubleSided=True)
        if "emission" in files:
            m.update(emissiveTexture=tex(cs_texture(out_root, files["emission"], 1024, False)), emissiveFactor=[1, 1, 1])
    t = json.dumps(j, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    rest = b[20 + n:]
    open(path, "wb").write(b[:8] + struct.pack("<II", 20 + len(t) + len(rest), len(t)) + b[16:20] + t + rest)


# Agganci al costruttore senza toccare build.py: export con le superfici, controllo UV solo sulle facce del kit.
cs_export_kit, cs_check_kit = export, check


def export(o, path, imgs=True):
    cs_export_kit(o, path, imgs)
    if imgs:
        cs_inject(path, OUT)


def check(me):
    """Le facce con superficie o acqua ripetono la texture: le loro UV escono da 0..1 di proposito."""
    bad, _, unused, nan = cs_check_kit(me)
    uvs = me.uv_layers[0].data
    out = sum(not (-.001 <= uvs[k].uv.x <= 1.001 and -.001 <= uvs[k].uv.y <= 1.001)
              for p in me.polygons if p.material_index < CS_BASE for k in p.loop_indices)
    return [bad, out, unused, nan]


# Pezzi fitti dell'erbolaria e della sorgente (misura sul PC del 24/12): i due livelli vicini si
# assottigliano unendo spigoli, senza toccare materiali, UV e tinte.
# Un file per pezzo, cedar_light/<nome>.txt, con la quota di triangoli da tenere nel livello vicino.
CS_LIGHT = {f[:-4]: float(open(f"{HERE}/cedar_light/{f}").read()) for f in os.listdir(f"{HERE}/cedar_light")}
import bmesh

cs_export_full = export


def export(o, path, imgs=True):
    ratio = CS_LIGHT.get(os.path.basename(path)[:-4].removesuffix("_LOD1").removesuffix("_LOD2"))
    if imgs and ratio and ratio < 1 and not path.endswith("_LOD2.glb"):
        mod = o.modifiers.new("light", "DECIMATE")
        mod.ratio = ratio if "_LOD1" not in path else min(1.0, ratio + .15)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bm = bmesh.new()                       # il taglio lascia vertici sciolti e facce nulle
        bm.from_mesh(o.data)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-9], context="FACES_ONLY")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        uv = bm.loops.layers.uv[0]
        for f in bm.faces:
            if f.material_index < CS_BASE:     # l'atlante sta tutto in 0..1
                for l in f.loops:
                    l[uv].uv = (min(1.0, max(0.0, l[uv].uv.x)), min(1.0, max(0.0, l[uv].uv.y)))
        bm.to_mesh(o.data)
        bm.free()
    cs_export_full(o, path, imgs)
