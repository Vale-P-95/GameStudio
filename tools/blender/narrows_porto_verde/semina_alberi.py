"""Dove stanno i tre alberi di prova accanto ai pini del porto, e la terra attorno a ogni piede.

    python3 semina_alberi.py

Scrive in src/levels/narrows_porto/riva/: harbour_trial_trees.tres (i posti), harbour_trial_feet.tres (la forma del terreno
sotto ogni albero, letta da riva_porto.glb, e la terra che copre le radici) e harbour_trial_tufts.tres (erba fra le radici).
Si rilancia ogni volta che un albero si sposta: radici e terra seguono il prato di quel punto e di nessun altro.
Il lato sopravvento di ogni albero guarda il vento del porto (WindField.direction_degrees = 20), con qualche grado di differenza.
"""
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from alberi_porto import SPECIE

VENTO = 20.0
POSTI = (  # specie, x, z, gradi in piu' del vento, misura
    ("gomena", -18.1, -52.9, 0, 1.0),  # nel mezzo del promontorio, accanto al sentiero: 6 m da ogni orlo
    ("gomena", 54.3, -24.3, -14, 0.92),  # terrazza media, 3,5 m dietro l'orlo sopra la spiaggia
    ("leccio", 47.5, -35.5, 25, 1.0),
    ("leccio", 42.0, -61.0, -60, 0.9),  # terrazza alta
    ("corbezzolo", 54.6, -9.8, 10, 1.0),  # terrazza bassa, accanto ai due pini
    ("corbezzolo", 46.5, -23.2, 140, 0.9),
)
RADICE = Path(__file__).resolve().parents[3]
RIVA = RADICE / "src/levels/narrows_porto/riva"
MEZZO, N = 2.6, 43  # la griglia attorno a ogni tronco: mezzo lato in metri, punti per lato


def sfuma(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def prato():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(RADICE / "assets/art/environments/narrows_riva/riva_porto.glb"))
    v, f, c = [], [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("prato_"):
            base = len(v)
            v += [o.matrix_world @ a.co for a in o.data.vertices]
            f += [[base + i for i in p.vertices] for p in o.data.polygons]
            strato = o.data.color_attributes[0]
            colori = np.zeros((len(o.data.vertices), 4))
            if strato.domain == "POINT":
                for i, d in enumerate(strato.data):
                    colori[i] = d.color
            else:
                for i, d in zip((q.vertex_index for q in o.data.loops), strato.data):
                    colori[i] = d.color
            c.append(colori)
    vicini = KDTree(len(v))
    for i, p in enumerate(v):
        vicini.insert(p, i)
    vicini.balance()
    return BVHTree.FromPolygons(v, f), vicini, np.vstack(c)


def onde(x, z, seme):
    r, s = np.random.default_rng(seme), 0
    for k in (2.2, 4.1, 7.5):
        a, b = r.uniform(0, 6.28, 2)
        s = s + np.sin((x * math.cos(a) + z * math.sin(a)) * k + b) / k * 2.2
    return s / 1.5


def piede(k, albero, terreno):
    """Quota del prato, quota della terra colori e parte battuta del prato su una griglia nel verso del mondo, rispetto al piede."""
    _, x0, z0, gradi, m = POSTI[k]
    suolo, vicini, colori = terreno
    passi = np.linspace(-MEZZO, MEZZO, N)
    X, Z = np.meshgrid(passi, passi)
    quota, tinta = np.full(X.shape, np.nan), np.zeros((*X.shape, 4))
    for i in np.ndindex(X.shape):
        p = suolo.ray_cast(Vector((x0 + X[i], -(z0 + Z[i]), 60)), Vector((0, 0, -1)))[0]
        if p:
            quota[i] = p.z
            t = vicini.find_n(p, 4)
            w = np.array([1 / (d + 0.02) for *_, d in t])
            tinta[i] = (colori[[j for _, j, _ in t]] * w[:, None]).sum(0) / w.sum()
    assert not np.isnan(quota).any(), f"{POSTI[k][:3]}: troppo vicino all'orlo del prato"
    y0 = quota[N // 2, N // 2]
    quota -= y0
    r = np.hypot(X, Z)
    storto = onde(X, Z, k)
    dosso = 0.075 * m * (1 - sfuma(r + 0.18 * storto, 0.45, 1.9))
    quota = quota + dosso
    # la terra si ammucchia contro le radici, tanto piu' alta quanto piu' sono grosse
    a = -math.radians(VENTO + gradi)
    c, s = math.cos(a) * m, math.sin(a) * m
    mucchio = np.zeros(X.shape)
    for ramo in albero.rami:
        for p, g in list(zip(ramo.p, ramo.r))[::3]:
            if p[2] - g > 0.12 or p[2] < -0.12:
                continue
            px, pz = c * p[0] + s * -p[1], -s * p[0] + c * -p[1]  # da Blender (y in fondo) a Godot
            d = np.maximum(np.hypot(X - px, Z - pz) - 0.6 * g * m, 0)
            mucchio = np.maximum(mucchio, np.clip(p[2] + 0.35 * g, 0, 0.10) * m * np.exp(-(d / (1.5 * g * m + 0.05)) ** 2))
    orlo = sfuma(r + 0.22 * storto, 1.75, 2.35)
    terra = quota + mucchio * (1 - orlo) + 0.012 * onde(X * 3, Z * 3, k + 20) * (1 - orlo) + 0.012 - 0.09 * orlo
    battuto = tinta[..., 0].copy()
    nuda = (1 - sfuma(r + 0.35 * storto, 0.5, 1.7)) * 0.62
    tinta[..., 0] = np.maximum(tinta[..., 0], nuda)
    return y0, quota, terra, tinta, battuto


def scrivi(nome, classe, script, righe):
    (RIVA / nome).write_text(
        f'[gd_resource type="Resource" script_class="{classe}" format=3]\n\n[ext_resource type="Script" path="res://src/levels/narrows_porto/riva/{script}.gd" id="1_{script}"]\n\n'
        f'[resource]\nscript = ExtResource("1_{script}")\n' + "".join(f"{a} = {b}\n" for a, b in righe))


def pianta(specie, posti):
    return [("kinds", f'PackedStringArray({", ".join(chr(34) + s + chr(34) for s in specie)})'), ("places", f'Array[Transform3D]([{", ".join(posti)}])')]


def posto(gradi, m, x, y, z):
    a = -math.radians(gradi)
    c, s = math.cos(a) * m, math.sin(a) * m
    return f"Transform3D({c:.4f}, 0, {s:.4f}, 0, {m:.3f}, 0, {-s:.4f}, 0, {c:.4f}, {x:.3f}, {y:.3f}, {z:.3f})"


if __name__ == "__main__":
    legni = {n: SPECIE[n]() for n in {p[0] for p in POSTI}}
    terreno = prato()
    alberi, quote, terre, tinte, erba, ciuffi = [], [], [], [], [], []
    caso = np.random.default_rng(90)
    fila = lambda q, cifre: "PackedFloat32Array(" + ", ".join(f"{v:.{cifre}f}" for v in q.ravel()) + ")"
    for k, (nome, x, z, gradi, m) in enumerate(POSTI):
        y, quota, terra, tinta, battuto = piede(k, legni[nome], terreno)
        alberi.append(posto(VENTO + gradi, m, x, y, z))
        quote.append(fila(quota, 3)); terre.append(fila(terra, 3))
        tinte.append("PackedColorArray(" + ", ".join(f"{v:.2f}" for v in tinta.ravel()) + ")")
        for _ in range(26):  # i ciuffi stanno fra le radici e fuori dal sentiero
            a, r = caso.uniform(0, 6.283), 0.62 * m + 1.5 * caso.random() ** 1.2
            i, j = (int(round((q + MEZZO) / (2 * MEZZO) * (N - 1))) for q in (math.sin(a) * r, math.cos(a) * r))
            if terra[i, j] - quota[i, j] < 0.05 and battuto[i, j] < 0.4:
                erba.append("festuca_" + "abc"[caso.integers(3)])
                ciuffi.append(posto(caso.uniform(0, 360), caso.uniform(0.6, 1.1), x + math.cos(a) * r, y + terra[i, j] - 0.03, z + math.sin(a) * r))
        print(nome, x, z, "quota", round(y, 2), "dislivello", round(float(np.ptp(quota)), 2))
    scrivi("harbour_trial_trees.tres", "ShorePlanting", "shore_planting", pianta([p[0] for p in POSTI], alberi))
    scrivi("harbour_trial_tufts.tres", "ShorePlanting", "shore_planting", pianta(erba, ciuffi))
    scrivi("harbour_trial_feet.tres", "TreeFeet", "tree_feet", [("half", MEZZO), ("side", N), *((a, f"Array[{t}]([{', '.join(q)}])") for a, t, q in (("ground", "PackedFloat32Array", quote), ("earth", "PackedFloat32Array", terre), ("tint", "PackedColorArray", tinte)))])
