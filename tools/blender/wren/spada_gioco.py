"""Versione di gioco della spada di Wren e del fodero: mesh leggere, UV, mappe 4K e due GLB.

    python tools/blender/wren/spada_gioco.py CARTELLA_DI_USCITA [lato_mappe]

Le mesh leggere nascono dalle stesse funzioni di spada.py, con meno sezioni. Le UV sono strisce srotolate
lungo ogni pezzo e impilate a scaffali: non si sovrappongono per costruzione. Colore, normali, occlusione,
ruvidita' e metallo si cuociono pezzo per pezzo dalla versione alta (T_Wren*_BC, _N, _ORM: R ombra, G ruvido, B metallo).
Assi nel GLB come wpn_hero_sword.glb: lama verso +Y, guardia su X. Origine della spada al centro della mano
che sta sotto la guardia; origine del fodero al centro della bocca, con i nodi SwordSocket e RingSocket_0/1.
"""
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spada as S  # noqa: E402

PRESA = .050        # la mano sta 5 cm sotto la guardia
MARGINE = 12        # pixel di bordo dipinti attorno a ogni isola, su 4096


def strisce(o, n, bande, tagli=(), tappi=(), vivi=False, densita=1.0):
    """UV di un tubo a sezioni di n punti. bande: colonne (da, a) che fanno un'isola; tagli: sezioni dove
    l'isola si divide; tappi: quali tappi tenere (0 inizio, 1 fine). Rende le isole come liste di (loop, u, v)."""
    me = o.data
    co = np.empty(len(me.vertices) * 3, "f")
    me.vertices.foreach_get("co", co)
    p = co.reshape(-1, n, 3)
    r = len(p)
    giro = np.concatenate([p, p[:, :1]], 1)
    arco = np.concatenate([np.zeros((r, 1)), np.cumsum(np.linalg.norm(np.diff(giro, axis=1), axis=2), 1)], 1)
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=2).mean(1))]
    limiti = [0, *tagli, r - 1]
    isole, via, spigoli = {}, [], set()
    for f in me.polygons:
        i, j = divmod(f.index, n)
        if i >= r - 1:
            quale = f.index - (r - 1) * n
            if quale not in tappi:
                via.append(f.index)
                continue
            a = p[0 if quale == 0 else -1]
            c, asse = a.mean(0), np.linalg.svd(a - a.mean(0))[2]
            for li in f.loop_indices:
                d = co.reshape(-1, 3)[me.loops[li].vertex_index] - c
                isole.setdefault(("tappo", quale), []).append((li, d @ asse[0], d @ asse[1]))
            spigoli |= {tuple(sorted(e)) for e in f.edge_keys}
            continue
        b = next(k for k, (da, a) in enumerate(bande) if da <= j < a)
        t = max(k for k in range(len(limiti) - 1) if limiti[k] <= i)
        meta = (bande[b][0] + bande[b][1]) / 2
        for li in f.loop_indices:
            vi, vj = divmod(me.loops[li].vertex_index, n)
            if j == n - 1 and vj == 0:
                vj = n
            centro = (arco[vi][int(np.floor(meta))] + arco[vi][int(np.ceil(meta))]) / 2
            isole.setdefault((b, t), []).append((li, arco[vi][vj] - centro, lungo[vi]))
    if vivi:
        for da, _ in bande:
            spigoli |= {tuple(sorted((i * n + da % n, (i + 1) * n + da % n))) for i in range(r - 1)}
    if spigoli:
        sh = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
        for e in me.edges:
            if tuple(sorted(e.vertices)) in spigoli:
                sh.data[e.index].value = True
    return [(o, np.array(v), densita) for v in isole.values()], via


def impila(isole, lato):
    """Mette le isole a scaffali nella scala piu' grande che ci sta. Rende pixel per centimetro."""
    bordo = (2 * MARGINE + 4) / 4096
    pezzi = []
    for o, d, dens in isole:
        uv = d[:, 1:] * dens
        uv = uv - uv.min(0)
        if uv[:, 0].max() > uv[:, 1].max():
            uv = np.c_[uv[:, 1].max() - uv[:, 1], uv[:, 0]]   # un quarto di giro, senza specchiare
        pezzi.append([o, d[:, 0].astype(int), uv, uv.max(0)])
    pezzi.sort(key=lambda q: -q[3][1])

    def prova(s):
        x = y = bordo / 2
        alto, posti = 0, []
        for *_, m in pezzi:
            w, h = m * s + bordo
            if x + w > 1:
                x, y, alto = bordo / 2, y + alto, 0
            if y + h > 1 or w > 1:
                return None
            posti.append((x + bordo / 2, y + bordo / 2))
            x, alto = x + w, max(alto, h)
        return posti
    a, b = .1, 20
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if prova(m) else (a, m)
    area = 0
    for (o, li, uv, m), posto in zip(pezzi, prova(a)):
        strato = o.data.uv_layers.get("UVMap") or o.data.uv_layers.new(name="UVMap")
        fin = uv * a + np.array(posto)
        for k, q in zip(li, fin):
            strato.uv[int(k)].vector = q
        area += np.prod(m * a)
    print("UV: pixel per cm", round(a * lato / 100, 1), "riquadri occupati", round(float(area), 2))
    return a * lato / 100


def prepara(o, via, salda=False):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in via], context="FACES")
    if salda:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY")
    bm.to_mesh(o.data)
    bm.free()
    for a in ("filo", "bordo"):
        o.data.attributes.remove(o.data.attributes[a])
    pesa(o)


def pesa(o):
    """Normali pesate sull'area: le facce grandi restano piane e la mappa ha meno da correggere."""
    o.modifiers.new("n", "WEIGHTED_NORMAL").keep_sharp = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    o.modifiers.clear()
    o.data = me


def corda_leggera(nome, k, tipo):
    """Nastro aperto di tre facce: sotto non serve."""
    an = S.cordino(nome, k, tipo, None, False)
    v, f = S.tubo(an, False)
    f = [q for i, q in enumerate(f) if i % 4 != 3]
    o = S.oggetto(nome + "_L", v, f, bpy.data.materials["leggero"])
    # verso delle facce: fuori dal manico
    p = o.data.polygons[1]
    if p.normal.x * p.center.x + p.normal.y * p.center.y < 0:
        o.data.flip_normals()
    n, isole = 4, {}
    co = np.array([q for a in an for q in a]).reshape(-1, 4, 3)
    arco = np.concatenate([np.zeros((len(co), 1)), np.cumsum(np.linalg.norm(np.diff(co, axis=1), axis=2), 1)], 1)
    lungo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(co, axis=0), axis=2).mean(1))]
    for q in o.data.polygons:
        i = q.index // 3
        for li in q.loop_indices:
            vi, vj = divmod(o.data.loops[li].vertex_index, n)
            isole.setdefault(i // 30, []).append((li, arco[vi][vj], lungo[vi]))
    return o, [(o, np.array(v), 1.0) for v in isole.values()]


def leggeri():
    """Mesh di gioco con le UV. Rende i pezzi per nome e i pixel per centimetro."""
    m = bpy.data.materials.new("leggero")
    gruppi = {}
    qs = S.quote_lama(False)
    meta = int(np.argmin(abs(qs - (708 + 1498) / 2)))
    ricette = {
        "spada": [(S.lama, 18, [(0, 8), (8, 9), (9, 17), (17, 18)], (meta,), (1,), True, 1.0), (S.guardia, 16, [(0, 16)], (), (0, 1), False, 1.0),
                  (S.pomo, 16, [(0, 16)], (), (0,), False, 1.0), (S.manico, 20, [(0, 20)], (), (), False, 1.0)],
        "fodero": [(S.corpo_fodero, 36, [(0, 36)], (16,), (), False, 1.0), (S.gola, 28, [(0, 28)], (), (1,), False, .8),
                   (S.bocca, 36, [(0, 36)], (), (1,), False, 1.0), (S.puntale, 28, [(0, 28)], (), (1,), False, 1.0)],
    }
    for k in (0, 1):
        ricette["fodero"] += [(lambda mm, ff, k=k: S.passante(k, mm, ff), 4, [(0, 1), (1, 2), (2, 3), (3, 4)], (), (), True, 1.0),
                              (lambda mm, ff, k=k: S.anello(k, mm, ff), 6, [(0, 6)], (), (), False, .9)]
    dens = {}
    for g, righe in ricette.items():
        pezzi, isole, daf = {}, [], []
        for fun, n, bande, tagli, tappi, vivi, d in righe:
            o = fun(m, False)
            nome = o.name.split(".")[0]
            o.name = nome + "_L"
            i, via = strisce(o, n, bande, tagli, tappi, vivi, d)
            isole += i
            pezzi[nome] = o
            daf.append((o, via, nome.startswith("anello")))
        if g == "spada":
            for nome, k, tipo in S.CORDE:
                o, i = corda_leggera(nome, k, tipo)
                isole += i
                pezzi[nome] = o
                daf.append((o, [], False))
        dens[g] = impila(isole, LATO)
        for o, via, salda in daf:
            prepara(o, via, salda)
        gruppi[g] = pezzi
    return gruppi, dens


# ---------------------------------------------------------------- cottura
DA = {"fodero": ("fodero", "cuciture"), "passante_0": ("passante_0", "cuciture"), "passante_1": ("passante_1", "cuciture")}
SPORGE = {"lama": .0008, "guardia": .0015, "pomo": .0018, "manico": .0016, "fodero": .0022, "gola": .0010, "cordino_0": .0010, "cordino_1": .0010, "passante_0": .0016, "passante_1": .0016}


def emetti(mat, cosa):
    """Collega all'emissione il colore, oppure ruvidita' (G) e metallo (B)."""
    t = mat.node_tree
    b = t.nodes["Principled BSDF"]
    out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    e = t.nodes.get("cuoci") or t.nodes.new("ShaderNodeEmission")
    e.name = "cuoci"

    def porta(nome, verso):
        s = b.inputs[nome]
        if s.is_linked:
            t.links.new(s.links[0].from_socket, verso)
        else:
            v = s.default_value
            verso.default_value = tuple(v) if hasattr(v, "__len__") else (v if verso.type == "VALUE" else (v, v, v, 1))
    if cosa == "colore":
        porta("Base Color", e.inputs[0])
    else:
        c = t.nodes.new("ShaderNodeCombineColor")
        c.inputs[0].default_value = 0
        porta("Roughness", c.inputs[1])
        porta("Metallic", c.inputs[2])
        t.links.new(c.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], out.inputs[0])


def ripristina(mat):
    t = mat.node_tree
    t.links.new(t.nodes["Principled BSDF"].outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])


def cuoci(alti, bassi, nome, cartella):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.use_denoising = False
    if os.environ.get("FILI"):   # per lasciare processori ad altri lavori
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["FILI"])
    if not sc.world:
        sc.world = bpy.data.worlds.new("w")
    sc.world.light_settings.distance = .030
    m = bpy.data.materials["leggero"]
    nodo = m.node_tree.nodes.get("img") or m.node_tree.nodes.new("ShaderNodeTexImage")
    nodo.name = "img"
    m.node_tree.nodes.active = nodo
    mats = {o.data.materials[0] for o in alti.values()}
    fatte = {}
    for passo, tipo, camp in (("BC", "EMIT", 4), ("RM", "EMIT", 2), ("N", "NORMAL", 4), ("AO", "AO", 24)):
        mis = LATO // 2 if passo == "AO" else LATO   # l'ombra e' morbida: basta meta' misura
        img = bpy.data.images.new(f"{nome}_{passo}", mis, mis, float_buffer=True, alpha=True)
        img.generated_color = (0, 0, 0, 0)
        nodo.image = img
        for mm in mats:
            if passo in ("BC", "RM"):
                emetti(mm, "colore" if passo == "BC" else "rm")
            else:
                ripristina(mm)
        sc.cycles.samples = camp
        for n, basso in bassi.items():
            bpy.ops.object.select_all(action="DESELECT")
            for a in DA.get(n, (n,)):
                alti[a].select_set(True)
            basso.hide_render = False
            basso.select_set(True)
            bpy.context.view_layer.objects.active = basso
            sp = SPORGE.get(n, .0009)
            bpy.ops.object.bake(type=tipo, use_selected_to_active=True, cage_extrusion=sp, max_ray_distance=sp * 2.4, margin=MARGINE * mis // 4096, margin_type="EXTEND", use_clear=False)
            basso.hide_render = True
        if mis != LATO:
            img.scale(LATO, LATO)
        a = np.empty(LATO * LATO * 4, "f")
        img.pixels.foreach_get(a)
        fatte[passo] = a.reshape(LATO, LATO, 4)
        bpy.data.images.remove(img)
        print("cotta", nome, passo, flush=True)
    for mm in mats:
        ripristina(mm)
    pieno = fatte["BC"][..., 3] > .5
    orm = fatte["RM"].copy()
    orm[..., 0] = fatte["AO"][..., 0]
    esito = {}
    for suff, dati, vuoto in (("BC", fatte["BC"], None), ("N", fatte["N"], (.5, .5, 1)), ("ORM", orm, None)):
        fondo = vuoto or dati[pieno][:, :3].mean(0)
        dati[..., :3] = np.where(pieno[..., None], dati[..., :3], np.asarray(fondo, "f"))
        dati[..., 3] = 1
        img = bpy.data.images.new(f"T_{nome}_{suff}", LATO, LATO, alpha=False)
        img.colorspace_settings.name = "sRGB" if suff == "BC" else "Non-Color"
        if suff == "BC":   # il colore cotto e' lineare, il file e' sRGB
            c = np.clip(dati[..., :3], 0, 1)
            dati[..., :3] = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
        img.pixels.foreach_set(np.clip(dati, 0, 1).ravel())
        img.filepath_raw, img.file_format = f"{cartella}/T_{nome}_{suff}.png", "PNG"
        img.save()
        esito[suff] = img
        if suff == "ORM":
            g = dati[..., 1][pieno]
            print(nome, "ruvidita' min/1%/media/99%", [round(float(x), 3) for x in (g.min(), np.percentile(g, 1), g.mean(), np.percentile(g, 99))],
                  "ombra media", round(float(dati[..., 0][pieno].mean()), 3), "metallo", round(float(dati[..., 2][pieno].mean()), 3), "area UV usata", round(float(pieno.mean()), 3))
    return esito


def materiale_finale(nome, mappe):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    m.use_backface_culling = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    t = {}
    for s, i in mappe.items():
        t[s] = n.new("ShaderNodeTexImage")
        t[s].image = i
    l.new(t["BC"].outputs[0], b.inputs["Base Color"])
    c = n.new("ShaderNodeSeparateColor")
    l.new(t["ORM"].outputs[0], c.inputs[0])
    l.new(c.outputs[1], b.inputs["Roughness"])
    l.new(c.outputs[2], b.inputs["Metallic"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(t["N"].outputs[0], nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    g = bpy.data.node_groups.get("glTF Material Output") or bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    if not g.interface.items_tree:
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    x = n.new("ShaderNodeGroup")
    x.node_tree = g
    l.new(c.outputs[0], x.inputs["Occlusion"])
    return m


def esporta(bassi, nome, mat, sposta, file, nodi=()):
    bpy.ops.object.select_all(action="DESELECT")
    for o in bassi.values():
        o.hide_render = False
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.data.transform(Matrix.Translation((0, 0, sposta)))
        o.select_set(True)
    primo = next(iter(bassi.values()))
    bpy.context.view_layer.objects.active = primo
    bpy.ops.object.join()
    primo.name = primo.data.name = nome
    for n, p in nodi:
        e = bpy.data.objects.new(n, None)
        e.location, e.empty_display_size, e.parent = p, .03, primo
        bpy.context.scene.collection.objects.link(e)
        e.select_set(True)
    bpy.ops.export_scene.gltf(filepath=file, export_format="GLB", use_selection=True, export_yup=True, export_apply=False, export_tangents=False, export_image_format="AUTO", export_animations=False)
    primo.data.calc_loop_triangles()
    print(nome, "triangoli", len(primo.data.loop_triangles), "MB", round(os.path.getsize(file) / 1e6, 1))
    return primo


def principale(uscita, lato):
    global LATO
    LATO = lato
    os.makedirs(uscita, exist_ok=True)
    spada, fodero = S.costruisci()
    S.controlla(spada)
    bassi, _ = leggeri()
    print("triangoli", {g: {n: len(o.data.polygons) for n, o in p.items()} for g, p in bassi.items()}, {g: sum(len(o.data.polygons) for o in p.values()) for g, p in bassi.items()})
    for p in bassi.values():
        for o in p.values():
            o.hide_render = True
    for o in fodero.values():
        o.hide_render = True
    m1 = materiale_finale("M_WrenSword", cuoci(spada, bassi["spada"], "WrenSword", uscita))
    for o in fodero.values():
        o.hide_render = False
    for o in spada.values():
        o.hide_render = True
    m2 = materiale_finale("M_WrenScabbard", cuoci(fodero, bassi["fodero"], "WrenScabbard", uscita))
    esporta(bassi["spada"], "WrenSword", m1, PRESA, f"{uscita}/wpn_wren_sword.glb")
    anelli = [(f"RingSocket_{k}", (-S.interp(q, S.FODERO, 1) - .0068 - .0142, 0, q * S.FL)) for k, q in enumerate(S.PASSANTI)]
    esporta(bassi["fodero"], "WrenScabbard", m2, -S.F0, f"{uscita}/wpn_wren_scabbard.glb", [("SwordSocket", (0, 0, -S.F0 - PRESA)), *anelli])
    bpy.ops.wm.save_as_mainfile(filepath=f"{uscita}/spada-gioco.blend")


LATO = 4096
if __name__ == "__main__":
    principale(os.path.abspath(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 4096)
