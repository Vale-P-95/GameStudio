"""Calcola in anticipo la luce che rimbalza in una stanza, a strati separati che il gioco pesa da solo.

    python3 cuoci_luce.py casa_pescatori CARTELLA_USCITA [CAMPIONI]

CAMPIONI 0: la maglia è la stessa e la luce resta quella già calcolata

Uno strato per il cielo, uno per il fuoco e uno per ogni posizione del sole (ORE_SOLE). Sole e fiamma diretti restano
al gioco, con le loro ombre: qui c'è solo quello che arriva dopo il primo rimbalzo. Ogni punto della maglia con la sua
normale ha un suo texel, scritto nella seconda UV: niente giunte e niente srotolamento.
Esce NOME.glb con le due UV e NOME_luce.exr.
Unità del gioco: 1 = la radianza di una superficie bianca illuminata dritta da un sole di energia 1.
"""

import importlib
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from scipy.spatial import cKDTree
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
CARTELLA = Path(__file__).resolve().parents[3] / "assets/art/environments/narrows_porto"
SIMILI = {"calce": "interni/intonaco_calce", "assi": "interni/legno_calpestato", "tavole": "legno", "vernice": "legno", "corteccia": "interni/corteccia", "testa": "interni/testa_ceppo", "vimini": "corda"}
LARGA = 1024
ALBA, TRAMONTO, LATITUDINE, INCLINAZIONE = 6.0, 19.0, 66.0, 23.4  # come DayNightCycle e porto_luci.json
ORE_SOLE = (9.8, 10.9, 12.0, 13.0, 14.1, 15.2)


def verso_sole(ora):
    """Direzione verso il sole nelle assi di Blender; lo stesso conto di DayNightCycle.sun_over()."""
    p, s = math.radians(LATITUDINE), math.radians(INCLINAZIONE)
    mezzo = math.acos(max(-1, min(1, -math.tan(p) * math.tan(s))))
    t = ((ora - ALBA) / (TRAMONTO - ALBA) * 2 - 1) * mezzo
    su = math.sin(p) * math.sin(s) + math.cos(p) * math.cos(s) * math.cos(t)
    sud = math.sin(p) * math.cos(s) * math.cos(t) - math.cos(p) * math.sin(s)
    return Vector((-math.cos(s) * math.sin(t), -sud, su)).normalized()


def vesti(m):
    """Colore vero e niente riflessi: per i rimbalzi conta solo quanto e di che colore restituisce ogni cosa."""
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    esce, corpo, tinta = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfDiffuse"), n.new("ShaderNodeVertexColor")
    tinta.layer_name = "Color"
    l.new(corpo.outputs[0], esce.inputs[0])
    nome = m.name.split(".")[0]
    foto = CARTELLA / f"{SIMILI.get(nome, nome)}_colore.webp"
    if not foto.exists():
        l.new(tinta.outputs[0], corpo.inputs["Color"])
        return
    colore, mescola = n.new("ShaderNodeTexImage"), n.new("ShaderNodeMix")
    colore.image = bpy.data.images.load(str(foto), check_existing=True)
    mescola.data_type, mescola.blend_type = "RGBA", "MULTIPLY"
    mescola.inputs[0].default_value = 1.0
    l.new(colore.outputs[0], mescola.inputs[6])
    l.new(tinta.outputs[0], mescola.inputs[7])
    l.new(mescola.outputs[2], corpo.inputs["Color"])


def sonde(oggetti):
    """Una sonda per ogni punto e normale diversi: dove sta, dove guarda, e quale sonda usa ogni angolo di faccia."""
    dove, normali, archi, base, usi = [], [], [], 0, []
    for o in oggetti:
        m = o.data
        nl = len(m.loops)
        v = np.empty(nl, int)
        m.loops.foreach_get("vertex_index", v)
        n = np.empty(nl * 3)
        m.corner_normals.foreach_get("vector", n)
        n = n.reshape(-1, 3)
        p = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get("co", p)
        p = p.reshape(-1, 3)
        faccia, inizio, quanti = np.empty(nl, int), np.empty(len(m.polygons), int), np.empty(len(m.polygons), int)
        m.polygons.foreach_get("loop_start", inizio)
        m.polygons.foreach_get("loop_total", quanti)
        faccia = np.repeat(np.arange(len(quanti)), quanti)
        centro = np.stack([np.bincount(faccia, p[v][:, i]) / quanti for i in range(3)], 1)
        _, primo, usa = np.unique(np.c_[v, np.round(n * 6).astype(int)], axis=0, return_index=True, return_inverse=True)
        usa = usa.reshape(-1)
        k = len(primo)
        conta = np.bincount(usa)
        media = lambda q: np.stack([np.bincount(usa, q[:, i]) / conta for i in range(3)], 1)
        nn = media(n)
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        verso = media(centro[faccia]) - p[v[primo]]
        lungo = np.maximum(np.linalg.norm(verso, axis=1, keepdims=True), 1e-9)
        dove.append(p[v[primo]] + nn * 0.004 + verso / lungo * np.minimum(lungo * 0.35, 0.010))
        normali.append(nn)
        dopo = np.where(np.arange(nl) + 1 == inizio[faccia] + quanti[faccia], inizio[faccia], np.arange(nl) + 1)
        archi.append(np.stack([usa, usa[dopo]], 1) + base)
        usi.append(usa + base)
        base += k
    return np.concatenate(dove), np.concatenate(normali), np.concatenate(archi), usi


def liscia_grana(luce, dove, normali, archi, giri=3):
    """Toglie la grana del calcolo fra vicini che guardano dalla stessa parte, senza passare sopra le ombre."""
    a, b = archi.T
    ok = (a != b) & ((normali[a] * normali[b]).sum(1) > 0.92) & (np.linalg.norm(dove[a] - dove[b], axis=1) < 0.16)
    a, b = np.r_[a[ok], b[ok]], np.r_[b[ok], a[ok]]
    for _ in range(giri):
        y = luce.mean(1) + 1e-5
        peso = np.exp(-(np.log(y[a] / y[b]) / 0.35) ** 2)
        somma = np.bincount(a, peso, len(luce)) + 1.0
        luce = np.stack([(np.bincount(a, peso * luce[b, i], len(luce)) + luce[:, i]) / somma for i in range(3)], 1)
    return luce


def spiana(luce, dove, normali, raggio=0.16, vicini=20):
    """Sui muri larghi la grana resta a macchie grandi come la maglia: media fra vicini anche di pezzi
    diversi, pesata su distanza, verso e differenza, così un'ombra vera resta un'ombra."""
    lontano, chi = cKDTree(dove).query(dove, vicini, distance_upper_bound=raggio, workers=-1)
    c_e = np.isfinite(lontano)
    chi = np.where(c_e, chi, 0)
    y = np.log(luce.mean(1) + 1.5e-3)
    peso = c_e * np.exp(-(lontano.clip(0, 9) / (raggio * 0.6)) ** 2) * np.exp(-((y[chi] - y[:, None]) / 0.8) ** 2)
    peso *= np.clip((normali[chi] * normali[:, None]).sum(2) * 5 - 4, 0, 1)
    peso[:, 0] = np.maximum(peso[:, 0], 1e-3)
    return (luce[chi] * peso[..., None]).sum(1) / peso.sum(1, keepdims=True)


def libere(dove, luci, dentro, vani, bordo=0.012):
    """Quali sonde vedono la stanza. Le teste delle assi entrano nei muri per non lasciare fessure: là fuori
    una sonda prende il cielo intero, e la sua luce colerebbe negli angoli della stanza."""
    a = np.array(dentro[0]) - bordo
    b = np.array(dentro[1]) + bordo
    ok = ((dove > a) & (dove < b)).all(1)
    for x0, x1, z0, z1, filo in vani:
        ok |= (dove[:, 0] > x0 - 0.12) & (dove[:, 0] < x1 + 0.12) & (dove[:, 2] > z0 - 0.12) & (dove[:, 2] < z1 + 0.12) & (dove[:, 1] < dentro[0][1] + 0.05)
    # Dalle aperture non può arrivare più cielo di quanto sono grandi viste da lì: chi ne prende di più è
    # sull'orlo di un muro e guarda fuori (gli spigoli della cappa e le teste delle travi venivano bianchi).
    tetto = np.full(len(dove), 0.06)
    for x0, x1, z0, z1, filo in vani:
        verso = np.array(((x0 + x1) / 2, filo, (z0 + z1) / 2)) - dove
        tetto += 1.8 * (x1 - x0) * (z1 - z0) / math.pi * np.abs(verso[:, 1]) / np.linalg.norm(verso, axis=1).clip(0.3) ** 3
    vicino = np.zeros(len(dove), bool)  # nella luce delle aperture il cielo può essere pieno davvero
    for x0, x1, z0, z1, filo in vani:
        vicino |= (dove[:, 0] > x0 - 0.35) & (dove[:, 0] < x1 + 0.35) & (dove[:, 2] > z0 - 0.35) & (dove[:, 2] < z1 + 0.35) & (dove[:, 1] < dentro[0][1] + 0.8)
    return ok & (luci[0].mean(1) < np.where(vicino, 9, tetto)) & (sum(v.mean(1) for v in luci) > 1e-4)


def allaga(luce, ok, archi, giri=40):
    """Lungo gli spigoli della stessa faccia la luce passa da una sonda libera alla murata che le sta accanto:
    è lei che si vede, sfumata fra i due punti. Restituisce anche quali sonde ha raggiunto."""
    a, b = np.r_[archi[:, 0], archi[:, 1]], np.r_[archi[:, 1], archi[:, 0]]
    ok, luce = ok.copy(), luce.copy()
    for _ in range(giri):
        usa = ok[b] & ~ok[a]
        if not usa.any():
            break
        quante = np.bincount(a[usa], minlength=len(luce))
        nuove = np.flatnonzero(quante)
        luce[nuove] = np.stack([np.bincount(a[usa], luce[b[usa], i], len(luce)) for i in range(3)], 1)[nuove] / quante[nuove, None]
        ok[nuove] = True
    return luce, ok


def riempi(luce, dove, normali, archi, ok, vicini=6):
    """Alle sonde murate dà la luce di quelle accanto, o delle libere più vicine che guardano dalla stessa parte."""
    luce, ok = allaga(luce, ok, archi)
    male = np.flatnonzero(~ok)
    buone = np.flatnonzero(ok)
    lontano, chi = cKDTree(np.c_[dove[buone], normali[buone] * 0.12]).query(np.c_[dove[male], normali[male] * 0.12], vicini, workers=-1)
    peso = 1 / (lontano + 0.01) ** 2
    luce = luce.copy()
    luce[male] = (luce[buone[chi]] * peso[..., None]).sum(1) / peso.sum(1, keepdims=True)
    return luce


def finisci(grezze, dove, normali, archi, dentro, vani, coperte=None):
    """Dalle luci appena calcolate agli strati puliti: via le sonde murate, via la grana."""
    ok = libere(dove, grezze, dentro, vani)
    if coperte is not None:  # dietro altri pezzi: il loro buio colerebbe oltre lo spigolo
        ok &= ~coperte(dove)
    print("sonde murate", int((~ok).sum()), "su", len(ok), flush=True)
    pulite = []
    for v in grezze:
        v = liscia_grana(riempi(v, dove, normali, archi, ok), dove, normali, archi)
        pulite.append(spiana(spiana(v, dove, normali), dove, normali))
    return pulite


def dai_uv(oggetti, usi, righe):
    for o, usa in zip(oggetti, usi):
        uv = o.data.uv_layers.new(name="Luce")
        uv.data.foreach_set("uv", np.stack([(usa % LARGA + 0.5) / LARGA, 1 - (usa // LARGA + 0.5) / righe], 1).ravel())
        o.data.uv_layers.active_index = 0


def trapianta(prima, versi, dove, normali, lontano=0.05, quante=0.05):
    """Per ogni sonda la vecchia più vicina che guarda dalla stessa parte: ritoccare un oggetto piccolo non chiede
    una cottura nuova. Se è cambiata più di una sonda su venti, o una è lontana da tutte, va ricotto."""
    passo, chi = cKDTree(np.c_[prima, versi * 0.02]).query(np.c_[dove, normali * 0.02], workers=-1)
    nuove = passo > 1e-3
    print("sonde trapiantate", int(nuove.sum()), "la più lontana", passo.max().round(3), flush=True)
    assert nuove.mean() < quante and passo.max() < lontano, "la maglia è cambiata: va ricotta"
    return chi


def cuoci(oggetti, vani, dentro, fuoco, uscita, campioni=256, coperte=None):
    s = bpy.context.scene
    for m in bpy.data.materials:
        vesti(m)
    dove, normali, archi, usi = sonde(oggetti)
    n = len(dove)
    righe = math.ceil(n / LARGA)
    print("sonde", n, "righe", righe, flush=True)
    dai_uv(oggetti, usi, righe)
    if not campioni:  # luce già calcolata: si rifanno le UV e la pulizia
        prima = np.load(uscita.with_suffix(".npz"))
        chi = trapianta(prima["dove"], prima["normali"], dove, normali)
        salva([v.astype(float)[chi] for v in prima["strati"]], dove, normali, archi, dentro, vani, uscita, coperte)
        return

    # quadretti minuscoli, uno per texel, che nessuno vede
    t = np.cross(normali, np.where(np.abs(normali[:, 2:]) > 0.9, (1.0, 0, 0), (0, 0, 1.0)))
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    b = np.cross(normali, t)
    r = 0.0008
    q = np.stack([dove - t * r - b * r, dove + t * r - b * r, dove + t * r + b * r, dove - t * r + b * r], 1)
    m = bpy.data.meshes.new("sonde")
    m.vertices.add(n * 4)
    m.vertices.foreach_set("co", q.astype("f4").ravel())
    m.loops.add(n * 4)
    m.loops.foreach_set("vertex_index", np.arange(n * 4, dtype="i4"))
    m.polygons.add(n)
    m.polygons.foreach_set("loop_start", np.arange(0, n * 4, 4, dtype="i4"))
    m.update(calc_edges=True)
    i = np.arange(n)
    x, y = i % LARGA, i // LARGA
    e = 0.0
    uv = np.stack([np.stack([x + e, y + e], 1), np.stack([x + 1 - e, y + e], 1), np.stack([x + 1 - e, y + 1 - e], 1), np.stack([x + e, y + 1 - e], 1)], 1) / (LARGA, righe)
    m.uv_layers.new(name="u").data.foreach_set("uv", uv.astype("f4").ravel())
    foglio = bpy.data.images.new("foglio", LARGA, righe, float_buffer=True, is_data=True)
    bianco = bpy.data.materials.new("sonda")
    bianco.use_nodes = True
    nodo = bianco.node_tree.nodes.new("ShaderNodeTexImage")
    nodo.image = foglio
    bianco.node_tree.nodes.active = nodo
    m.materials.append(bianco)
    o = bpy.data.objects.new("sonde", m)
    s.collection.objects.link(o)
    for a in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
        setattr(o, a, False)

    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", campioni
    s.cycles.max_bounces = s.cycles.diffuse_bounces = 7
    s.cycles.sample_clamp_indirect = 0
    s.cycles.use_denoising = False
    s.render.bake.target = "IMAGE_TEXTURES"
    s.render.bake.margin = 0
    s.render.bake.use_pass_color = False
    s.world = bpy.data.worlds.new("cielo")
    s.world.use_nodes = True
    cielo = s.world.node_tree.nodes["Background"]
    for x0, x1, z0, z1, filo in vani:  # portali: il cielo si cerca dove può entrare
        l = bpy.data.lights.new("portale", "AREA")
        l.shape, l.size, l.size_y, l.cycles.is_portal = "RECTANGLE", x1 - x0, z1 - z0, True
        p = bpy.data.objects.new("portale", l)
        p.location, p.rotation_euler = ((x0 + x1) / 2, filo, (z0 + z1) / 2), (math.radians(90), 0, math.radians(180))
        s.collection.objects.link(p)
    lume = bpy.data.objects.new("lume", bpy.data.lights.new("lume", "POINT"))
    lume.location, lume.data.shadow_soft_size = fuoco, 0.08
    sole = bpy.data.objects.new("sole", bpy.data.lights.new("sole", "SUN"))
    sole.data.angle = 0.0093
    s.collection.objects.link(lume)
    s.collection.objects.link(sole)

    def strato(nome, cielo_, lume_, sole_, diretta):
        cielo.inputs[0].default_value, cielo.inputs[1].default_value = (1, 1, 1, 1), cielo_
        lume.data.energy, sole.data.energy = lume_, sole_
        lume.hide_render, sole.hide_render = not lume_, not sole_
        s.render.bake.use_pass_direct, s.render.bake.use_pass_indirect = diretta, True
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type="DIFFUSE")
        v = np.empty(LARGA * righe * 4, "f4")
        foglio.pixels.foreach_get(v)
        v = v.reshape(-1, 4)[:n, :3].astype(float)
        print(nome, "media", v.mean(0).round(4), "massimo", v.max().round(2), flush=True)
        return v

    strati = [strato("cielo", 1.0, 0, 0, True), strato("fuoco", 0, 4 * math.pi ** 2, 0, False)]
    for ora in ORE_SOLE:
        sole.rotation_euler = (-verso_sole(ora)).to_track_quat("-Z", "Y").to_euler()
        strati.append(strato(f"sole {ora}", 0, 0, math.pi, False))
    np.savez(uscita.with_suffix(".npz"), strati=np.array(strati, "f4"), dove=dove, normali=normali, archi=archi)
    salva(strati, dove, normali, archi, dentro, vani, uscita, coperte)


def salva(grezze, dove, normali, archi, dentro, vani, uscita, coperte=None):
    righe = math.ceil(len(dove) / LARGA)
    vuote = np.zeros((LARGA * righe - len(dove), 3))
    fila = [np.concatenate([v, vuote]).reshape(righe, LARGA, 3) for v in finisci(grezze, dove, normali, archi, dentro, vani, coperte)]
    scrivi(np.concatenate(fila).astype("f4"), uscita)


def scrivi(fila, uscita):
    """Gli strati uno sotto l'altro in un EXR: Godot lo importa come Texture2DArray, una fetta per strato."""
    alto, largo = fila.shape[:2]
    foglio = bpy.data.images.new("strati", largo, alto, float_buffer=True, is_data=True)
    foglio.pixels.foreach_set(np.concatenate([fila[::-1], np.ones((alto, largo, 1), "f4")], 2).astype("f4").ravel())
    s = bpy.context.scene.render.image_settings
    s.file_format, s.color_mode, s.color_depth, s.exr_codec = "OPEN_EXR", "RGB", "16", "ZIP"
    bpy.context.scene.view_settings.view_transform = "Raw"
    foglio.save_render(str(uscita))


if __name__ == "__main__":
    nome, cartella = sys.argv[1], Path(sys.argv[2])
    stanza = importlib.import_module(nome)
    oggetti = stanza.costruisci()
    fuori = stanza.fuori()
    cuoci(oggetti, stanza.VANI, stanza.DENTRO, stanza.LUME, cartella / f"{nome}_luce.exr", int(sys.argv[3]) if len(sys.argv) > 3 else 256,
          getattr(stanza, "coperte", None))
    bpy.ops.object.select_all(action="DESELECT")
    for o in oggetti:
        o.select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(cartella / f"{nome}.blend"))
    bpy.ops.export_scene.gltf(filepath=str(cartella / f"{nome}.glb"), export_format="GLB", export_yup=True, use_selection=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_tangents=False, export_materials="EXPORT")
