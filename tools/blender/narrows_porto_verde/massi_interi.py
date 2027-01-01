"""Massi della riva, interi anche di sotto: rifà masso_a e aggiunge tre forme nuove (massi_riva.glb).

    python3 massi_interi.py CARTELLA_SCANSIONI

Il masso_a veniva dall'angolo di marea, dove le facce sepolte erano state tolte: da sotto, su un'altra sabbia, era cavo. Qui riparte
dalla scansione chiusa, nella stessa posa e con le stesse UV, così chi lo usava non si sposta. Le forme nuove:
masso_d un blocco squadrato, masso_e un masso spaccato dal gelo in cinque pezzi, masso_f a lastre come la rupe.
Scansioni di Poly Haven (CC0); i fogli li prepara massi_scansione.py.
"""
import math
import sys
from pathlib import Path

import bpy  # prima di bmesh, che viene con lui
import bmesh
import numpy as np
from mathutils import Matrix
from scipy.spatial import cKDTree

SCANSIONI = Path(sys.argv[1])
FILE = Path(__file__).resolve().parents[3] / "assets/art/environments/narrows_riva/massi_riva.glb"
LIVELLI = (9000, 2600, 700)
NOMI = {"a": "namaqualand_boulder_04", "d": "namaqualand_boulder_03", "e": "namaqualand_boulder_02", "f": "boulder_01"}
# la posa che masso_a aveva nell'angolo di marea
POSA_A = Matrix.Rotation(math.radians(205), 4, "Z") @ Matrix.Rotation(math.radians(4), 4, "Y") @ Matrix.Diagonal((1.12, 1.0, 1.02, 1))


def punti(me):
    return np.array([v.co for v in me.vertices])


def scansione(nome):
    """La maglia della scansione, saldata e chiusa."""
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SCANSIONI / nome / f"{nome}.gltf"))
    nuovi = [o for o in bpy.data.objects if o not in prima]
    o = next(o for o in nuovi if o.type == "MESH")
    me = o.data.copy()
    me.transform(o.matrix_world)
    for q in nuovi:
        bpy.data.objects.remove(q)
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=0)
    bmesh.ops.triangulate(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    for a in list(me.attributes):
        if a.name.startswith("custom") or a.name == "Color":
            me.attributes.remove(a)
    me.uv_layers[0].name = "UVMap"
    return me


def saldato(me):
    """La maglia con i vertici di nuovo uniti lungo i tagli delle UV: senza, chi la semplifica apre crepe."""
    me = me.copy()
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    b.to_mesh(me)
    b.free()
    return me


def livelli(nome, me, vecchi, primo):
    """Scrive i livelli di un masso, dal primo chiesto in poi."""
    materiale = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    for l, facce in list(enumerate(LIVELLI))[primo:]:
        titolo = f"{nome}_l{l}"
        if titolo in vecchi:
            bpy.data.objects.remove(vecchi[titolo])
        o = bpy.data.objects.new(titolo, me)
        bpy.context.scene.collection.objects.link(o)
        o.modifiers.new("d", "DECIMATE").ratio = facce / len(me.polygons)
        r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
        r.materials.clear()
        r.materials.append(materiale)
        r.polygons.foreach_set("use_smooth", [True] * len(r.polygons))
        r.name = titolo
        o.data = r
        b = bmesh.new()
        b.from_mesh(r)
        print(titolo, len(r.polygons), "bordi aperti", sum(e.is_boundary for e in b.edges), np.ptp(punti(r), 0).round(2))
        b.free()


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(FILE))
    vecchi = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    for m, nome in NOMI.items():
        me = scansione(nome)
        if m == "a":
            me.transform(POSA_A)
            meta = punti(vecchi["masso_a_l0"].data)
            sposta = np.r_[(meta.min(0) + meta.max(0))[:2] / 2 - (punti(me).min(0) + punti(me).max(0))[:2] / 2, meta[:, 2].max() - punti(me)[:, 2].max()]
            for _ in range(40):  # si porta sopra quello di prima
                _, chi = cKDTree(punti(me) + sposta).query(meta)
                sposta = sposta + np.median(meta - (punti(me)[chi] + sposta), 0)
            print("masso_a, scarto da quello di prima (m):", np.linalg.norm(meta - punti(me)[chi] - sposta, axis=1).max().round(3))
        else:
            p = punti(me)
            sposta = -np.r_[(p.min(0) + p.max(0))[:2] / 2, p[:, 2].min()]
        me.transform(Matrix.Translation(sposta))
        livelli(f"masso_{m}", me, vecchi, 0)
    for m in "bc":  # i livelli lontani erano crepati lungo le UV
        livelli(f"masso_{m}", saldato(vecchi[f"masso_{m}_l0"].data), vecchi, 1)
    bpy.ops.export_scene.gltf(filepath=str(FILE), export_format="GLB", export_yup=True, export_materials="EXPORT", export_image_format="NONE",
                              export_vertex_color="ACTIVE", export_tangents=False)


if __name__ == "__main__":
    main()
