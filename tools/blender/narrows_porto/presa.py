"""Mano di Wren sulla spada a misura fissa: guida per le tavole della presa e per le pose dello scheletro.

    python presa.py CARTELLA_DI_USCITA [lato_pannello_px]

Misure in centimetri. Riferimento della mano destra: origine nel polso, +x verso le dita, +y verso il
pollice, +z verso il dorso. Le dita si chiudono da sole finché toccano il manico.
Scrive presa-una-mano.png e presa-due-mani.png (griglie 3 x 2) e stampa gli angoli delle articolazioni.
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

# spada, dalla tavola approvata (95 cm in tutto)
MANICO, POMO, GUARDIA, LAMA, RAGGIO = 19.0, 5.0, 4.0, 67.0, 1.45
OBLIQUO = math.radians(22)  # il manico attraversa il palmo in diagonale
# dito: nocca, lunghezze delle falangi, raggi
DITA = {
    "indice": ((9.3, 2.75, 0), (4.6, 2.6, 2.2), (0.95, 0.85, 0.76)),
    "medio": ((9.6, 0.75, 0.1), (5.0, 3.0, 2.3), (0.97, 0.88, 0.78)),
    "anulare": ((9.1, -1.2, 0), (4.7, 2.8, 2.3), (0.92, 0.83, 0.74)),
    "mignolo": ((8.2, -3.0, -0.2), (3.7, 2.1, 2.0), (0.82, 0.72, 0.64)),
}
LIMITI = (92, 112, 72)
POLLICE = ((2.4, 2.4, -1.0), (5.2, 4.0, -3.3), (6.9, 3.3, -6.2), (9.2, 2.1, -7.0))
ASSE = Vector((math.sin(OBLIQUO), math.cos(OBLIQUO), 0))  # verso la guardia
PERNO = Vector((7.9, 2.75, -2.75))  # un punto dell'asse del manico, sotto l'indice


def distanza_asse(a, b):
    """Distanza minima fra il segmento a-b e l'asse del manico."""
    return min(((p := a.lerp(b, i / 24)) - PERNO - ASSE * (p - PERNO).dot(ASSE)).length for i in range(25))


def chiudi(nocca, lunghe, raggi):
    """Piega un dito attorno al manico, una falange alla volta, fino al contatto."""
    punti, angolo, angoli = [Vector(nocca)], 0.0, []
    for lungo, r, limite in zip(lunghe, raggi, LIMITI):
        scelto = limite
        for g in range(0, limite + 1):
            t = math.radians(angolo + g)
            b = punti[-1] + Vector((math.cos(t), 0, -math.sin(t))) * lungo
            if distanza_asse(punti[-1].lerp(b, 0.25), b) <= RAGGIO + r - 0.08:
                scelto = g
                break
        # contatto già a dito dritto: si piega finché la punta torna a toccare
        if scelto == 0:
            scelto = min(range(5, limite + 1), key=lambda g: abs(distanza_asse(punti[-1] + Vector((math.cos(math.radians(angolo + g)), 0, -math.sin(math.radians(angolo + g)))) * lungo, punti[-1] + Vector((math.cos(math.radians(angolo + g)), 0, -math.sin(math.radians(angolo + g)))) * lungo * 0.9) - RAGGIO - r))
        angolo += scelto
        angoli.append(scelto)
        t = math.radians(angolo)
        punti.append(punti[-1] + Vector((math.cos(t), 0, -math.sin(t))) * lungo)
    return punti, angoli


def materiale(nome, colore, lucido=0.6, metallo=0.0):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colore, 1)
    b.inputs["Roughness"].default_value = lucido
    b.inputs["Metallic"].default_value = metallo
    return m


def unisci(oggetti, nome, mat, voxel=None, liscia=0):
    """Fonde più solidi in uno; con voxel li salda in una pelle continua."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in oggetti:
        o.select_set(True)
    bpy.context.view_layer.objects.active = oggetti[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = nome
    if voxel:
        m = o.modifiers.new("salda", "REMESH")
        m.mode, m.voxel_size = "VOXEL", voxel
        s = o.modifiers.new("liscia", "SMOOTH")
        s.factor, s.iterations = 0.5, liscia
    o.data.materials.clear()
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def palla(p, r, scala=(1, 1, 1), ruota=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=24, ring_count=14)
    o = bpy.context.object
    o.scale = scala
    if ruota:
        o.rotation_euler = ruota
    return o


def cono(a, b, ra, rb):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(radius1=ra, radius2=rb, depth=(b - a).length, location=(a + b) / 2, vertices=28)
    o = bpy.context.object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    return o


def tronco(a, b, ra, rb):
    """Cono fra due punti, chiuso da due sfere."""
    return [cono(a, b, ra, rb), palla(a, ra), palla(b, rb)]


def tubo(sezioni, base):
    """Tubo ovale lungo x: sezioni (x, mezza larghezza, mezza altezza) nel riferimento base."""
    n, vert = 32, []
    for x, w, h in sezioni:
        vert += [base @ Vector((x, w * math.cos(2 * math.pi * j / n), h * math.sin(2 * math.pi * j / n))) for j in range(n)]
    facce = [(n * i + j, n * i + (j + 1) % n, n * i + n + (j + 1) % n, n * i + n + j) for i in range(len(sezioni) - 1) for j in range(n)]
    facce += [tuple(range(n)), tuple(range(n * (len(sezioni) - 1), n * len(sezioni)))]
    me = bpy.data.meshes.new("tubo")
    me.from_pydata(vert, [], facce)
    import bmesh
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    o = bpy.data.objects.new("tubo", me)
    bpy.context.collection.objects.link(o)
    return o


def mano(nome, devia, piega, bracciale=False):
    """Mano destra chiusa sul manico. devia: polso verso il mignolo; piega: verso il dorso (gradi)."""
    pelle, unghia = materiale("pelle", (0.6, 0.36, 0.24)), materiale("unghia", (0.86, 0.62, 0.52), 0.35)
    parti, angoli = [], {}
    for dito, (nocca, lunghe, raggi) in DITA.items():
        punti, angoli[dito] = chiudi(nocca, lunghe, raggi)
        pezzi = [q for a, b, ra, rb in zip(punti, punti[1:], raggi, (*raggi[1:], raggi[2] * 0.86)) for q in tronco(a, b, ra, rb)]
        pezzi += tronco(Vector(nocca) - Vector((2.2, 0, 0.1)), nocca, raggi[0] * 0.95, raggi[0] * 1.04)
        parti.append(unisci(pezzi, f"{nome}-{dito}", pelle, 0.11, 5))
        a, b = punti[2], punti[3]
        d = (b - a).normalized()
        fuori = Vector((-d.z, 0, d.x))
        fuori = fuori if fuori.dot(a - PERNO) > 0 else -fuori
        u = palla(b - d * 0.35 + fuori * raggi[2] * 0.66, raggi[2] * 0.72, (1.15, 0.85, 0.42))
        u.rotation_mode = "QUATERNION"
        u.rotation_quaternion = Matrix((d, fuori.cross(d), fuori)).transposed().to_quaternion()
        parti.append(unisci([u], f"{nome}-unghia-{dito}", unghia))
    # palmo, base del pollice, bordo esterno, polso e avambraccio saldati
    corpo = [palla((5.4, 0.1, 0.0), 1, (5.0, 4.2, 1.45)), palla((7.6, 0.0, 0.05), 1, (2.7, 4.3, 1.3)), palla((3.6, 2.2, -1.3), 1, (3.0, 1.9, 1.6), (0, 0.35, 0.35)),
             palla((3.9, -2.4, -0.8), 1, (3.3, 1.5, 1.5)), palla((0.6, 0, 0), 1, (2.4, 2.95, 1.95))]
    r = (1.35, 1.12, 1.02, 0.86)
    for a, b, ra, rb in zip(POLLICE, POLLICE[1:], r, r[1:]):
        corpo += tronco(a, b, ra, rb)
    gomito = Matrix.Rotation(math.radians(devia), 4, "Z") @ Matrix.Rotation(math.radians(piega), 4, "Y") @ Vector((-24, 0, 0))
    base = Matrix.Rotation(math.radians(devia), 4, "Z") @ Matrix.Rotation(math.radians(piega), 4, "Y")
    corpo.append(tubo([(0.6, 2.75, 1.85), (-1.5, 2.8, 1.95), (-4, 2.85, 2.1), (-8, 3.3, 2.6), (-13, 4.0, 3.3), (-18, 4.5, 3.8), (-26, 4.7, 4.1)], base))
    parti.append(unisci(corpo, f"{nome}-palmo", pelle, 0.16, 9))
    d = (Vector(POLLICE[3]) - Vector(POLLICE[2])).normalized()
    fuori = Vector((-0.25, 0.25, -1))
    fuori = (fuori - d * fuori.dot(d)).normalized()
    u = palla(Vector(POLLICE[3]) - d * 0.35 + fuori * 0.62, 0.72, (1.2, 0.92, 0.42))
    u.rotation_mode = "QUATERNION"
    u.rotation_quaternion = Matrix((d, fuori.cross(d), fuori)).transposed().to_quaternion()
    parti.append(unisci([u], f"{nome}-unghia-pollice", unghia))
    if bracciale:
        anello = tubo([(-3.2, 3.15, 2.4), (-8, 3.65, 2.95), (-13, 4.35, 3.65), (-18, 4.8, 4.1)], base)
        parti.append(unisci([anello], f"{nome}-bracciale", materiale("cuoio", (0.13, 0.07, 0.045), 0.7), 0.16, 4))
    return parti, angoli, gomito


def nel_manico(parti, scorri, gira, sinistra=False):
    """Porta la mano nel riferimento della spada: +z verso la punta, 0 sotto la guardia, +x filo davanti alle nocche."""
    z = ASSE
    x = Vector((math.cos(OBLIQUO), -math.sin(OBLIQUO), 0))
    y = z.cross(x)
    m = Matrix((x, y, z)).to_4x4() @ Matrix.Translation(-PERNO)
    if sinistra:
        m = Matrix.Scale(-1, 4, (0, 1, 0)) @ m
    m = Matrix.Translation((0, 0, scorri)) @ Matrix.Rotation(math.radians(gira), 4, "Z") @ m
    for o in parti:
        o.matrix_world = m @ o.matrix_world
    return m


def spada():
    cuoio, bronzo, ferro = materiale("cuoio", (0.13, 0.07, 0.045), 0.7), materiale("bronzo", (0.5, 0.31, 0.12), 0.35, 0.9), materiale("ferro", (0.2, 0.22, 0.25), 0.4, 0.8)
    manico = [cono((0, 0, -MANICO), (0, 0, 0.4), 1.25, 1.5)]
    unisci(manico, "manico", cuoio).scale = (1.08, 0.9, 1)
    for i in range(22):
        bpy.ops.mesh.primitive_torus_add(location=(0, 0, -MANICO + 0.6 + i * 0.84), major_radius=1.27 + 0.011 * i, minor_radius=0.12, rotation=(0.14 * (-1) ** i, 0, 0))
        bpy.context.object.scale = (1.08, 0.9, 1)
        bpy.context.object.data.materials.append(cuoio)
    pomo = [cono((0, 0, -MANICO - 2.6), (0, 0, -MANICO), 2.4, 1.35), cono((0, 0, -MANICO - POMO), (0, 0, -MANICO - 2.6), 1.0, 2.4)]
    unisci(pomo, "pomo", bronzo)
    # guardia: bracci lungo il filo, con le punte appena rivolte alla lama
    v = [(-8.5, 1.1, 3.6), (-8.5, 1.1, 1.6), (0, 1.7, 0), (8.5, 1.1, 1.6), (8.5, 1.1, 3.6), (0, 1.7, GUARDIA)]
    me = bpy.data.meshes.new("guardia")
    me.from_pydata([(x, s * y, z) for s in (1, -1) for x, y, z in v], [], [(0, 1, 2, 5), (5, 2, 3, 4), (11, 8, 7, 6), (10, 9, 8, 11)] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)])
    o = bpy.data.objects.new("guardia", me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(bronzo)
    b = o.modifiers.new("smusso", "BEVEL")
    b.width, b.segments = 0.45, 3
    # lama a foglia: larga 6,5 cm a due terzi
    profilo = [(0, 2.4), (6, 2.4), (9, 1.75), (20, 1.9), (32, 2.6), (45, 3.25), (54, 2.9), (62, 1.5), (LAMA, 0.02)]
    vert = [q for z, w in profilo for q in ((-w, 0, z), (0, 0.42 * min(1, w), z), (w, 0, z), (0, -0.42 * min(1, w), z))]
    facce = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(len(profilo) - 1) for j in range(4)]
    me = bpy.data.meshes.new("lama")
    me.from_pydata([(x, y, z + GUARDIA - 0.6) for x, y, z in vert], [], facce)
    o = bpy.data.objects.new("lama", me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(ferro)


# pannelli: nome, mani [(devia, piega, scorri, gira, sinistra)], camera (da, verso, alto dell'immagine), larghezza inquadrata in cm
DESTRA = -1.9   # indice contro la guardia
SINISTRA = -10.4
UNA = [
    ("dorso", [(12, 6, DESTRA, 0, False)], (0, -1, 0.05), (-3, 0, -4), (0, 0, 1), 46),
    ("palmo", [(12, 6, DESTRA, 0, False)], (0, 1, 0.05), (-3, 0, -4), (0, 0, 1), 46),
    ("nocche", [(12, 6, DESTRA, 0, False)], (1, -0.35, 0.12), (0, 0, -3), (0, 0, 1), 44),
    ("riposo", [(16, 4, DESTRA, 0, False)], (0.1, -1, 0), (-4, 0, -2), None, 48),
    ("guardia", [(4, 12, DESTRA, 0, False)], (-0.2, -1, 0.15), (-5, 0, 2), None, 52),
    ("taglio", [(30, 0, DESTRA, 0, False)], (0, -1, 0), (4, 0, 18), None, 118),
]
DUE = [
    ("destra", [(16, 6, DESTRA, 20, False), (16, 6, SINISTRA, -20, True)], (0.1, -1, 0.1), (-4, 0, -7), (0, 0, 1), 50),
    ("sinistra", [(16, 6, DESTRA, 20, False), (16, 6, SINISTRA, -20, True)], (0.1, 1, 0.1), (-4, 0, -7), (0, 0, 1), 50),
    ("davanti", [(16, 6, DESTRA, 20, False), (16, 6, SINISTRA, -20, True)], (1, -0.12, 0.2), (0, 0, -7), (0, 0, 1), 50),
    ("giocatore", [(16, 6, DESTRA, 20, False), (16, 6, SINISTRA, -20, True)], (-0.75, 0, 0.9), (0, 0, -6), None, 54),
    ("alto", [(0, 10, DESTRA, 20, False), (6, 10, SINISTRA, -20, True)], (0.1, -1, 0.05), (-5, 0, -7), None, 54),
    ("colpo", [(32, 0, DESTRA, 16, False), (30, 0, SINISTRA, -16, True)], (0, -1, 0.1), (2, 0, 14), None, 124),
]
# direzione della lama nell'immagine (gradi, 90 = in alto) per i pannelli senza "alto" fisso
LAMA_A = {"riposo": -62, "guardia": 62, "taglio": 12, "giocatore": 90, "alto": 128, "colpo": -14}


def pannello(nome, mani, da, verso, alto, largo, uscita, px):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    spada()
    for i, (devia, piega, scorri, gira, sin) in enumerate(mani):
        parti, angoli, gomito = mano(f"m{i}", devia, piega, bracciale=sin)
        m = nel_manico(parti, scorri, gira, sin)
        avanti = ((m @ Vector((0, 0, 0))) - (m @ gomito)).normalized()
        print(nome, "sinistra" if sin else "destra", "lama-avambraccio", round(math.degrees(avanti.angle(Vector((0, 0, 1))))), "gradi", angoli if i == 0 and nome == "dorso" else "")
    da, verso = Vector(da).normalized(), Vector(verso)
    c = bpy.data.cameras.new("c")
    c.lens, c.clip_end = 85, 2000
    co = bpy.data.objects.new("c", c)
    sc.collection.objects.link(co)
    sc.camera = co
    dist = largo / (36 / 85)
    if alto is None:  # ruota l'immagine finché la lama punta dove serve
        piano = Vector((0, 0, 1)) - da * da.z
        alto = Matrix.Rotation(math.radians(90 - LAMA_A[nome]), 4, da) @ piano.normalized()
    z = da
    x = Vector(alto).cross(z).normalized()
    y = z.cross(x)
    co.matrix_world = Matrix.Translation(verso + da * dist) @ Matrix((x, y, z)).transposed().to_4x4()
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.42, 0.42, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    for v, forza, lato in ((x * -0.7 + y * 1.0 + z * 0.8, 3.2, 0.25), (x * 1.0 + y * 0.2 + z * 0.6, 1.0, 0.6)):
        s = bpy.data.lights.new("s", "SUN")
        s.energy, s.angle = forza, lato
        so = bpy.data.objects.new("s", s)
        so.rotation_mode = "QUATERNION"
        so.rotation_quaternion = v.to_track_quat("Z", "Y")
        sc.collection.objects.link(so)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 24, True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = px, round(px * 27 / 32)
    sc.render.filepath = f"{uscita}/p-{nome}.png"
    bpy.ops.render.render(write_still=True)


def main(uscita, px=640):
    import numpy as np

    for foglio, pannelli in (("presa-una-mano", UNA), ("presa-due-mani", DUE)):
        for p in pannelli:
            pannello(*p, uscita, px)
        alto = round(px * 27 / 32)
        tela = np.ones((alto * 2, px * 3, 4), np.float32)
        for i, p in enumerate(pannelli):
            im = bpy.data.images.load(f"{uscita}/p-{p[0]}.png")
            a = np.empty(px * alto * 4, np.float32)
            im.pixels.foreach_get(a)
            r, c = 1 - i // 3, i % 3
            tela[r * alto:(r + 1) * alto, c * px:(c + 1) * px] = a.reshape(alto, px, 4)
        out = bpy.data.images.new(foglio, px * 3, alto * 2)
        out.pixels.foreach_set(tela.ravel())
        out.filepath_raw, out.file_format = f"{uscita}/{foglio}.png", "PNG"
        out.save()


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 640)
