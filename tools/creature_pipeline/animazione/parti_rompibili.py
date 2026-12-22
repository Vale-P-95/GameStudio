"""Stacca corna, punta della coda e simili come mesh a parte, da nascondere quando si rompono in gioco.

Uso (sul file con lo scheletro, prima di esporta_clip.py):
  blender -b scheletro.blend -P parti_rompibili.py -- --config creatura_rig.toml --out scheletro_parti.blend

Per ogni parte nel toml:
  [[parti]]
  nome = "Horns"            # nome del nodo in Godot
  punto = [0.22, -2.56, 1.40]     # un punto del piano di taglio, in metri di Blender (muso verso -Y)
  verso = [0.81, -0.58, 0.0]      # normale del piano, dalla creatura verso la parte
  scatola = [[0.1, -3.0, 1.27], [0.5, -2.35, 1.53]]   # il taglio non esce da qui
  seme = [0.24, -2.96, 1.31]      # un punto della parte, di solito la cima
  specchio = true           # ripete il taglio sul lato opposto (X cambiata di segno)
  tinta = "corno"           # superficie di rottura: "corno" oppure "coda"
Pesi e UV dei vertici nuovi sono interpolati, le normali si leggono dalla mesh intera, quindi finche' la parte e'
al suo posto il taglio non si vede. Sotto resta un moncone irregolare, chiuso anche sul lato della parte.
"""
import argparse
import os
import sys
import tomllib

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

SIZE = 512
RINGS = (0.9, 0.72, 0.5, 0.26)
RELIEF = (1.0, 0.62, 0.3, 0.12)  # schegge alte al bordo, fondo incavato: cosi' si spezza un corno
# colori sRGB dal centro al bordo
TINTS = {
    "corno": [(74, 54, 42), (122, 94, 68), (186, 156, 114), (148, 116, 86)],
    "coda": [(196, 176, 138), (158, 130, 96), (98, 76, 60), (70, 56, 48)],
}


def break_material(kind):
    name = "M_Rottura_" + kind.capitalize()
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    rng = np.random.default_rng(7)
    y, x = (np.mgrid[0:SIZE, 0:SIZE] + 0.5) / SIZE * 2 - 1
    ang = np.arctan2(y, x)
    wave = sum(rng.uniform(0.01, 0.03) * np.sin(k * ang + rng.uniform(0, 6.3)) for k in (2, 3, 5, 9))
    r = np.clip(np.hypot(x, y) + wave, 0, 1)
    fibre = np.interp((ang + np.pi) / (2 * np.pi), np.linspace(0, 1, 181), rng.normal(0, 1, 181), period=1)
    rgb = np.stack([np.interp(r, np.linspace(0, 1, 4), [c[i] for c in TINTS[kind]]) for i in range(3)], -1)
    rgb *= (1 + 0.035 * np.sin(r * 38 + 2 * fibre) + 0.11 * fibre * r)[..., None]
    pix = np.ones((SIZE, SIZE, 4), np.float32)
    pix[..., :3] = np.clip(rgb / 255, 0, 1)
    img = bpy.data.images.new("rottura_" + kind, SIZE, SIZE)
    img.pixels.foreach_set(pix.ravel())
    img.pack()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.85
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def corner_normals(me):
    n = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", n)
    return n.reshape(-1, 3)


def welded(me):
    """Copia della mesh con i vertici doppi delle cuciture UV uniti: senza, il taglio si ferma a ogni cucitura."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return bm


def in_box(co, box):
    return all(box[0][i] <= co[i] <= box[1][i] for i in range(3))


def cut(bm, point, normal, box, seed):
    """Taglia dentro la scatola e restituisce le facce della parte (dal seme fino al taglio)."""
    faces = [f for f in bm.faces if all(in_box(v.co, box) for v in f.verts)]
    geom = list({e for f in faces for e in f.edges} | {v for f in faces for v in f.verts}) + faces
    res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=point, plane_no=normal)
    ring = {e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)}
    bm.faces.ensure_lookup_table()
    start = min(bm.faces, key=lambda f: (f.calc_center_median() - seed).length_squared)
    seen, todo = {start}, [start]
    while todo:
        for e in todo.pop().edges:
            if e in ring:
                continue
            for g in e.link_faces:
                if g not in seen:
                    seen.add(g)
                    todo.append(g)
    out = [f for f in seen if (f.calc_center_median() - point).dot(normal) < -0.01]
    if out:
        raise SystemExit(f"TAGLIO APERTO: {len(out)} facce della parte stanno dietro il piano, allargare la scatola")
    return seen


def loops_of(edges):
    edges, loops = set(edges), []
    while edges:
        e = edges.pop()
        chain = [e.verts[0], e.verts[1]]
        while True:
            nxt = next((x for x in chain[-1].link_edges if x in edges), None)
            if nxt is None:
                break
            edges.discard(nxt)
            v = nxt.other_vert(chain[-1])
            if v is chain[0]:
                break
            chain.append(v)
        loops.append(chain)
    return loops


def cap(bm, normal, slot, rough):
    """Chiude il bordo aperto con anelli irregolari; `normal` guarda fuori dal pezzo che si chiude."""
    uv = bm.loops.layers.uv.active
    deform = bm.verts.layers.deform.active
    rng = np.random.default_rng(3)
    side = normal.orthogonal().normalized()
    up = normal.cross(side)
    cuts = np.sort(rng.uniform(0, 2 * np.pi, 9))
    high = rng.uniform(0.15, 1.0, 9)

    def shard(d):
        """Altezza della scheggia in quella direzione: denti a sega larghi e disuguali."""
        a = float(np.arctan2(d.dot(up), d.dot(side))) % (2 * np.pi)
        k = int(np.searchsorted(cuts, a)) % 9
        lo, hi = cuts[k - 1], cuts[k]
        width = (hi - lo) % (2 * np.pi)
        return high[k] * (1 - 0.8 * ((a - lo) % (2 * np.pi)) / width)

    count = 0
    for ring in loops_of([e for e in bm.edges if e.is_boundary and e.tag]):
        if len(ring) < 6:
            continue
        centre = sum((v.co for v in ring), Vector()) / len(ring)
        radius = sum((v.co - centre).length for v in ring) / len(ring)
        rows, scale = [[bm.verts.new(v.co) for v in ring]], [1.0]
        for t, k in zip(RINGS, RELIEF):
            rows.append([bm.verts.new(centre + (v.co - centre) * t
                                      + normal * radius * rough * k * shard((v.co - centre).normalized()))
                         for v in ring])
            scale.append(t)
        for row in rows:
            for new, old in zip(row, ring):
                for g, w in old[deform].items():
                    new[deform][g] = w
        top = bm.verts.new(centre + normal * radius * rough * 0.05)
        for g, w in ring[0][deform].items():
            top[deform][g] = w
        polar = {top: (0.5, 0.5)}
        for row, t in zip(rows, scale):
            for new, old in zip(row, ring):
                d = (old.co - centre).normalized()
                polar[new] = (0.5 + 0.48 * t * d.dot(side), 0.5 + 0.48 * t * d.dot(up))
        quads = []
        n = len(ring)
        for a, b in zip(rows, rows[1:]):
            quads += [(a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]) for i in range(n)]
        quads += [(rows[-1][i], rows[-1][(i + 1) % n], top) for i in range(n)]
        faces = [bm.faces.new(q) for q in quads]
        bmesh.ops.triangulate(bm, faces=[f for f in faces if len(f.verts) == 4])
        mine = [f for f in bm.faces if all(v in polar for v in f.verts)]
        if sum((f.normal * f.calc_area() for f in mine if not f.normal_update()), Vector()).dot(normal) < 0:
            bmesh.ops.reverse_faces(bm, faces=mine)
        for f in mine:
            f.material_index, f.smooth = slot, False
            for lo in f.loops:
                lo[uv].uv = polar[lo.vert]
        count += len(mine)
    return count


def restore_normals(ob, tree, tris, coords, normals, slots):
    """Normali della mesh intera sulla pelle; piatte sulle superfici di rottura."""
    me = ob.data
    out = np.zeros((len(me.loops), 3), np.float32)
    for f in me.polygons:
        if f.material_index in slots:
            out[list(f.loop_indices)] = f.normal
            continue
        hit = tree.find_nearest(f.center)[2]
        corners = [Vector(coords[i]) for i in tris[hit][0]]
        src = normals[tris[hit][1]]
        for li in f.loop_indices:
            w = np.clip(poly_3d_calc(corners, me.vertices[me.loops[li].vertex_index].co), 0, 1)
            n = (np.asarray(w)[:, None] * src).sum(0)
            out[li] = n / max(np.linalg.norm(n), 1e-8)
    me.normals_split_custom_set(out.tolist())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
    with open(a.config, "rb") as fh:
        parts = tomllib.load(fh)["parti"]
    body = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
    me = body.data
    normals = corner_normals(me)
    coords = [v.co[:] for v in me.vertices]
    tris = [(tuple(f.vertices), list(f.loop_indices)) for f in me.polygons]
    tree = BVHTree.FromPolygons(coords, [t[0] for t in tris])
    slots = set()
    pieces = []
    for part in parts:
        mat = break_material(part.get("tinta", "corno"))
        if mat.name not in me.materials:
            me.materials.append(mat)
        slot = me.materials.find(mat.name)
        slots.add(slot)
        bm, off = welded(me), welded(me)
        mine = off.faces.layers.int.new("parte")
        for sx in (1, -1) if part.get("specchio") else (1,):
            flip = Vector((sx, 1, 1))
            point, normal, seed = (Vector(part[k]) * flip for k in ("punto", "verso", "seme"))
            box = [list(part["scatola"][0]), list(part["scatola"][1])]
            if sx < 0:
                box[0][0], box[1][0] = -box[1][0], -box[0][0]
            normal.normalize()
            for target, keep in ((bm, False), (off, True)):
                piece = cut(target, point, normal, box, seed)
                edge = {e for f in piece for e in f.edges if any(g not in piece for g in e.link_faces)}
                for e in target.edges:
                    e.tag = e in edge
                if keep:  # la parte si accumula in un livello, il resto si toglie alla fine
                    for f in piece:
                        f[mine] = 1
                    bmesh.ops.split_edges(target, edges=list(edge))
                else:
                    bmesh.ops.delete(target, geom=list(piece), context="FACES")
                    for e in target.edges:
                        e.tag = e.tag and e.is_boundary
                    print("MONCONE", part["nome"], sx, cap(target, normal, slot, part.get("rilievo", 0.55)), "facce")
        # tiene solo le parti staccate e ne chiude la base
        bmesh.ops.delete(off, geom=[f for f in off.faces if not f[mine]], context="FACES")
        for e in off.edges:
            e.tag = e.is_boundary
        for sx in (1, -1) if part.get("specchio") else (1,):
            normal = (Vector(part["verso"]) * Vector((sx, 1, 1))).normalized()
            for e in off.edges:
                e.tag = e.is_boundary and (sx * e.verts[0].co.x > 0 or not part.get("specchio"))
            # la base della parte e' concava: segue il rilievo del moncone
            cap(off, -normal, slot, -0.2)
        new = bpy.data.objects.new(part["nome"], me.copy())
        new.data.name = part["nome"]
        off.faces.layers.int.remove(mine)
        off.to_mesh(new.data)
        bpy.context.collection.objects.link(new)
        new.matrix_world = body.matrix_world.copy()
        new.parent = body.parent
        for g in body.vertex_groups:
            new.vertex_groups.new(name=g.name)
        for mod in body.modifiers:
            new.modifiers.new(mod.name, mod.type).object = mod.object
        bm.to_mesh(me)
        bm.free()
        off.free()
        pieces.append(new)
    for ob in (body, *pieces):
        restore_normals(ob, tree, tris, coords, normals, slots)
        for i in reversed(range(len(ob.data.materials))):  # materiali che la mesh non usa
            if not any(f.material_index == i for f in ob.data.polygons):
                ob.data.materials.pop(index=i)
        print("PARTE", ob.name, len(ob.data.polygons), "tris", [round(x, 2) for x in ob.dimensions])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out))


if __name__ == "__main__":
    main()
