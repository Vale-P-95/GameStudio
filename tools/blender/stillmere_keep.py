"""La rocca di Wyrmcrest vista da Stillmere: un modello solo, dai pezzi di sentina_exterior.py.

Unisce rupe, castello e portone (out_crag, out_castle, out_gatehouse), raccoglie i loro quaranta
materiali in nove superfici con la tinta nel colore dei vertici, e scrive tre livelli di dettaglio e
la collisione. Nessuna forma nuova: chi cambia la rocca cambia sentina_exterior.py e rilancia questo.

Uso: python3 tools/blender/stillmere_keep.py [cartella]
"""

import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SENTINA = ROOT / "assets/art/3d/environments/sentina"
OUT = ROOT / "assets/art/3d/environments/stillmere/wyrmcrest_keep"
PARTS = ("out_crag", "out_castle", "out_gatehouse")
# Superficie e tinta (lineare) di ogni materiale della rocca; le tinte sono quelle di SentinaProps.
LOOKS = {
    "ashlar_cool": ("stone", (1.0, 0.95, 0.89)), "ashlar_moss": ("stone", (0.80, 0.86, 0.62)),
    "thatch_old": ("thatch", (0.7, 0.86, 0.68)), "straw_dark": ("thatch", (0.44, 0.52, 0.45)),
    "moss": ("moss", (0.36, 0.50, 0.22)), "rope": ("small", (0.21, 0.13, 0.05)),
    "wood_salt_scuro": ("wood", (1.0, 1.0, 1.0)), "wood_salt": ("wood", (1.3, 1.15, 1.0)),
    "bark_dead": ("wood", (0.6, 0.7, 0.78)), "iron_worn_nero": ("small", (0.05, 0.05, 0.06)),
    "iron_worn_ruggine": ("small", (0.16, 0.07, 0.04)), "dark": ("plain", (0.02, 0.016, 0.02)),
    "banner_sage": ("plain", (0.147, 0.232, 0.073)), "cream": ("small", (0.60, 0.55, 0.30)),
    "plaster_2s": ("plain", (0.25, 0.18, 0.11)), "crag": ("rock", (1.0, 0.97, 0.75)),
    "crag_deep": ("rock", (0.66, 0.6, 0.72)), "crag_grey": ("rock", (0.96, 0.94, 0.75)),
    "glow": ("glow", (1.0, 1.0, 1.0)), "ivy": ("ivy", (0.95, 1.0, 0.9)),
}
# Quota di triangoli che resta a ogni livello, per superficie: l'edera e' fatta di cartoncini.
LEVELS = (
    {"": 1.0},
    {"": 0.22, "stone": 1.0, "ivy": 0.5, "moss": 0.3, "glow": 1.0, "plain": 0.6, "small": 0.18},
    {"": 0.12, "ivy": 0.5, "moss": 0.0, "glow": 1.0, "plain": 0.6, "wood": 0.4, "small": 0.18},
)
# Il muschio porta la paglia, come nella Sentina: resta un pezzo a parte per non finire nei tetti.
PAINTS = {"moss": "thatch"}
# Da lontano il muschio non ha piu' ciuffi: tinge la pietra e la roccia che copriva.
# Colore visto (lineare) diviso per il colore medio del disegno che sta sotto.
MOSS = (0.123, 0.079, 0.0075)
UNDER = {"stone": (0.237, 0.218, 0.149), "rock": (0.206, 0.193, 0.106)}
GREEN_REACH = 0.7
# Dietro i conci del livello di mezzo sta la stessa pelle, rientrata: le fughe non lasciano vedere il cielo.
BACKING = 0.1
# Da lontano conci e covoni sono 100 mila triangoli staccati che non si possono ridurre (i tetti si
# sfilacciavano): muro e paglia diventano una pelle sola, a cubetti di questa misura (m), con la tinta
# presa dai pezzi sotto e il disegno steso dallo shader (keep_*_far, senza UV).
SKIN = {"stone": 0.24, "thatch": 0.24}
THICK = 0.3
SKIN_SHARE = {"stone": 0.035, "thatch": 0.045}


def load():
    """Le facce di tutti i pezzi, divise per superficie."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = {}
    for name in PARTS:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(SENTINA / f"{name}.glb"))
        for thing in set(bpy.data.objects) - before:
            if thing.type != "MESH":
                continue
            mesh = thing.data
            mesh.transform(thing.matrix_world)
            thing.matrix_world.identity()
            tint = np.ones((len(mesh.loops), 4), np.float32)
            for i, face in enumerate(mesh.polygons):
                look = mesh.materials[face.material_index].name.split(".")[0]
                tint[list(face.loop_indices), :3] = LOOKS[look][1]
            layer = mesh.color_attributes.new("tint", "FLOAT_COLOR", "CORNER")
            layer.data.foreach_set("color", np.minimum(tint, 1.0).ravel())
            slots = [m.name.split(".")[0] for m in mesh.materials]
            for surface in sorted({LOOKS[s][0] for s in slots}):
                copy = mesh.copy()
                keep = {i for i, s in enumerate(slots) if LOOKS[s][0] == surface}
                part = bpy.data.objects.new(surface, copy)
                bpy.context.collection.objects.link(part)
                drop(copy, keep)
                groups.setdefault(surface, []).append(part)
            bpy.data.objects.remove(thing)
    return {surface: join(surface, parts) for surface, parts in groups.items()}


def drop(mesh, keep):
    """Lascia solo le facce dei materiali `keep`."""
    import bmesh

    body = bmesh.new()
    body.from_mesh(mesh)
    bmesh.ops.delete(body, geom=[f for f in body.faces if f.material_index not in keep], context="FACES")
    for face in body.faces:
        face.material_index = 0
    body.to_mesh(mesh)
    body.free()
    mesh.materials.clear()


def paint(name):
    """Un materiale solo per nome: il gioco riconosce la vernice dal nome, e Blender numererebbe i doppioni."""
    return bpy.data.materials.get(f"keep_{name}") or bpy.data.materials.new(f"keep_{name}")


def join(surface, parts):
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    whole = bpy.context.view_layer.objects.active
    whole.name = surface
    whole.data.materials.clear()
    whole.data.materials.append(paint(PAINTS.get(surface, surface)))
    return whole


def skin(part, whole, surface, inset=0.0):
    """Riduce i pezzi a una pelle continua che tiene merli, torri, contrafforti e falde."""
    # I tamponamenti dei timpani sono fogli aperti: senza spessore i cubetti non li vedono.
    thick = part.modifiers.new("thick", "SOLIDIFY")
    thick.thickness, thick.offset = THICK, -1.0
    cubes = part.modifiers.new("skin", "REMESH")
    cubes.mode, cubes.voxel_size, cubes.use_smooth_shade = "VOXEL", SKIN[surface], False
    thin = part.modifiers.new("thin", "DECIMATE")
    thin.ratio = SKIN_SHARE[surface]
    if inset:
        back = part.modifiers.new("back", "DISPLACE")
        back.strength, back.mid_level = -inset, 0.0
    graph = bpy.context.evaluated_depsgraph_get()
    flat = bpy.data.meshes.new_from_object(part.evaluated_get(graph))
    part.modifiers.clear()
    part.data = flat
    from mathutils.kdtree import KDTree

    source = whole.data
    tints = np.empty(len(source.loops) * 4, np.float32)
    source.color_attributes["tint"].data.foreach_get("color", tints)
    tints = tints.reshape(-1, 4)
    tree = KDTree(len(source.polygons))
    for face in source.polygons:
        tree.insert(face.center, face.loop_start)
    tree.balance()
    for old in list(flat.color_attributes):
        flat.color_attributes.remove(old)
    layer = flat.color_attributes.new("tint", "FLOAT_COLOR", "POINT")
    for i, point in enumerate(flat.vertices):
        near = [tints[at] for _, at, _ in tree.find_n(point.co, 6)]
        layer.data[i].color = np.mean(near, 0)
    flat.materials.clear()
    flat.materials.append(paint(f"{surface}_far"))


def seen_only(part, back):
    """Toglie le facce che nessuno puo' vedere (retro e letti dei conci, chiusi dalla pelle `back`)."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    body = bmesh.new()
    body.from_mesh(part.data)
    wall = body.copy()
    wall.from_mesh(back.data)
    tree = BVHTree.FromBMesh(wall)
    wall.free()
    golden = np.pi * (3 - 5**0.5)
    ways = [
        Vector((np.cos(golden * i) * (1 - z * z) ** 0.5, np.sin(golden * i) * (1 - z * z) ** 0.5, z))
        for i, z in enumerate(np.linspace(0.97, -0.97, 60))
    ]

    def hidden(face):
        spots = [face.calc_center_median()]
        spots += [spots[0].lerp(v.co, 0.7) for v in face.verts]
        for spot in spots:
            for way in ways:
                if way.dot(face.normal) > 0.12 and tree.ray_cast(spot + face.normal * 0.004, way, 1.5)[0] is None:
                    return False
        return True

    bmesh.ops.delete(body, geom=[f for f in body.faces if hidden(f)], context="FACES")
    body.to_mesh(part.data)
    body.free()


def green_over(part, surface, groups):
    """Tinge i vertici di `part` dove il muschio li copriva da vicino."""
    from mathutils.kdtree import KDTree

    mesh = part.data
    layer = mesh.color_attributes["tint"]
    points = [mesh.vertices[c.vertex_index].co for c in mesh.loops] if layer.domain == "CORNER" else [v.co for v in mesh.vertices]
    under = np.array(UNDER[surface])
    disc = np.pi * GREEN_REACH**2
    faces = groups["moss"].data.polygons
    tree = KDTree(len(faces))
    for f in faces:
        tree.insert(f.center, f.index)
    tree.balance()
    known = {}
    for i, point in enumerate(points):
        key = tuple(round(x, 3) for x in point)
        if key not in known:  # meta' delle facce di un ciuffo guarda altrove
            known[key] = min(1.0, sum(faces[at].area * 0.5 for _, at, _ in tree.find_range(point, GREEN_REACH)) / disc)
        if known[key] > 0.02:
            old = np.array(layer.data[i].color[:3])
            layer.data[i].color = (*(old + (np.array(MOSS) / under - old) * known[key]), 1.0)


def write(path, things, plain=False):
    bpy.ops.object.select_all(action="DESELECT")
    for thing in things:
        thing.select_set(True)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True, export_apply=True,
        export_vertex_color="NONE" if plain else "ACTIVE", export_all_vertex_colors=False,
        export_texcoords=not plain, export_normals=True,
        export_materials="NONE" if plain else "EXPORT", export_yup=True,
    )


def main(out):
    groups = load()
    for level, shares in enumerate(LEVELS):
        made = []
        for surface, whole in groups.items():
            share = shares.get(surface, shares[""])
            if share == 0.0:
                continue
            part = whole.copy()
            part.data = whole.data.copy()
            bpy.context.collection.objects.link(part)
            if level == 1 and surface == "stone":
                back = whole.copy()
                back.data = whole.data.copy()
                bpy.context.collection.objects.link(back)
                skin(back, whole, surface, BACKING)
                made.append(back)
                seen_only(part, back)
            elif level == 2 and surface in SKIN:
                skin(part, whole, surface)
            elif share < 1.0:
                if surface != "ivy":
                    weld = part.modifiers.new("weld", "WELD")
                    weld.merge_threshold = 0.01 if level == 1 else 0.05
                thin = part.modifiers.new("thin", "DECIMATE")
                thin.ratio = share
            if level == 2 and surface in UNDER:
                if part.modifiers:
                    done = bpy.data.meshes.new_from_object(part.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                    part.modifiers.clear()
                    part.data = done
                green_over(part, surface, groups)
            made.append(part)
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        count = {p.name.split(".")[0]: len(p.evaluated_get(graph).data.loop_triangles) for p in made}
        write(out / f"wyrmcrest_keep_LOD{level}.glb", made)
        print("LOD", level, sum(count.values()), count)
        if level == 2:
            solid = [p for p in made if p.name.split(".")[0] in ("stone", "rock", "wood")]
            write(out / "wyrmcrest_keep_collision.glb", solid, True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
