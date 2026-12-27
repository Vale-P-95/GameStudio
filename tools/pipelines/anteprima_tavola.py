"""Anteprima veloce di un villaggio dalla telecamera della sua tavola, con la pianta accanto: circa un secondo, senza Godot.

Legge l'elenco dei pezzi di Stillmere (posto, imbardata, pendenza, scala) e i modelli lontani (_LOD2), e li disegna a tinte
piatte. Serve a giudicare masse, altezze e sovrapposizioni prima di aprire la terra: niente terreno, acqua, luce o texture.

    python tools/pipelines/anteprima_tavola.py src/levels/stillmere/data/stillmere_levels.json uscita.jpg \
        [--modelli cartella] [--occhio X Y Z] [--mira X Y Z] [--campo gradi] [--zona x0 z0 x1 z1]
"""
import argparse
import json
import math
import pathlib
import struct

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
TYPES = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
SUN = np.array([0.5, 0.7, 0.3])
VIEW = (1140, 960)
MAP_SCALE = 14                                           # pixel per metro nella pianta


def read_model(path):
    """Vertici, facce e colore dei vertici (0-1) di un .glb."""
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    doc, body = json.loads(raw[20:20 + size]), raw[28 + size:]

    def read(index):
        a = doc["accessors"][index]
        view, kind, wide = doc["bufferViews"][a["bufferView"]], np.dtype(TYPES[a["componentType"]]), WIDE[a["type"]]
        step = view.get("byteStride") or kind.itemsize * wide
        return np.ndarray((a["count"], wide), kind, body, view.get("byteOffset", 0) + a.get("byteOffset", 0), (step, kind.itemsize)).astype(float)

    points, faces, colors, first = [], [], [], 0
    for mesh in doc["meshes"]:
        for part in mesh["primitives"]:
            p = read(part["attributes"]["POSITION"])
            c = read(part["attributes"]["COLOR_0"])[:, :3] if "COLOR_0" in part["attributes"] else np.full((len(p), 3), 0.6)
            points.append(p)
            colors.append(c / max(c.max(), 1e-6))
            faces.append(read(part["indices"]).reshape(-1, 3).astype(int) + first)
            first += len(p)
    return np.vstack(points), np.vstack(faces), np.vstack(colors)


def model_of(piece, folders):
    for folder in folders:
        for level in ("_LOD2", "_LOD1", ""):
            path = folder / piece / f"{piece}{level}.glb"
            if path.exists() and path.stat().st_size > 1000:            # sotto e' un puntatore LFS
                return read_model(path)
    return None


def place(piece, points):
    """I vertici di un pezzo nel mondo: scala, pendenza, imbardata, posto."""
    wide, turn, tilt = piece.get("wide", 1.0), math.radians(piece["yaw"]), math.radians(piece.get("pitch", 0.0))
    p = points * [wide, piece.get("sy", 1.0), wide]
    y = p[:, 1] * math.cos(tilt) - p[:, 2] * math.sin(tilt)
    z = p[:, 1] * math.sin(tilt) + p[:, 2] * math.cos(tilt)
    return np.stack([piece["x"] + p[:, 0] * math.cos(turn) + z * math.sin(turn), piece["y"] + y,
                     piece["z"] - p[:, 0] * math.sin(turn) + z * math.cos(turn)], 1)


def draw_view(tri, color, eye, aim, fov):
    width, height = VIEW
    eye = np.array(eye)
    ahead = np.array(aim) - eye
    ahead = ahead / np.linalg.norm(ahead)
    right = np.cross(ahead, [0, 1, 0])
    right /= np.linalg.norm(right)
    up, rel = np.cross(right, ahead), tri - eye
    depth = rel @ ahead
    scale = height / 2 / math.tan(math.radians(fov / 2)) / np.maximum(depth, 0.6)
    sx, sy = width / 2 + rel @ right * scale, height / 2 - rel @ up * scale
    image = Image.new("RGB", VIEW, (200, 205, 215))
    pen = ImageDraw.Draw(image)
    for i in np.argsort(-depth.mean(1)):
        if (depth[i] > 0.6).all():
            pen.polygon([(sx[i, k], sy[i, k]) for k in range(3)], fill=tuple(color[i]))
    return image


def draw_map(tri, color, zone):
    x0, z0, x1, z1 = zone
    image = Image.new("RGB", (int((x1 - x0) * MAP_SCALE), int((z1 - z0) * MAP_SCALE)), (120, 150, 150))
    pen = ImageDraw.Draw(image)
    for i in np.argsort(tri[:, :, 1].max(1)):
        pen.polygon([((x - x0) * MAP_SCALE, (z - z0) * MAP_SCALE) for x, _, z in tri[i]], fill=tuple(color[i]))
    for x in range(math.ceil(x0 / 10) * 10, int(x1), 10):
        pen.text(((x - x0) * MAP_SCALE, 2), str(x), fill=(255, 0, 0))
    for z in range(math.ceil(z0 / 10) * 10, int(z1), 10):
        pen.text((2, (z - z0) * MAP_SCALE), str(z), fill=(255, 0, 0))
    return image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pezzi")
    ap.add_argument("uscita")
    ap.add_argument("--modelli", action="append", default=[], help="cartelle da guardare prima di quella della terra")
    ap.add_argument("--occhio", type=float, nargs=3, default=(-181, 4.4, 76))
    ap.add_argument("--mira", type=float, nargs=3, default=(-142.7, 5.6, 64.3))
    ap.add_argument("--campo", type=float, default=50)
    ap.add_argument("--zona", type=float, nargs=4, default=(-188, 35, -95, 100))
    a = ap.parse_args()
    folders = [pathlib.Path(f) for f in a.modelli] + [ROOT / "assets/art/3d/environments/stillmere"]
    models, triangles, colors = {}, [], []
    for piece in json.loads(pathlib.Path(a.pezzi).read_text(encoding="utf-8"))["pieces"]:
        if not (a.zona[0] < piece["x"] < a.zona[2] and a.zona[1] < piece["z"] < a.zona[3]):
            continue
        name = piece["piece"]
        if name not in models:
            models[name] = model_of(name, folders)
        if models[name] is None:
            print("manca il modello:", name)
            continue
        points, faces, color = models[name]
        triangles.append(place(piece, points)[faces])
        colors.append(color[faces].mean(1))
    tri, color = np.vstack(triangles), np.vstack(colors)
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    normal /= np.linalg.norm(normal, axis=1)[:, None] + 1e-9
    shade = (0.55 + 0.45 * np.abs(normal @ SUN))[:, None]
    color = (np.clip(color * shade, 0, 1) * 230).astype(int)
    view, plan = draw_view(tri, color, a.occhio, a.mira, a.campo), draw_map(tri, color, a.zona)
    board = Image.new("RGB", (view.width + plan.width, max(view.height, plan.height)))
    board.paste(view, (0, 0))
    board.paste(plan, (view.width, 0))
    board.save(a.uscita, quality=85)


if __name__ == "__main__":
    main()
