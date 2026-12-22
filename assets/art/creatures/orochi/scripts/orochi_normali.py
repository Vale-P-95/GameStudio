"""Orochi: le teste stese sulla curva sono speculari, quindi le facce vanno girate verso l'esterno; tolte anche le normali personalizzate non piu' valide.
La ruvidita' della testa sale al livello del corpo (la base la dava quasi lucida). Uso: blender -b orochi.blend --python orochi_normali.py -- T_OrochiTesta_R.png"""
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
for o in bpy.data.objects:
    if o.type == "MESH" and ("_Testa_" in o.name or "_Collo_" in o.name):
        me = o.data; n = len(me.polygons); c = np.empty(n * 3); no = np.empty(n * 3); a = np.empty(n); me.polygons.foreach_get("center", c); me.polygons.foreach_get("normal", no); me.polygons.foreach_get("area", a); c = c.reshape(-1, 3); no = no.reshape(-1, 3)
        vol = (np.einsum("ij,ij->i", c - c.mean(0), no) * a).sum()                                # volume con segno: negativo = facce verso l'interno
        if vol < 0: me.flip_normals()
        if me.has_custom_normals:
            with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.mesh.customdata_custom_splitnormals_clear()
        me.polygons.foreach_set("use_smooth", np.ones(n, bool)); me.update(); print("FACCE", o.name, round(vol, 1), "girate" if vol < 0 else "gia' fuori")
im = bpy.data.images["T_OrochiTesta_R.png"]; px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px); q = px.reshape(-1, 4); v = q[:, 0]; print("RUVIDITA", np.median(v[v > .02]))
if np.median(v[v > .02]) < .3: q[:, :3] = np.where(v > .02, np.clip(.42 + (v - np.median(v[v > .02])) * .5, .34, .75), v)[:, None]; im.pixels.foreach_set(px); im.update(); im.filepath_raw = im.filepath; im.save()
bpy.ops.wm.save_mainfile()
