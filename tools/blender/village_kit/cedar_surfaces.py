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
