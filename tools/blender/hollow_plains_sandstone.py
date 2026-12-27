"""Arenaria ocra a strati per la gola e i menhir di Hollow Plains (tavola rocce e terreni): colore solo nei
vertici, piu' la grana di pietra gia' caricata dal kit (hp_grain_*): nessuna texture nuova. Si esegue con exec
dopo le primitive del kit (K, MB, n3, lerp, Vector, bpy gia' definiti)."""
import bisect, json, struct

ROCK_MATERIAL = "M_HP_GorgeRock"
GRAIN_DIR = "../hp_house_kit/"

# colori sRGB della tavola
PALE_BED, CREAM_BED = (.95, .77, .47), (.90, .67, .36)
OCHRE_BED, AMBER_BED = (.82, .52, .24), (.87, .60, .28)
RUST_BED, BROWN_BED = (.70, .39, .20), (.53, .30, .19)
SHADE = (.42, .24, .22)          # ombra calda sotto gli strati sporgenti
DUST = (.91, .72, .36)           # polvere e paglia sui ripiani


def linear(c):
    return tuple(min(1.0, max(0.0, q)) ** 2.2 for q in c)


def mixed(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def rock_material():
    m = bpy.data.materials.new(ROCK_MATERIAL)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = .95
    bsdf.inputs["Specular IOR Level"].default_value = .1
    colour = nt.nodes.new("ShaderNodeVertexColor")
    colour.layer_name = "Col"
    nt.links.new(colour.outputs[0], bsdf.inputs["Base Color"])
    m.use_backface_culling = True
    return m


ROCK_SLOT = len(K["MATS"])
K["MATS"].append(rock_material())


class Beds:
    """Pila di strati: duri (spessi, in fuori) e teneri (sottili, scavati), divisi in blocchi."""

    def __init__(self, seed, lo, hi, hard=(.55, 1.25), soft=(.18, .34), width=60.0):
        r = random.Random(seed)
        self.edges, self.beds = [lo], []
        is_hard = True
        while self.edges[-1] < hi:
            thick = r.uniform(*(hard if is_hard else soft))
            if is_hard:
                colour = r.choice((PALE_BED, CREAM_BED, CREAM_BED, AMBER_BED, OCHRE_BED))
                out = r.uniform(.04, .16)
            else:
                colour = r.choice((RUST_BED, OCHRE_BED, RUST_BED, BROWN_BED))
                out = r.uniform(-.34, -.18)
            joints, at = [], -width / 2 - r.uniform(0, 3)
            while at < width / 2 + 4:
                joints.append((at, r.uniform(-.09, .09), r.uniform(.91, 1.07)))
                at += r.uniform(1.4, 4.8) if is_hard else r.uniform(3.0, 8.0)
            self.beds.append((is_hard, colour, out, joints))
            self.edges.append(self.edges[-1] + thick)
            is_hard = not is_hard or r.random() < .22

    def warp(self, x):
        """Gli strati ondulano e pendono appena."""
        return .55 * n3(Vector((x / 13, 0, 0)), 1.0, 31.0) + .10 * n3(Vector((x / 2.7, 0, 0)), 1.0, 37.0)

    def find(self, x, z):
        """(indice, quota dentro lo strato 0-1) nel punto."""
        t = z - self.warp(x)
        k = max(0, min(len(self.beds) - 1, bisect.bisect_right(self.edges, t) - 1))
        return k, max(0.0, min(1.0, (t - self.edges[k]) / (self.edges[k + 1] - self.edges[k])))

    def paint(self, x, z, k=None, u=None, dust=0.0, joint_width=.16):
        """(sporgenza in metri, colore sRGB) della roccia."""
        if k is None:
            k, u = self.find(x, z)
        is_hard, colour, out, joints = self.beds[k]
        at = x + .5 * n3(Vector((x / 3, z * 1.7, 0)), 1.0, 33.0)
        i = max(0, bisect.bisect_right([j[0] for j in joints], at) - 1)
        start, push, tone = joints[i]
        end = joints[i + 1][0] if i + 1 < len(joints) else start + 4.0
        out += push + (.10 if i % 2 else -.10) * ((at - start) / (end - start) - .5) * is_hard   # facce appena storte
        gap = min(at - start, end - at)
        joint = max(0.0, 1.0 - gap / joint_width) if is_hard else 0.0
        out -= .14 * joint
        c = tuple(q * tone for q in colour)
        # venature orizzontali, chiazze e colature
        streak = n3(Vector((x / 2.4, z * 5.5, 0)), 1.0, 41.0)
        c = mixed(c, PALE_BED, max(0.0, streak - .12) * 1.3)
        c = mixed(c, RUST_BED, max(0.0, -streak - .18) * 1.3)
        wash = 1.0 + .10 * n3(Vector((x / 1.3, z / .8, 0)), 1.0, 43.0) + .06 * n3(Vector((x * 2.6, z * 3.4, 0)), 1.0, 47.0)
        c = tuple(q * wash for q in c)
        stain = n3(Vector((x / .9, z / 7, 0)), 1.0, 53.0)
        c = mixed(c, BROWN_BED, max(0.0, stain - .30) * 1.1)
        if is_hard:
            c = mixed(c, SHADE, max(0.0, 1.0 - u / .10) * .50)          # labbro in ombra
            c = mixed(c, PALE_BED, max(0.0, (u - .88) / .12) * .65)     # spigolo al sole
        else:
            c = mixed(c, SHADE, .22 + .30 * max(0.0, (u - .55) / .45))
        c = mixed(c, SHADE, joint * .75)
        return out, mixed(c, DUST, dust)


def box_uv(p):
    """Grana stesa in metri (la texture si ripete)."""
    return ((p[0] + p[1] * .55) / 1.7, (p[2] + p[1] * .45) / 1.7)


def sandstone_rock(mb, R, beds, c, size, **kw):
    """Come rock(), ma con gli strati e la grana dell'arenaria. Il tono di rock() resta come ombra."""
    v0, f0 = len(mb.v), len(mb.f)
    rock(mb, R, c, size, (1.0, 1.0, 1.0), **kw)
    for i in range(v0, len(mb.v)):
        p = mb.v[i]
        _, colour = beds.paint(p.x + p.y * .6, p.z)
        mb.c[i] = linear(tuple(q * (.35 + .65 * mb.c[i][0]) for q in colour))
    for f in range(f0, len(mb.f)):
        mb.m[f] = ROCK_SLOT
        mb.uv[f] = [box_uv(mb.v[i]) for i in mb.f[f]]


def ochre(piece):
    """Il pezzo con le sue pietre (rock) dipinte nell'ocra e ruggine della gola: stessa forma, stessi triangoli, stesse
    collisioni. La tinta che il pezzo da' alla pietra sceglie lo strato: chiara = crema, scura = ruggine."""
    def painted_rock(mb, R, c, size, tint=(1.0, 1.0, 1.0), **kw):
        v0, f0 = len(mb.v), len(mb.f)
        _plain_rock(mb, R, c, size, (1.0, 1.0, 1.0), **kw)
        light = .5 * tint[0] + .4 * tint[1] + .1 * tint[2]
        tone = max(0.0, min(1.0, (.93 - light) / .30))
        base = mixed((1.0, .86, .60), (.87, .58, .29), tone * 2) if tone < .5 else \
            mixed((.87, .58, .29), (.60, .27, .14), tone * 2 - 1)
        up, turf = {}, set()
        for f in range(f0, len(mb.f)):
            u, w = mb.uv[f][0]
            if TURF[0] <= u <= TURF[0] + TURF[2] and TURF[1] <= w <= TURF[1] + TURF[3]:
                turf.add(f)
                continue
            a, b, d, e = (mb.v[i] for i in mb.f[f])
            n = (d - a).cross(e - b)
            for i in mb.f[f]:
                up[i] = up.get(i, Vector((0, 0, 0))) + n
            mb.m[f] = ROCK_SLOT
            mb.uv[f] = [box_uv(mb.v[i]) for i in mb.f[f]]
        for i, n in up.items():
            p, slope = mb.v[i], n.normalized().z
            shade = mb.c[i][0]
            band = n3(Vector((p.x * .5, p.y * .5, p.z * 7)), 1.0, 71.0)
            col = mixed(base, (.60, .27, .14), max(0.0, band - .05) * 1.1)
            col = mixed(col, (1.0, .82, .53), max(0.0, -band - .05) * 1.0)
            col = mixed(col, (1.0, .84, .55), max(0.0, min(1.0, (slope - .45) * 2.2)) * .65)
            col = mixed(col, (.36, .22, .24), max(0.0, min(.75, (1.0 - shade) * 1.15)) + max(0.0, -slope) * .2)
            mb.c[i] = linear(col)

    def build_piece(mb, R):
        global rock, _plain_rock
        _plain_rock = rock
        rock = painted_rock
        try:
            piece(mb, R)
        finally:
            rock = _plain_rock
    return build_piece


def finish_glb(path):
    """L'erba torna sulla prima superficie (vedi patch()); alla roccia la grana condivisa, per uri, e un filo di
    luce calda propria perche' in ombra resti ocra e non nera."""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    g, rest = json.loads(b[20:20 + n]), b[20 + n:]
    names = [m["name"] for m in g["materials"]]
    if ROCK_MATERIAL not in names:
        return
    for mesh in g["meshes"]:
        mesh["primitives"].sort(key=lambda p: 0 if "Grass" in names[p["material"]] else 1)
    images, textures = g.setdefault("images", []), g.setdefault("textures", [])
    first = len(textures)
    for name in ("hp_grain_albedo.png", "hp_grain_normal.png"):
        textures.append({"source": len(images)})
        images.append({"uri": GRAIN_DIR + name, "mimeType": "image/png", "name": name[:-4]})
    for m in g["materials"]:
        if m["name"] == ROCK_MATERIAL:
            m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": first}
            m["normalTexture"] = {"index": first + 1, "scale": .9}
            m["emissiveTexture"] = {"index": first}
            m["emissiveFactor"] = [.055, .028, .010]
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + len(rest))
                           + struct.pack("<I4s", len(j), b"JSON") + j + rest)


def finish_pieces(out):
    """Dopo l'export: rifinisce i GLB con la roccia dei pezzi appena costruiti."""
    for name in PIECES:
        if ONLY and name not in ONLY:
            continue
        for lod in ("", "_LOD1", "_LOD2"):
            path = f"{out}/{name}/{name}{lod}.glb"
            if ROCK_MATERIAL.encode() in open(path, "rb").read():
                finish_glb(path)
