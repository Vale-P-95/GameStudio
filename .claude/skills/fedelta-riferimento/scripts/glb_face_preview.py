#!/usr/bin/env python3
"""Primi piani del volto di una base GLB (Hunyuan o rifinita), solo colore della texture, senza Blender né GPU.

Uso:
    python glb_face_preview.py base.glb --out production/qa/evidence/creature-pipeline/<id>/volto_base.jpg \
        [--top 1.0 --bot 0.8] [--size 700] [--points 6000000]

Campiona la superficie della fascia di testa (tra `--bot` e `--top`, frazioni dell'altezza Y) con milioni di punti
colorati dalla base color e li disegna in ortografica da davanti, di 3/4 sinistro, di lato e dall'alto a 30 gradi
(l'angolo della camera di gioco). Nessuna luce: si vede solo la texture, quindi una ciocca colorata come la pelle e
staccata dal viso si riconosce come un nastro color pelle che taglia capelli o sfondo.

Serve subito dopo la base 3D e prima della proiezione: se una ciocca attraversa occhi, naso o guance, si toglie dalla
mesh o si ricolora come i capelli prima di andare avanti (skill fedelta-riferimento, passo 3b). Emette immagini e
conteggi, non verdetti. Richiede trimesh, numpy e Pillow.
"""
import argparse

import numpy as np
import trimesh
from PIL import Image


def load_parts(path):
    sc = trimesh.load(path)
    if isinstance(sc, trimesh.Trimesh):
        return [sc]
    parts = []
    for node in sc.graph.nodes_geometry:
        T, gname = sc.graph[node]
        g = sc.geometry[gname].copy()
        g.apply_transform(T)
        parts.append(g)
    return parts


def sample(parts, y0, y1, n_total, rng):
    pts, cols = [], []
    areas = []
    sel_all = []
    for g in parts:
        c = g.triangles_center
        sel = np.nonzero((c[:, 1] > y0) & (c[:, 1] < y1))[0]
        tri = g.vertices[g.faces[sel]]
        ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
        areas.append(ar.sum())
        sel_all.append((sel, tri, ar))
    tot = sum(areas) or 1.0
    for g, (sel, tri, ar) in zip(parts, sel_all):
        if len(sel) == 0:
            continue
        n = max(1, int(n_total * ar.sum() / tot))
        k = rng.choice(len(sel), n, p=ar / ar.sum())
        r = rng.random((n, 2))
        m = r.sum(1) > 1
        r[m] = 1 - r[m]
        w = np.c_[1 - r.sum(1), r]
        pts.append((tri[k] * w[:, :, None]).sum(1))
        try:
            tex = np.asarray(g.visual.material.baseColorTexture.convert("RGB"))
            uv = (g.visual.uv[g.faces[sel[k]]] * w[:, :, None]).sum(1)
            H, W = tex.shape[:2]
            cols.append(tex[((1 - uv[:, 1] % 1) * (H - 1)).astype(int), (uv[:, 0] % 1 * (W - 1)).astype(int)])
        except Exception:
            cols.append(np.full((n, 3), 200, np.uint8))
    if not pts:
        return None, None
    return np.vstack(pts), np.vstack(cols)


def view(P, C, yaw, pitch, size):
    a, b = np.radians(yaw), np.radians(pitch)
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    Q = (P - P.mean(0)) @ Ry.T @ Rx.T
    x, y, z = Q[:, 0], Q[:, 1], Q[:, 2]
    span = max(np.ptp(x), np.ptp(y)) or 1.0
    px = ((x - (x.min() + x.max()) / 2) / span * size * 0.92 + size / 2).astype(int)
    py = (size / 2 - (y - (y.min() + y.max()) / 2) / span * size * 0.92).astype(int)
    o = np.argsort(z)
    img = np.full((size, size, 3), 140, np.uint8)
    px, py, c = px[o], py[o], C[o]
    ok = (px >= 0) & (px < size) & (py >= 0) & (py < size)
    img[py[ok], px[ok]] = c[ok]
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb")
    ap.add_argument("--out", required=True)
    ap.add_argument("--top", type=float, default=1.0)
    ap.add_argument("--bot", type=float, default=0.8)
    ap.add_argument("--size", type=int, default=700)
    ap.add_argument("--points", type=int, default=6_000_000)
    ap.add_argument("--front-z", type=float, default=1.0, help="+1 se il volto guarda verso +Z (glTF), -1 se verso -Z")
    a = ap.parse_args()
    with open(a.glb, "rb") as fh:
        if fh.read(4) != b"glTF":
            print(f"NON VALUTATO: {a.glb} non è un GLB (puntatore LFS non scaricato? git lfs pull); nessuna immagine scritta")
            raise SystemExit(2)
    parts = load_parts(a.glb)
    allv = np.vstack([g.vertices for g in parts])
    ymin, ymax = allv[:, 1].min(), allv[:, 1].max()
    y0, y1 = ymin + (ymax - ymin) * a.bot, ymin + (ymax - ymin) * a.top
    P, C = sample(parts, y0, y1, a.points, np.random.default_rng(0))
    if P is None:
        print(f"NON VALUTATO: nessuna faccia tra --bot {a.bot} e --top {a.top}; nessuna immagine scritta")
        raise SystemExit(2)
    if a.front_z < 0:
        P = P * np.array([-1, 1, -1])
    views = [("fronte", 0, 0), ("3/4", 35, 0), ("lato", 90, 0), ("camera di gioco", 20, 30)]
    tiles = [view(P, C, yaw, pitch, a.size) for _, yaw, pitch in views]
    sheet = Image.fromarray(np.hstack(tiles))
    sheet.save(a.out, quality=90)
    print({"punti": len(P), "parti": len(parts), "fascia_y": [round(y0, 3), round(y1, 3)], "viste": [v[0] for v in views]})
    print("scritto", a.out)


if __name__ == "__main__":
    main()
