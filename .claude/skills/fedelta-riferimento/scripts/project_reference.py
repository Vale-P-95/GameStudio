"""Proietta le viste del concept Higgsfield sulla texture di una creatura, per riportare i colori del riferimento.

Uso (Blender 5.3, headless o dal Blender MCP):
    blender -b creatura.blend -P project_reference.py -- --object Bonnacon --views cartella_viste \
        --out textures/T_Bonnacon_BC_proj.png [--res 4096] [--mix 1.0] [--power 3] [--apply] [--save]

`cartella_viste` è l'uscita di split_views.py: views.json e <vista>_rgba.png con front, back, left, right
(three_quarter viene ignorata: la sua prospettiva non è nota). Convenzione della pipeline: la creatura guarda -Y, su +Z;
left è il fianco sinistro della creatura (+X), visto da una camera a +X.

Per ogni vista ortografica lo script:
  1. calcola un UV di proiezione dalla bounding box della mesh nella vista, con lo stesso margine usato da split_views;
  2. segna cosa vede quella vista: per texel con un bake d'ombra da un sole nella sua direzione (default), o per
     vertice con un ray cast (`--vis vertex`), così sotto braccia, ciocche e code non prende colore;
  3. pesa la vista con visibilità x alfa della sagoma x (normale . direzione)^power.
Le viste si mescolano normalizzando i pesi; dove nessuna vista copre la superficie resta la base color esistente.
Il risultato viene cotto (Cycles, bake EMIT) sulla UV della creatura, con una mappa di copertura accanto
(<out>_coverage.png: bianco = colore dal concept, nero = base color originale), utile per i ritocchi in ArmorPaint o Krita.

Stampa osservazioni (copertura media, viste usate), non verdetti. Il confronto finale con il concept si fa con
color_check.py e con i primi piani dello standard.
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

UP = Vector((0.0, 0.0, 1.0))
# direzione in cui guarda la camera della vista (la creatura guarda -Y)
VIEW_DIRS = {
    "front": Vector((0.0, 1.0, 0.0)),
    "back": Vector((0.0, -1.0, 0.0)),
    "left": Vector((-1.0, 0.0, 0.0)),
    "right": Vector((1.0, 0.0, 0.0)),
}


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(prog="project_reference.py")
    ap.add_argument("--object", required=True)
    ap.add_argument("--views", required=True, help="cartella con views.json e <vista>_rgba.png")
    ap.add_argument("--out", required=True, help="PNG della nuova base color")
    ap.add_argument("--uv", default=None, help="UV di destinazione (default: quella attiva per il render)")
    ap.add_argument("--res", type=int, default=4096)
    ap.add_argument("--mix", type=float, default=1.0, help="quanto concept sopra la base color, 0..1")
    ap.add_argument("--power", type=float, default=3.0, help="nitidezza del passaggio tra viste")
    ap.add_argument("--base", default=None, help="base color di ripiego; default: quella del materiale")
    ap.add_argument("--mirror-side", action="store_true", help="se manca left o right, usa l'altra specchiata")
    ap.add_argument("--samples", type=int, default=4)
    ap.add_argument("--margin-px", type=int, default=16)
    ap.add_argument("--apply", action="store_true", help="mette la nuova texture nel materiale della creatura")
    ap.add_argument("--save", action="store_true", help="salva il .blend dopo --apply")
    ap.add_argument("--keep", action="store_true", help="tiene UV e attributi di proiezione per il debug")
    ap.add_argument("--vis", choices=["texel", "vertex"], default="texel",
                    help="visibilita' per texel (bake d'ombra da un sole nella direzione della vista, default) o per "
                         "vertice (ray cast, piu' grossolana sulle mesh rade)")
    ap.add_argument("--vis-res", type=int, default=2048, help="risoluzione delle mappe di visibilita' per texel")
    ap.add_argument("--elev", type=float, default=0.0,
                    help="elevazione delle camere delle viste in gradi sopra l'orizzonte (tavole riprese dall'alto, es. "
                         "il Cuero a 25): la direzione di proiezione scende di tanto verso il basso")
    ap.add_argument("--az", action="append", default=[], metavar="VISTA=GRADI",
                    help="azimut reale della camera di una vista (0 = front, 90 = left, 180 = back, -90 = right), per le "
                         "tavole i cui fianchi sono in realta' dei 3/4: es. --az left=65 --az right=-65")
    return ap.parse_args(argv)


def find_base_image(obj):
    for slot in obj.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                link = n.inputs["Base Color"].links
                if link and link[0].from_node.type == 'TEX_IMAGE':
                    return link[0].from_node.image, m, link[0].from_node
    return None, None, None


def basis(d):
    r = d.cross(UP).normalized()
    u = r.cross(d).normalized()
    return r, u


def bake_texel_visibility(a, scn, obj, me, views):
    """Per ogni vista cuoce sulla UV di destinazione la luce diretta di un sole che guarda nella direzione della vista
    (bake DIFFUSE, solo diretta, senza colore): e' zero dove la superficie e' girata o coperta da altro, cioe' dove la
    camera della tavola non la vede. Il bake SHADOW non serve: in Blender 5.3 non segna le parti coperte. Piu' fine del ray cast per
    vertice, che su mesh rade sfuma la visibilita' su interi triangoli."""
    hidden = [o for o in scn.objects if o.type == 'LIGHT' and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    world_strength = None
    if scn.world and scn.world.use_nodes and "Background" in scn.world.node_tree.nodes:
        bg = scn.world.node_tree.nodes["Background"].inputs["Strength"]
        world_strength, bg.default_value = bg.default_value, 0.0
    tmp = bpy.data.materials.new("_visibilita_viste")
    tmp.use_nodes = True
    node = tmp.node_tree.nodes.new("ShaderNodeTexImage")
    tmp.node_tree.nodes.active = node
    saved = [s.material for s in obj.material_slots]
    if not obj.material_slots:
        me.materials.append(tmp)
    for s in obj.material_slots:
        s.link = 'DATA'
        s.material = tmp
    scn.render.engine = 'CYCLES'
    scn.cycles.device = 'CPU'
    scn.cycles.samples = max(a.samples, 4)
    scn.render.bake.margin = a.margin_px
    scn.render.bake.use_clear = True
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    obj.hide_set(False); obj.hide_render = False
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    sun_data = bpy.data.lights.new("_sole_vista", 'SUN')
    sun_data.angle = 0.0
    sun_data.energy = 1.0
    sun = bpy.data.objects.new("_sole_vista", sun_data)
    scn.collection.objects.link(sun)
    imgs = {}
    for name, d, _path, _mirrored in views:
        sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        img = bpy.data.images.new(f"_vis_{name}", a.vis_res, a.vis_res, alpha=False, float_buffer=False)
        img.colorspace_settings.name = 'Non-Color'
        node.image = img
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT'})
        px = list(img.pixels)[0::4]
        lit = sum(1 for v in px if v > 0.002) / len(px)
        print(f"{name:6s} texel illuminati dal sole della vista {lit * 100:.1f}% (fondo UV compreso)")
        if lit == 0:
            print(f"ATTENZIONE {name}: nessun texel visibile, la vista NON contribuisce")
        imgs[name] = img
    bpy.data.objects.remove(sun)
    bpy.data.lights.remove(sun_data)
    for s, m in zip(obj.material_slots, saved):
        s.material = m
    if not saved:
        me.materials.clear()
    bpy.data.materials.remove(tmp)
    for o in hidden:
        o.hide_render = False
    if world_strength is not None:
        scn.world.node_tree.nodes["Background"].inputs["Strength"].default_value = world_strength
    return imgs


def main():
    a = parse()
    scn = bpy.context.scene
    obj = bpy.data.objects[a.object]
    me = obj.data
    info = json.load(open(os.path.join(a.views, "views.json"), encoding="utf-8"))
    margin = float(info.get("margin", 0.04))
    available = {v["name"]: os.path.join(a.views, f"{v['name']}_rgba.png") for v in info["views"]}

    dirs = dict(VIEW_DIRS)
    for spec in a.az:                                    # direzione da azimut: camera a (sin az, -cos az), guarda il centro
        n_, g_ = spec.split("="); t_ = math.radians(float(g_))
        dirs[n_] = Vector((-math.sin(t_), math.cos(t_), 0.0))
    if a.elev:                                           # camere alzate: guardano un poco in basso
        ce, se = math.cos(math.radians(a.elev)), math.sin(math.radians(a.elev))
        dirs = {n_: Vector((d_.x * ce, d_.y * ce, -se)).normalized() for n_, d_ in dirs.items()}
    views = []  # (nome, direzione, percorso, specchiata)
    for name, d in dirs.items():
        if name in available:
            views.append((name, d, available[name], False))
    if a.mirror_side:
        if "left" in available and "right" not in available:
            views.append(("right", dirs["right"], available["left"], True))
        if "right" in available and "left" not in available:
            views.append(("left", dirs["left"], available["right"], True))
    ignored = [n for n in available if n not in VIEW_DIRS]
    if not views:
        sys.exit("Nessuna vista ortografica (front, back, left, right) trovata.")
    print("viste usate:", ", ".join(n + (" (specchiata)" if m else "") for n, _, _, m in views),
          "| ignorate:", ", ".join(ignored) or "nessuna")

    mw = obj.matrix_world
    nmat = mw.to_3x3().inverted().transposed()
    wv = [mw @ v.co for v in me.vertices]
    size = max((max(c[i] for c in wv) - min(c[i] for c in wv)) for i in range(3))
    bvh = BVHTree.FromPolygons(wv, [tuple(p.vertices) for p in me.polygons], all_triangles=False)
    eps = size * 0.004

    target_uv = me.uv_layers[a.uv] if a.uv else next((l for l in me.uv_layers if l.active_render), me.uv_layers.active)
    if target_uv is None:
        sys.exit("La mesh non ha UV di destinazione.")
    loop_vi = [0] * len(me.loops)
    me.loops.foreach_get("vertex_index", loop_vi)

    created_uv, created_attr = [], []
    for name, d, path, mirrored in views:
        r, u = basis(d)
        xs = [p.dot(r) for p in wv]
        ys = [p.dot(u) for p in wv]
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        side = max(max(xs) - min(xs), max(ys) - min(ys)) / (1 - 2 * margin)
        uvl = me.uv_layers.new(name=f"proj_{name}")
        created_uv.append(uvl.name)
        flat = []
        for vi in loop_vi:
            x = (xs[vi] - cx) / side
            flat += [(-x if mirrored else x) + 0.5, (ys[vi] - cy) / side + 0.5]
        uvl.data.foreach_set("uv", flat)
        vis = []
        for p in wv:
            hit = bvh.ray_cast(p - d * (size * 2), d, size * 4)
            vis.append(1.0 if hit[0] is not None and (hit[0] - p).length < eps else 0.0)
        at = me.attributes.new(f"vis_{name}", 'FLOAT', 'POINT')
        at.data.foreach_set("value", vis)
        created_attr.append(at.name)
        print(f"{name:6s} vertici visibili {sum(vis) / len(vis) * 100:.1f}%")
        if sum(vis) == 0:
            print(f"ATTENZIONE {name}: nessun vertice visibile da questa direzione, la vista NON contribuisce "
                  "(orientamento della creatura diverso da -Y?)")
    me.uv_layers.active = target_uv

    vis_imgs = bake_texel_visibility(a, scn, obj, me, views) if a.vis == "texel" else {}

    base_img = bpy.data.images.load(a.base) if a.base else find_base_image(obj)[0]
    out_img = bpy.data.images.new(os.path.splitext(os.path.basename(a.out))[0], a.res, a.res, alpha=False)
    cov_img = bpy.data.images.new(out_img.name + "_coverage", a.res, a.res, alpha=False, float_buffer=False)
    cov_img.colorspace_settings.name = 'Non-Color'

    mat = bpy.data.materials.new("_proiezione_concept")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new
    geo = N("ShaderNodeNewGeometry")
    tuv = N("ShaderNodeUVMap"); tuv.uv_map = target_uv.name
    if base_img:
        btex = N("ShaderNodeTexImage"); btex.image = base_img; L(tuv.outputs["UV"], btex.inputs["Vector"])
        base_col = btex.outputs["Color"]
    else:
        rgb = N("ShaderNodeRGB"); rgb.outputs[0].default_value = (0.5, 0.5, 0.5, 1.0)
        base_col = rgb.outputs[0]

    sum_c, sum_w = None, None
    for name, d, path, mirrored in views:
        uvn = N("ShaderNodeUVMap"); uvn.uv_map = f"proj_{name}"
        tex = N("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path, check_existing=True)
        tex.extension = 'CLIP'; tex.interpolation = 'Cubic'
        L(uvn.outputs["UV"], tex.inputs["Vector"])
        dot = N("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'
        L(geo.outputs["Normal"], dot.inputs[0]); dot.inputs[1].default_value = tuple(-d)
        clamp = N("ShaderNodeMath"); clamp.operation = 'MAXIMUM'; clamp.inputs[1].default_value = 0.0
        L(dot.outputs["Value"], clamp.inputs[0])
        pw = N("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = a.power
        L(clamp.outputs[0], pw.inputs[0])
        if name in vis_imgs:
            vt = N("ShaderNodeTexImage"); vt.image = vis_imgs[name]; L(tuv.outputs["UV"], vt.inputs["Vector"])
            gt = N("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.002
            L(vt.outputs["Color"], gt.inputs[0])
            vis_out = gt.outputs[0]
        else:
            att = N("ShaderNodeAttribute"); att.attribute_type = 'GEOMETRY'; att.attribute_name = f"vis_{name}"
            vis_out = att.outputs["Fac"]
        m1 = N("ShaderNodeMath"); m1.operation = 'MULTIPLY'; L(pw.outputs[0], m1.inputs[0]); L(vis_out, m1.inputs[1])
        w = N("ShaderNodeMath"); w.operation = 'MULTIPLY'; L(m1.outputs[0], w.inputs[0]); L(tex.outputs["Alpha"], w.inputs[1])
        wc = N("ShaderNodeVectorMath"); wc.operation = 'SCALE'; L(tex.outputs["Color"], wc.inputs[0]); L(w.outputs[0], wc.inputs["Scale"])
        if sum_c is None:
            sum_c, sum_w = wc.outputs[0], w.outputs[0]
        else:
            ac = N("ShaderNodeVectorMath"); ac.operation = 'ADD'; L(sum_c, ac.inputs[0]); L(wc.outputs[0], ac.inputs[1]); sum_c = ac.outputs[0]
            aw = N("ShaderNodeMath"); aw.operation = 'ADD'; L(sum_w, aw.inputs[0]); L(w.outputs[0], aw.inputs[1]); sum_w = aw.outputs[0]

    safe = N("ShaderNodeMath"); safe.operation = 'MAXIMUM'; safe.inputs[1].default_value = 1e-4; L(sum_w, safe.inputs[0])
    inv = N("ShaderNodeMath"); inv.operation = 'DIVIDE'; inv.inputs[0].default_value = 1.0; L(safe.outputs[0], inv.inputs[1])
    proj = N("ShaderNodeVectorMath"); proj.operation = 'SCALE'; L(sum_c, proj.inputs[0]); L(inv.outputs[0], proj.inputs["Scale"])
    cov = N("ShaderNodeMath"); cov.operation = 'MULTIPLY'; cov.use_clamp = True; cov.inputs[1].default_value = 6.0; L(sum_w, cov.inputs[0])
    fac = N("ShaderNodeMath"); fac.operation = 'MULTIPLY'; fac.use_clamp = True; fac.inputs[1].default_value = a.mix; L(cov.outputs[0], fac.inputs[0])
    mix = N("ShaderNodeMix"); mix.data_type = 'RGBA'
    L(fac.outputs[0], mix.inputs["Factor"]); L(base_col, mix.inputs[6]); L(proj.outputs[0], mix.inputs[7])
    emi = N("ShaderNodeEmission"); emi.inputs["Strength"].default_value = 1.0
    out = N("ShaderNodeOutputMaterial")
    L(mix.outputs[2], emi.inputs["Color"]); L(emi.outputs[0], out.inputs["Surface"])
    target = N("ShaderNodeTexImage"); target.image = out_img
    nt.nodes.active = target

    saved = [s.material for s in obj.material_slots]
    if not obj.material_slots:
        me.materials.append(mat)
    for s in obj.material_slots:
        s.link = 'DATA'
        s.material = mat

    scn.render.engine = 'CYCLES'
    scn.cycles.device = 'CPU'
    scn.cycles.samples = a.samples
    scn.render.bake.margin = a.margin_px
    scn.render.bake.use_clear = True
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    obj.hide_set(False); obj.hide_render = False
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    bpy.ops.object.bake(type='EMIT')
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    out_img.filepath_raw = os.path.abspath(a.out); out_img.file_format = 'PNG'; out_img.save()

    L(cov.outputs[0], emi.inputs["Color"])
    target.image = cov_img
    bpy.ops.object.bake(type='EMIT')
    cov_path = os.path.splitext(os.path.abspath(a.out))[0] + "_coverage.png"
    cov_img.filepath_raw = cov_path; cov_img.file_format = 'PNG'; cov_img.save()
    px = list(cov_img.pixels)[0::4]
    print(f"copertura media del concept sulla texture: {sum(px) / len(px) * 100:.1f}% dei texel (fondo UV compreso)")
    if sum(px) == 0:
        print("NON VALUTATO: la proiezione non ha coperto nessun texel. La texture scritta è solo la base color originale.")

    if saved:
        for s, m in zip(obj.material_slots, saved):
            s.material = m
    else:
        me.materials.clear()
    bpy.data.materials.remove(mat)
    if not a.keep:
        for n in created_uv:
            me.uv_layers.remove(me.uv_layers[n])
        for n in created_attr:
            me.attributes.remove(me.attributes[n])
        me.uv_layers.active = me.uv_layers[target_uv.name] if target_uv.name in me.uv_layers else me.uv_layers[0]

    print("scritta", a.out, "e", cov_path)
    if a.apply:
        _, m, node = find_base_image(obj)
        if node:
            node.image = bpy.data.images.load(os.path.abspath(a.out), check_existing=True)
            print("nuova base color applicata al materiale", m.name)
        else:
            print("nessuna base color a immagine nel materiale: --apply non ha cambiato niente")
        if a.save and bpy.data.filepath:
            bpy.ops.wm.save_mainfile()
            print("salvato", bpy.data.filepath)


if __name__ == "__main__":
    main()
