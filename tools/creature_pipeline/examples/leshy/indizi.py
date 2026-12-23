"""Gli indizi del giro del leshy: cappotto al rovescio, muschio strappato, erba schiacciata, pane e sale.

Uso: python indizi.py tronco.glb uscita_cartella [cappotto|muschio|erba|pane]
  tronco.glb  cedar_deep_dead_snag.glb: cappotto e muschio si appoggiano alla sua corteccia

Il cappotto e' cucito a pannelli, ruotato al rovescio e lasciato cadere dal ramo con la
simulazione del tessuto; le cuciture e le tasche si vedono perche' e' l'interno che guarda fuori.
Coordinate Blender: il tronco e' nell'origine, il cappotto guarda -Y (in Godot +Z).
"""
import math
import random
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TRONCO, CARTELLA = sys.argv[1:3]
SOLO = sys.argv[3] if len(sys.argv) > 3 else ""
random.seed(7)
RNG = np.random.default_rng(7)
LATO = 1024  # texture del cappotto
TAGLIA = 1.28


def pulisci():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def importa(percorso):
    prima = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=percorso)
    return [o for o in bpy.data.objects if o not in prima]


def oggetto(nome, vertici, facce, uv=None, colori=None):
    maglia = bpy.data.meshes.new(nome)
    maglia.from_pydata([tuple(v) for v in vertici], [], [tuple(f) for f in facce])
    if uv is not None:
        strato = maglia.uv_layers.new(name="UVMap")
        for ciclo in maglia.loops:
            strato.data[ciclo.index].uv = uv[ciclo.vertex_index]
    if colori is not None:
        attr = maglia.color_attributes.new("Color", "BYTE_COLOR", "POINT")
        for i, c in enumerate(colori):
            attr.data[i].color = (*c, 1.0)
    maglia.validate()
    cosa = bpy.data.objects.new(nome, maglia)
    bpy.context.scene.collection.objects.link(cosa)
    return cosa


def materiale(nome, colore=None, normale=None, ruvido=0.9, da_vertici=False):
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    nodi, fili = mat.node_tree.nodes, mat.node_tree.links
    princ = nodi["Principled BSDF"]
    princ.inputs["Roughness"].default_value = ruvido
    princ.inputs["Specular IOR Level"].default_value = 0.25
    if da_vertici:
        attr = nodi.new("ShaderNodeVertexColor")
        attr.layer_name = "Color"
        fili.new(attr.outputs["Color"], princ.inputs["Base Color"])
    if colore is not None:
        img = nodi.new("ShaderNodeTexImage")
        img.image = colore
        fili.new(img.outputs["Color"], princ.inputs["Base Color"])
    if normale is not None:
        img = nodi.new("ShaderNodeTexImage")
        img.image = normale
        img.image.colorspace_settings.name = "Non-Color"
        rilievo = nodi.new("ShaderNodeNormalMap")
        fili.new(img.outputs["Color"], rilievo.inputs["Color"])
        fili.new(rilievo.outputs["Normal"], princ.inputs["Normal"])
    return mat


def immagine(nome, dati):
    alto, largo = dati.shape[:2]
    img = bpy.data.images.new(nome, largo, alto)
    tutto = np.ones((alto, largo, 4), np.float32)
    tutto[..., :3] = np.clip(dati, 0, 1)
    img.pixels.foreach_set(tutto[::-1].ravel())
    img.pack()
    return img


def esporta(nome, oggetti):
    bpy.ops.object.select_all(action="DESELECT")
    for cosa in oggetti:
        cosa.select_set(True)
    bpy.context.view_layer.objects.active = oggetti[0]
    bpy.ops.export_scene.gltf(
        filepath=f"{CARTELLA}/{nome}.glb",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_image_format="JPEG",
        export_image_quality=88,
        export_vertex_color="ACTIVE",
    )
    print(nome, sum(len(o.data.polygons) for o in oggetti), "facce")


# --- cappotto -------------------------------------------------------------------------------


def rumore(lato, celle, seme):
    gen = np.random.default_rng(seme)
    griglia = gen.random((celle + 1, celle + 1))
    griglia[-1], griglia[:, -1] = griglia[0], griglia[:, 0]
    t = np.linspace(0, celle, lato, endpoint=False)
    i = t.astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    righe = griglia[i][:, i] * (1 - f)[None] + griglia[i][:, i + 1] * f[None]
    sotto = griglia[i + 1][:, i] * (1 - f)[None] + griglia[i + 1][:, i + 1] * f[None]
    return righe * (1 - f)[:, None] + sotto * f[:, None]


def tessuto_del_cappotto():
    """Fodera a righe con cuciture ribattute (u<0.75) e panno verde del diritto (u>0.75)."""
    y, x = np.mgrid[0:LATO, 0:LATO] / LATO
    trama = 0.5 + 0.5 * np.sin(x * LATO * math.pi / 2) * np.sin(y * LATO * math.pi / 2)
    macchie = rumore(LATO, 6, 1) * 0.6 + rumore(LATO, 23, 2) * 0.4
    lino = np.array([0.60, 0.36, 0.12])
    riga = np.array([0.22, 0.035, 0.025])
    fodera = np.ones((LATO, LATO, 3)) * lino
    passo = (x * 36) % 1.0
    larga = ((passo > 0.40) & (passo < 0.62)).astype(float)
    fina = ((passo > 0.10) & (passo < 0.15)).astype(float)
    fodera += (riga - lino) * (larga * 0.92 + fina * 0.8)[..., None]
    fodera *= (0.80 + 0.32 * macchie + 0.10 * trama)[..., None]
    alto = trama * 0.25 + macchie * 0.3
    # Cuciture: sul fianco, al centro della schiena, sulle spalle, e l'orlo rivoltato.
    for u0 in (0.0, 0.1875, 0.375, 0.5625, 0.75):
        d = np.abs(x - u0)
        bordo = np.clip(1 - d / 0.011, 0, 1)
        punto = (np.abs(d - 0.0075) < 0.0014) & ((y * 150) % 1.0 < 0.6)
        fodera *= (1 - 0.30 * (np.abs(d - 0.011) < 0.0022))[..., None]
        fodera = np.where(punto[..., None], [0.80, 0.74, 0.60], fodera)
        alto = np.maximum(alto, bordo ** 0.4 * 1.0)
    orlo = y > 0.955
    alto = np.where(orlo, alto + 0.7, alto)
    fodera = np.where(((np.abs(y - 0.957) < 0.0016) & ((x * 170) % 1 < 0.6))[..., None], [0.8, 0.74, 0.6], fodera)
    # Le tasche, viste da dietro: due sacchetti di tela cuciti sulla fodera.
    for u0 in (0.105, 0.645):
        dentro = (np.abs(x - u0) < 0.042) & (np.abs(y - 0.60) < 0.085)
        filo = dentro & ~((np.abs(x - u0) < 0.038) & (np.abs(y - 0.60) < 0.081))
        tela = np.array([0.70, 0.63, 0.47]) * (0.84 + 0.25 * macchie + 0.1 * trama)[..., None]
        fodera = np.where(dentro[..., None], tela, fodera)
        fodera = np.where((filo & (((x + y) * 150) % 1 < 0.55))[..., None], [0.30, 0.19, 0.12], fodera)
        alto = np.where(dentro, alto * 0.5 + 0.8, alto)
    fango = np.clip((y - 0.80) / 0.2 + (macchie - 0.5) * 1.4, 0, 1)
    fodera = fodera * (1 - 0.55 * fango[..., None]) + np.array([0.17, 0.12, 0.075]) * 0.55 * fango[..., None]
    panno = np.array([0.17, 0.24, 0.17]) * (0.72 + 0.4 * macchie + 0.22 * trama)[..., None]
    fuori = x > 0.765
    colore = np.where(fuori[..., None], panno, fodera)
    alto = np.where(fuori, trama * 0.4 + macchie * 0.4, alto)
    gx = np.gradient(alto, axis=1) * 5.0
    gy = np.gradient(alto, axis=0) * 5.0
    n = np.dstack([-gx, gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    # Lineare per Blender: i colori sopra sono gia' lineari, l'immagine e' sRGB.
    srgb = np.where(colore <= 0.0031308, colore * 12.92, 1.055 * np.clip(colore, 1e-6, 1) ** (1 / 2.4) - 0.055)
    return immagine("T_LeshyCappotto", srgb), immagine("T_LeshyCappotto_N", n * 0.5 + 0.5)


def cucito():
    """Vertici, facce, uv del cappotto disteso, aperto davanti (-Y), e i vertici del laccio."""
    vert, facce, uv = [], [], []
    giri, file = 64, 60
    # Corpo: anello aperto davanti. u va dal bordo sinistro al destro, v dal collo all'orlo.
    for r in range(file + 1):
        v = r / file
        z = -v * 1.06
        if v < 0.17:  # spalle: dal collo all'attaccatura della manica
            k = math.sin(v / 0.17 * math.pi / 2)
            largo, fondo = 0.095 + 0.145 * k, 0.075 + 0.05 * k
        else:
            k = (v - 0.17) / 0.83
            largo, fondo = 0.24 + 0.10 * k ** 1.3, 0.125 + 0.085 * k ** 1.3
        for g in range(giri + 1):
            u = g / giri
            a = -math.pi / 2 + 0.10 + u * (2 * math.pi - 0.20)
            vert.append((largo * math.cos(a), fondo * math.sin(a), z - 0.055 * (abs(math.cos(a)) ** 1.5) * min(1, v / 0.1)))
            uv.append((u * 0.75, 1 - v))
    largh = giri + 1
    buchi = {}
    for r in range(file):
        for g in range(giri):
            u, v = (g + 0.5) / giri, (r + 0.5) / file
            lato = None
            for nome, u0 in (("d", 0.25), ("s", 0.75)):
                if ((u - u0) / 0.066) ** 2 + ((v - 0.205) / 0.085) ** 2 < 1:
                    lato = nome
            q = (r * largh + g, r * largh + g + 1, (r + 1) * largh + g + 1, (r + 1) * largh + g)
            if lato:
                buchi.setdefault(lato, []).append(q)
            else:
                facce.append(q)
    # Maniche: dal bordo del buco, un tubo che scende e si stringe.
    for nome, buco in buchi.items():
        segno = 1 if nome == "d" else -1
        spigoli = {}
        for q in buco:
            for a, b in zip(q, q[1:] + q[:1]):
                if (b, a) in spigoli:
                    del spigoli[(b, a)]
                else:
                    spigoli[(a, b)] = 1
        dopo = dict(spigoli.keys())
        anello = [next(iter(dopo))]
        while dopo[anello[-1]] != anello[0]:
            anello.append(dopo[anello[-1]])
        centro = np.mean([vert[i] for i in anello], axis=0)
        prima = anello
        n = len(anello)
        angoli = [math.atan2(vert[i][2] - centro[2], vert[i][1] - centro[1]) for i in anello]
        for s in range(1, 27):
            t = s / 26
            asse = centro + np.array([segno * (0.04 + 0.30 * t), -0.01 * t, -0.50 * t])
            raggio = 0.088 * (1 - t) + 0.066 * t
            giro = []
            for a in angoli:
                su = np.array([segno * 0.50 * math.sin(a), math.cos(a), 0.30 * math.sin(a)])
                m = min(1.0, t * 5)
                base = np.array(vert[anello[len(giro)]])
                punto = asse + su * raggio * np.array([1.6, 1, 1.6])
                giro.append(len(vert))
                vert.append(tuple(base * (1 - m) + punto * m))
                # Oltre 0.90 il risvolto mostra il diritto del panno.
                uv.append((0.02 + 0.33 * (len(giro) / n) if t < 0.88 else 0.80 + 0.15 * len(giro) / n, 0.86 - 0.5 * t))
            for i in range(n):
                facce.append((prima[i], prima[(i + 1) % n], giro[(i + 1) % n], giro[i]))
            prima = giro
    # Taglia larga: si deve leggere da dieci passi, sulla corteccia di un tronco enorme.
    return [tuple(c * TAGLIA for c in v) for v in vert], facce, uv, giri


def cappotto(ramo, verso):
    """Il cappotto appeso per il collo a `ramo` (punto), con le spalle lungo `verso`."""
    vert, facce, uv, giri = cucito()
    v = np.array(vert)
    cosa = oggetto("Cappotto", v, facce, uv)
    cosa.location = ramo
    cosa.rotation_euler.z = math.atan2(verso.y, verso.x)
    laccio = cosa.vertex_groups.new(name="laccio")
    # Il laccio cucito dietro al collo e un poco della spalla tengono tutto il peso.
    for i in range(3 * (giri + 1)):
        u = (i % (giri + 1)) / giri
        if abs(u - 0.5) < 0.05:
            laccio.add([i], 1.0, "REPLACE")
    return cosa


def cade(cosa, ostacoli, passi=130):
    for o in ostacoli:
        m = o.modifiers.new("urto", "COLLISION")
        o.collision.thickness_outer = 0.012
        o.collision.cloth_friction = 4
        del m
    mod = cosa.modifiers.new("stoffa", "CLOTH")
    s = mod.settings
    s.quality = 8
    s.mass = 0.45
    s.tension_stiffness = s.compression_stiffness = 22
    s.shear_stiffness = 9
    s.bending_stiffness = 1.4
    s.air_damping = 2.5
    s.vertex_group_mass = "laccio"
    c = mod.collision_settings
    c.use_collision = c.use_self_collision = True
    c.distance_min = c.self_distance_min = 0.009
    c.collision_quality = 3
    mod.point_cache.frame_end = passi
    scena = bpy.context.scene
    scena.frame_end = passi
    for f in range(1, passi + 1):
        scena.frame_set(f)
    dep = bpy.context.evaluated_depsgraph_get()
    ferma = bpy.data.meshes.new_from_object(cosa.evaluated_get(dep))
    cosa.modifiers.clear()
    cosa.data = ferma


def finito(cosa, spessore, lati):
    """Spessore, bordo e morbidezza; il rovescio del panno e' il diritto verde."""
    cosa.data.flip_normals()
    s = cosa.modifiers.new("spessore", "SOLIDIFY")
    s.thickness = spessore
    s.offset = -1
    s.use_rim = True
    s.material_offset = 1
    s.material_offset_rim = 1
    u = cosa.modifiers.new("liscio", "SUBSURF")
    u.levels = u.render_levels = lati
    for p in cosa.data.polygons:
        p.use_smooth = True


# --- muschio strappato ----------------------------------------------------------------------


def corteccia(tronco):
    maglia = tronco.data
    mondo = tronco.matrix_world
    return BVHTree.FromPolygons([mondo @ v.co for v in maglia.vertices], [tuple(p.vertices) for p in maglia.polygons])


def muschio(albero):
    """Ciuffi bassi attorno a uno strappo ad altezza d'uomo; ciocche che pendono dai bordi."""
    vert, facce, col = [], [], []
    scuro, chiaro = np.array([0.030, 0.052, 0.014]), np.array([0.19, 0.25, 0.060])

    def lama(piede, su, fuori, lungo, largo, piega, tinta):
        tratti = 4 if lungo > 0.08 else 2
        base = len(vert)
        lato = su.cross(fuori).normalized()
        for k in range(tratti + 1):
            t = k / tratti
            c = piede + su * (lungo * t) + fuori * (piega * math.sin(t * math.pi * 0.7) + 0.004)
            w = largo * (1 - t ** 1.7) + 0.0008
            for segno in (-1, 1):
                vert.append(c + lato * w * segno)
                col.append(scuro * (1 - t) * (1 - t) + tinta * (1 - (1 - t) * (1 - t)))
        for k in range(tratti):
            a = base + 2 * k
            facce.append((a, a + 1, a + 3, a + 2))

    def strappo(a, z):
        """Quanto manca al bordo dello strappo (m): sotto zero la corteccia e' nuda."""
        meglio = 9.0
        for ca, cz, alto in ((-0.20, 1.66, 0.40), (0.17, 1.56, 0.33)):
            s = (z - cz) * 0.30
            dentata = 0.03 * math.sin(z * 31 + ca * 9) + 0.02 * math.sin(z * 67)
            meglio = min(meglio, max(abs(a - ca - s) * 0.72 - 0.105 + dentata, abs(z - cz) - alto + 0.05 * math.sin(a * 40)))
        return meglio

    def chiazza(a, z):
        gobbe = math.sin(a * 7 + 1.3) * math.sin(z * 6.1) + 0.6 * math.sin(a * 17 + 2) * math.sin(z * 14 + 1)
        return 1.35 + 0.42 * gobbe - ((a / 0.86) ** 2 + ((z - 1.60) / 0.98) ** 2) * 1.5

    def appoggia(a, z):
        via = Vector((math.sin(a), -math.cos(a), 0))
        return albero.ray_cast(Vector((0, 0, z)) + via * 3, -via, 3)[:2]

    # Cuscinetti: rosette di foglioline fitte, piu' alte al centro, che coprono la corteccia.
    messi = 0
    while messi < 1500:
        a, z = RNG.uniform(-0.95, 0.95), RNG.uniform(0.55, 2.65)
        if strappo(a, z) < 0.012 or chiazza(a, z) < 0.25 * RNG.random():
            continue
        p, n = appoggia(a, z)
        if p is None:
            continue
        messi += 1
        grosso = RNG.uniform(0.022, 0.048) * (1 if chiazza(a, z) > 0.5 else 0.6)
        tinta = scuro + (chiaro - scuro) * (0.30 + 0.70 * RNG.random())
        for _ in range(11):
            verso = Vector(RNG.normal(0, 1, 3))
            verso = (verso - n * verso.dot(n)).normalized()
            inclina = RNG.random()
            su = (n * (1.15 - inclina) + verso * inclina + Vector((0, 0, -0.35))).normalized()
            lama(p + verso * grosso * 0.55 * inclina, su, n, grosso * RNG.uniform(0.7, 1.15), grosso * 0.17, grosso * 0.2, tinta)
    # Barbe che pendono: dal bordo di sotto della chiazza e, strappate, in cima agli strappi.
    barbe = 0
    while barbe < 620:
        a, z = RNG.uniform(-0.9, 0.9), RNG.uniform(0.6, 2.6)
        lungo = RNG.uniform(0.10, 0.34)
        orlo = chiazza(a, z) > 0 and (chiazza(a, z) < 0.35 or 0.0 < strappo(a, z) < 0.03)
        if not orlo or strappo(a, z) < 0.0 or (strappo(a, z - lungo * 0.6) < 0 and RNG.random() < 0.8):
            continue
        p, n = appoggia(a, z)
        if p is None:
            continue
        barbe += 1
        giu = Vector((RNG.normal(0, 0.12), RNG.normal(0, 0.12), -1.0))
        giu = (giu - n * giu.dot(n)).normalized()
        lama(p + n * 0.012, giu, n, lungo, 0.0045, RNG.uniform(0.01, 0.04), scuro + (chiaro - scuro) * (0.4 + 0.6 * RNG.random()))
    # Quel che e' caduto: ciuffi a terra sotto lo strappo.
    for _ in range(420):
        a = RNG.normal(0.05, 0.35)
        via = Vector((math.sin(a), -math.cos(a), 0))
        colpo = albero.ray_cast(via * (0.6 + RNG.random() * 1.6) + Vector((0, 0, 1.0)), Vector((0, 0, -1)), 1.2)
        p = colpo[0] if colpo[0] is not None else via * RNG.uniform(1.5, 2.3)
        su = Vector((RNG.normal(), RNG.normal(), 0.35)).normalized()
        lama(p + Vector((0, 0, 0.01)), su, Vector((0, 0, 1)), RNG.uniform(0.05, 0.16), 0.006, 0.02, scuro + (chiaro - scuro) * RNG.random())
    cosa = oggetto("MuschioStrappato", vert, facce, None, col)
    cosa.data.materials.append(materiale("M_LeshyMuschio", ruvido=0.95, da_vertici=True))
    cosa.data.materials[0].use_backface_culling = False
    return cosa


# --- erba schiacciata -----------------------------------------------------------------------


def erba():
    """Erba alta con dentro la sagoma di un uomo steso: li' ogni filo e' coricato."""
    vert, facce, col = [], [], []
    scuro, vivo, secco = np.array([0.028, 0.055, 0.014]), np.array([0.17, 0.27, 0.055]), np.array([0.42, 0.40, 0.15])

    def dentro(x, y):
        # Testa, busto, braccia lungo il corpo, gambe: un uomo steso di 1,85 m.
        def goccia(cx, cy, rx, ry):
            return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 - 1
        return min(goccia(0, 0.80, 0.15, 0.17), goccia(0, 0.33, 0.27, 0.40), goccia(-0.13, -0.42, 0.115, 0.55),
                   goccia(0.15, -0.44, 0.115, 0.55), goccia(-0.36, 0.22, 0.09, 0.40), goccia(0.38, 0.20, 0.09, 0.40))

    for _ in range(23000):
        r = 1.9 * math.sqrt(RNG.random())
        a = RNG.random() * 2 * math.pi
        x, y = r * math.cos(a), r * math.sin(a)
        d = dentro(x, y)
        steso = d < 0
        if not steso and RNG.random() < (r / 1.9) ** 3:
            continue
        lungo = RNG.uniform(0.20, 0.42) * (1 if steso else 1.15 - 0.45 * (r / 1.9) ** 2)
        via = Vector((x * 0.6 + RNG.normal(0, 0.12), y * 0.35 - 0.25 + RNG.normal(0, 0.12), 0)).normalized()
        if steso:
            piega, alza = 1.0, RNG.uniform(0.012, 0.035)
        else:
            vicino = max(0.0, 1 - d / 0.8)
            piega, alza = 0.25 + 0.45 * vicino * RNG.random(), 1.0
        base = len(vert)
        lato = Vector((-via.y, via.x, 0))
        tinta = vivo + (secco - vivo) * (RNG.random() ** (1.2 if steso else 3.0)) * 0.85
        for k in range(4):
            t = k / 3
            if steso:
                c = Vector((x, y, 0)) + via * lungo * t + Vector((0, 0, alza * math.sin(t * math.pi) + 0.004))
            else:
                c = Vector((x, y, 0)) + via * lungo * piega * t * t + Vector((0, 0, lungo * t * (1 - 0.25 * piega * t)))
            w = 0.0055 * (1 - t ** 2) + 0.0006
            for segno in (-1, 1):
                vert.append(c + lato * w * segno)
                col.append(scuro + (tinta - scuro) * (min(1, 0.45 + t) if steso else t ** 0.7))
        for k in range(3):
            q = base + 2 * k
            facce.append((q, q + 1, q + 3, q + 2))
    cosa = oggetto("ErbaSchiacciata", vert, facce, None, col)
    cosa.data.materials.append(materiale("M_LeshyErba", ruvido=0.85, da_vertici=True))
    return cosa


# --- pane e sale ----------------------------------------------------------------------------


def pane():
    """Mezza pagnotta scura col taglio a croce, il pezzo spezzato, un mucchietto di sale, un panno."""
    pezzi = []
    vert, facce, col = [], [], []

    def cupola(cx, cy, rx, ry, h, giri, file, colore, taglio=False, seme=0):
        base = len(vert)
        gen = np.random.default_rng(seme)
        gobbe = gen.normal(0, 1, (6,))
        for r in range(file + 1):
            fi = r / file * math.pi / 2 * 1.12
            for g in range(giri):
                a = g / giri * 2 * math.pi
                k = 1 + 0.03 * math.sin(3 * a + gobbe[0]) + 0.02 * math.sin(5 * a + gobbe[1])
                x, y, z = math.sin(fi) * math.cos(a) * rx * k, math.sin(fi) * math.sin(a) * ry * k, max(math.cos(fi), -0.12) * h
                c = np.array(colore(x / rx, y / ry, z / h, gen.random()))
                if taglio:
                    d = min(abs(x + 0.10 * y), abs(y - 0.10 * x))
                    solco = max(0, 1 - d / 0.012) if math.hypot(x, y) < rx * 0.78 else 0
                    z -= 0.014 * solco
                    orlo = max(0, 1 - abs(d - 0.017) / 0.009) if math.hypot(x, y) < rx * 0.8 else 0
                    z += 0.006 * orlo
                    c = c * (1 - 0.75 * solco) + np.array([0.62, 0.42, 0.20]) * 0.75 * solco
                vert.append((cx + x, cy + y, 0.012 + z))
                col.append(c)
        for r in range(file):
            for g in range(giri):
                a, b = base + r * giri + g, base + r * giri + (g + 1) % giri
                facce.append((a, a + giri, b + giri, b))

    def crosta(x, y, z, c):
        g = math.sin(x * 5.1 + 2.2 * math.sin(y * 4.3)) + math.sin(y * 6.7 + 1.9 * math.sin(x * 7.9)) + 0.5 * math.sin(x * 23 + y * 19)
        farina = 0.50 * min(1, max(0, g * 0.45)) * min(1, max(0, (z - 0.25) * 3)) * (0.7 + 0.3 * c)
        base = np.array([0.30, 0.125, 0.040]) * (0.65 + 0.6 * z + 0.12 * c)
        return base * (1 - farina) + np.array([0.70, 0.60, 0.44]) * farina

    def mollica(_x, _y, _z, c):
        return np.array([0.68, 0.52, 0.30]) * (0.75 + 0.35 * c)

    cupola(0, 0, 0.125, 0.115, 0.082, 96, 44, crosta, True, 3)
    cupola(0.155, -0.075, 0.048, 0.036, 0.040, 40, 16, mollica, False, 5)
    cupola(0.185, -0.045, 0.032, 0.026, 0.030, 32, 14, crosta, False, 6)
    for _ in range(26):
        cupola(0.14 + RNG.normal(0, 0.07), -0.10 + RNG.normal(0, 0.04), *(RNG.uniform(0.003, 0.007, 3)), 7, 4, mollica, False, int(RNG.integers(1e6)))
    pagnotta = oggetto("Pane", vert, facce, None, col)
    pagnotta.data.materials.append(materiale("M_LeshyPane", ruvido=0.82, da_vertici=True))
    pezzi.append(pagnotta)

    vert2, facce2 = [], []
    for k in range(900):
        # Grani grossi: un mucchietto e una spruzzata attorno.
        largo = 0.030 if k < 640 else 0.062
        r, a = abs(RNG.normal(0, largo)), RNG.random() * 2 * math.pi
        h = max(0, 0.030 * (1 - r / 0.055)) * RNG.random() if k < 640 else 0
        c = Vector((-0.16 + r * math.cos(a), -0.08 + r * math.sin(a) * 0.9, 0.012 + h))
        s = RNG.uniform(0.0016, 0.0034)
        giro = Vector(RNG.normal(0, 1, 3)).normalized()
        q = giro.to_track_quat("Z", "Y")
        base = len(vert2)
        vert2.extend(c + q @ (Vector(v) * s) for v in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)))
        facce2.extend(tuple(base + i for i in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))
    sale = oggetto("Sale", vert2, facce2, None, [np.array([0.86, 0.85, 0.82])] * len(vert2))
    sale.data.materials.append(materiale("M_LeshySale", ruvido=0.35, da_vertici=True))
    pezzi.append(sale)

    vert3, facce3, col3 = [], [], []
    n = 72
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = (i / n - 0.5) * 0.62, (j / n - 0.5) * 0.46
            t = 0.35
            X, Y = x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)
            z = 0.004 + 0.007 * max(0, math.sin(X * 23 + 1.3 * math.sin(Y * 11))) * min(1, math.hypot(x, y) / 0.16)
            bordo = min(i, n - i, j, n - j)
            vert3.append((X, Y, z))
            c = np.array([0.62, 0.55, 0.42]) * (0.86 + 0.14 * ((i + j) % 2))
            if 4 <= bordo <= 5 or bordo == 8:
                c = np.array([0.36, 0.055, 0.045])
            col3.append(c)
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            facce3.append((a, a + n + 1, a + n + 2, a + 1))
    panno = oggetto("Panno", vert3, facce3, None, col3)
    panno.data.materials.append(materiale("M_LeshyPanno", ruvido=0.95, da_vertici=True))
    pezzi.append(panno)
    for p in pezzi:
        for q in p.data.polygons:
            q.use_smooth = p.name != "Sale"
    return pezzi


def principale():
    if SOLO in ("", "cappotto", "muschio"):
        pulisci()
        tronco = [o for o in importa(TRONCO) if o.type == "MESH"][0]
        bpy.ops.object.select_all(action="DESELECT")
        tronco.select_set(True)
        bpy.context.view_layer.objects.active = tronco
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        albero = corteccia(tronco)
    if SOLO in ("", "muschio"):
        esporta("leshy_torn_moss", [muschio(albero)])
    if SOLO in ("", "cappotto"):
        a = math.radians(-12)
        via = Vector((math.sin(a), -math.cos(a), 0))
        p = albero.ray_cast(Vector((0, 0, 2.30)) + via * 3, -via, 3)[0]
        # Un moncone di ramo che esce dalla corteccia e tiene il laccio.
        bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.040, radius2=0.018, depth=0.66)
        ramo = bpy.context.object
        ramo.name = "Ramo"
        dritto = (via + Vector((0.12, 0, 0.42))).normalized()
        ramo.rotation_euler = dritto.to_track_quat("Z", "Y").to_euler()
        ramo.location = p + dritto * 0.20
        bpy.ops.object.modifier_add(type="SUBSURF")
        ramo.modifiers[-1].subdivision_type = "SIMPLE"
        ramo.modifiers[-1].levels = 3
        bpy.ops.object.modifier_apply(modifier=ramo.modifiers[-1].name)
        for v in ramo.data.vertices:
            v.co += Vector(RNG.normal(0, 0.0022, 3)) + Vector((0.012 * math.sin(v.co.z * 9), 0, 0))
        ramo.data.materials.append(materiale("M_LeshyRamo", ruvido=0.95))
        ramo.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.21, 0.16, 0.12, 1)
        appeso = p + dritto * 0.24 + Vector((0, 0, 0.02))
        # Largo abbastanza da nascere fuori dal tronco: la gravita' lo riporta contro la corteccia.
        cosa = cappotto(appeso + via * 0.03, Vector((-via.y, via.x, 0)))
        colore, rilievo = tessuto_del_cappotto()
        cosa.data.materials.append(materiale("M_LeshyCappotto", colore, rilievo, 0.93))
        diritto = materiale("M_LeshyCappottoDiritto", ruvido=0.95)
        diritto.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.055, 0.085, 0.055, 1)
        cosa.data.materials.append(diritto)
        cade(cosa, [tronco])
        finito(cosa, 0.007, 1)
        bpy.ops.wm.save_as_mainfile(filepath=f"{CARTELLA}/cappotto.blend")
        esporta("leshy_coat_inside_out", [cosa, ramo])
    if SOLO in ("", "erba"):
        pulisci()
        esporta("leshy_pressed_grass", [erba()])
    if SOLO in ("", "pane"):
        pulisci()
        esporta("leshy_bread_and_salt", pane())


principale()
