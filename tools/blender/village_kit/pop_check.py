"""Confronta i livelli di dettaglio di ogni costruzione alla distanza in cui uno lascia il posto all'altro, e dice dove si
vede comparire qualcosa: edera, muschio, erba, pietre.

Uso:  python tools/blender/village_kit/pop_check.py [--png <cartella>] [--json <file>] [--root <cartella>] [--limit <peso> [--before <commit>]] <terra, pezzo o cartella> [...]
      (servono numpy, embreex, pillow; non serve Blender ne' Godot)

Perche' un controllo a parte: la dissolvenza tra due livelli dura piu' di un secondo, quindi nessun fotogramma salta e il
controllo delle camminate (land_walks) non la segnala. Ma se il modello vicino ha un tappeto di edera e quello lontano no, chi
cammina vede l'edera comparire. Qui si guarda il prima e il dopo della dissolvenza, non la sua velocita'.

Misure, per ogni cambio (0>1 e 1>2), da otto lati ad altezza d'occhio:
  mosso   parte della sagoma dove il colore medio di un quadratino (circa mezzo grado) cambia di piu' di STEP su 255
  verde   quanto verde (o fiori, o frutta) compare o sparisce, in parte della sua superficie nei due modelli (0 = uguale)
  macchia parte della sagoma dove cambia una zona intera, grande come una finestra o una porta
  buchi   parte della sagoma del modello vicino dove attraverso quello lontano si vede il cielo
Di `macchia` e `buchi` conta il lato peggiore: una finestra sparita su otto lati si perde nella media.
Un cambio e' DA RIFARE se supera MOVED, PATCH o HOLES, oppure GREEN quando il verde copre almeno GREEN_LEAST della sagoma.
"""

import argparse
import glob
import json
import os
import struct
import subprocess
import sys
import tempfile
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(f"{HERE}/../../../assets/art/3d/environments")
LEVELS = os.path.normpath(f"{HERE}/../../../src/levels")
STEPS, LATER, SECOND_LASTS = (22.0, 45.0), 1.3, 1.4  # le case, come in src/levels/kit/kit_building.gd
SMALL_STEPS = (22.0, 55.0)  # gli oggetti, come in src/levels/hollow_plains/object_placer.gd
LAND_STEPS = {"stillmere": (45.0, 120.0)}  # come in src/levels/stillmere/stillmere_levels.gd
SIDES = 8
EYE = 1.7
PIXEL = 0.0011  # rad: un pixel a 1440p
BLOCK = 8  # pixel: mezzo grado, la macchia piu' piccola che si nota mentre si cammina
TUFT = 3  # quadratini: il verde si confronta a ciuffi, una foglia spostata di un palmo non e' una comparsa
MOST = 420  # pixel per lato: oltre si guarda piu' largo, con gli stessi quadratini
STEP = 14.0
MOVED, GREEN, GREEN_LEAST, PATCH, HOLES = 0.10, 0.20, 0.02, 0.03, 0.004
NOT_WORSE = 1.1  # quanto puo' pesare di piu' un pezzo gia' pesante prima di dire che e' peggiorato
SKY = np.array([150.0, 180.0, 215.0])
SUN = np.array([0.45, 0.75, 0.48]) / np.linalg.norm([0.45, 0.75, 0.48])
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
SPRAYS, FINER = "M_HP_Leaves_", 8  # le chiome a rametti: l'atlante lo mette il gioco (kit_library.gd), qui si legge a pezzetti
BARK = "M_HP_Bark_"
SPREAD = np.array([(i + 1 / 3, j + 1 / 3, FINER - i - j - 2 / 3) for i in range(FINER) for j in range(FINER - i)]) / FINER  # punti sparsi su una faccia
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


@lru_cache(maxsize=12)
def _picture(path):
    """Il colore (lineare) di una texture, rimpicciolita: da lontano si vede la media."""
    try:
        im = Image.open(path).convert("RGBA")
    except OSError:
        return None
    im = im.resize((max(1, min(256, im.width)), max(1, min(256, im.height))), Image.BOX)
    a = np.asarray(im).astype(np.float32) / 255
    return np.concatenate([a[..., :3] ** 2.2, a[..., 3:]], 2)


def sprays(name):
    """L'atlante di un materiale a rametti, o None se il materiale e' un altro."""
    return f"{ROOT}/trees/textures/tree_{name.removeprefix(SPRAYS)}_leaves.png" if name.startswith(SPRAYS) else None


def bark(name):
    """La corteccia che il gioco mette su un materiale M_HP_Bark_<nome> (kit_library.gd), o None: nel .glb c'e' solo un segnaposto."""
    return f"{ROOT}/trees/textures/bark/tree_bark_{name.removeprefix(BARK)}_albedo.webp" if name.startswith(BARK) else None


def _painted(corners, normals, uv, light, path):
    """Le carte di una chioma, divise in triangoli tanto piccoli che il colore e i vuoti dell'atlante stiano nei vertici."""
    pic = _picture(path)
    if pic is None:
        raise ValueError(f"manca {path}")
    steps = [(i, j) for i in range(FINER) for j in range(FINER - i)]
    small = [((i, j), (i + 1, j), (i, j + 1)) for i, j in steps] + [((i + 1, j), (i + 1, j + 1), (i, j + 1)) for i, j in steps if i + j < FINER - 1]
    at = np.array(small) / FINER
    w = np.concatenate([1 - at.sum(-1, keepdims=True), at], -1)  # (pezzetti, 3 vertici, 3 pesi)
    place, normal, spot, open_air = [np.einsum("svk,tkc->tsvc", w, x).reshape(-1, 3, x.shape[-1]) for x in (corners, normals, uv, light)]
    px = pic[(np.clip(spot[..., 1], 0, 0.9999) * pic.shape[0]).astype(int), (np.clip(spot[..., 0], 0, 0.9999) * pic.shape[1]).astype(int)].copy()
    px[..., :3] *= 0.6 + 0.4 * np.clip((open_air - 0.15) / 0.7, 0, 1)  # come in storybook_leaves.gdshader
    return place, normal, px, np.ones(len(place), bool)


def load(path, beside=None):
    """Triangoli (n, 3, 3), normali, colori lineari per vertice, trasparenza per vertice, e se la faccia si vede da dietro. `beside`: dove cercare le texture, se il file e' una copia."""
    data = open(path, "rb").read()
    size = struct.unpack("<I", data[12:16])[0]
    info, body = json.loads(data[20 : 20 + size]), data[28 + size :]

    def values(index):
        a = info["accessors"][index]
        view = info["bufferViews"][a["bufferView"]]
        kind, width = np.dtype(TYPES[a["componentType"]]), WIDTH[a["type"]]
        step = view.get("byteStride", width * kind.itemsize)
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        raw = np.lib.stride_tricks.as_strided(np.frombuffer(body, np.uint8, offset=start), (a["count"], width * kind.itemsize), (step, 1))
        out = np.ascontiguousarray(raw).view(kind).reshape(-1, width)
        return out / float(np.iinfo(kind).max) if a.get("normalized") else out

    out = []
    for node in info["nodes"]:
        if "mesh" not in node:
            continue
        move, grow = np.array(node.get("translation", [0, 0, 0])), np.array(node.get("scale", [1, 1, 1]))
        for p in info["meshes"][node["mesh"]]["primitives"]:
            a = p["attributes"]
            t = values(p["indices"]).reshape(-1, 3).astype(np.int64)
            m = info["materials"][p["material"]] if "material" in p else {}
            if sprays(m.get("name", "")):
                corners = values(a["POSITION"])[t] * grow + move
                out.append(_painted(corners, values(a["NORMAL"])[t], values(a["TEXCOORD_0"])[t], values(a["COLOR_0"])[t][..., 1:2], sprays(m["name"])))
                continue
            surface = m.get("pbrMetallicRoughness", {})
            tint = np.ones((len(t), 3, 4)) * np.array(surface.get("baseColorFactor", [1, 1, 1, 1]))
            if "COLOR_0" in a and "Bark" not in m.get("name", ""):  # sulle cortecce i colori dicono quanto le muove il vento
                c = values(a["COLOR_0"])[t]
                tint[..., : c.shape[-1]] *= c
            elif "COLOR_0" in a and bark(m.get("name", "")):  # verde: ombra nelle pieghe, come in storybook_bark.gdshader
                tint[..., :3] *= 0.62 + 0.38 * values(a["COLOR_0"])[t][..., 1:2]
            if "baseColorTexture" in surface and "TEXCOORD_0" in a:
                image = info["images"][info["textures"][surface["baseColorTexture"]["index"]]["source"]]
                coat = bark(m.get("name", "")) or ("uri" in image and os.path.normpath(os.path.join(beside or os.path.dirname(path), image["uri"])))
                pic = _picture(coat) if coat else None
                if pic is not None:
                    uv = values(a["TEXCOORD_0"])[t]
                    out_uv = np.concatenate([uv, uv.mean(1, keepdims=True)], 1)
                    if bark(m.get("name", "")):  # una faccia larga copre molte placche: conta la media, non quattro punti
                        out_uv = np.einsum("sv,tvc->tsc", SPREAD, uv)
                    px = pic[(out_uv[..., 1] % 1 * pic.shape[0]).astype(int) % pic.shape[0], (out_uv[..., 0] % 1 * pic.shape[1]).astype(int) % pic.shape[1]]
                    tint[..., :3] *= px.mean(1)[:, None, :3]
            if m.get("alphaMode", "OPAQUE") == "OPAQUE":
                tint[..., 3] = 1.0
            out.append((values(a["POSITION"])[t] * grow + move, values(a["NORMAL"])[t], tint, np.full(len(t), m.get("doubleSided", False))))
    return [np.concatenate(x) for x in zip(*out)]


def model(path, beside=None):
    return load(path, beside)


def view(model, eye, right, up, ahead, pitch, wide, tall):
    """Il quadro (tall, wide, 3) in 0-255 e dove c'e' il pezzo."""
    place, normal, tint, both = model
    # Le facce di spalle si tolgono prima: una foglia ha dritto e rovescio nello stesso punto, e il raggio prenderebbe l'una o l'altra a caso.
    flat = np.cross(place[:, 1] - place[:, 0], place[:, 2] - place[:, 0])
    drawn = both | (np.einsum("ij,ij->i", flat, eye - place[:, 0]) > 0)
    place, normal, tint, flat = place[drawn], normal[drawn], tint[drawn], flat[drawn]
    scene = rtcore_scene.EmbreeScene()
    TriangleMesh(scene, place.astype(np.float32))
    x = (np.arange(wide) - (wide - 1) / 2) * pitch
    y = ((tall - 1) / 2 - np.arange(tall)) * pitch
    d = ahead + x[None, :, None] * right + y[:, None, None] * up
    d = (d / np.linalg.norm(d, axis=-1, keepdims=True)).reshape(-1, 3)
    start = np.broadcast_to(eye, d.shape).copy()
    picture, hit = np.broadcast_to(SKY, d.shape).copy(), np.zeros(len(d), bool)
    todo = np.arange(len(d))
    for _ in range(8):  # i vuoti delle foglie si attraversano
        if not len(todo) or not len(place):
            break
        found = scene.run(start[todo].astype(np.float32), d[todo].astype(np.float32), output=1)
        met = found["primID"] >= 0
        todo, f, u, v, far = todo[met], found["primID"][met], found["u"][met], found["v"][met], found["tfar"][met]
        w = np.stack([1 - u - v, u, v], 1)[..., None]
        c = (tint[f] * w).sum(1)
        ok = c[:, 3] > 0.4
        n = (normal[f] * w).sum(1)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
        n[np.einsum("ij,ij->i", flat[f], d[todo]) > 0] *= -1
        light = 0.42 + 0.16 * n[:, 1] + 0.75 * np.maximum(0, n @ SUN)
        picture[todo[ok]] = np.clip(c[ok, :3] * light[ok, None], 0, 1) ** (1 / 2.2) * 255
        hit[todo[ok]] = True
        start[todo] += d[todo] * (far[:, None] + 0.002)
        todo = todo[~ok]
    return picture.reshape(tall, wide, 3), hit.reshape(tall, wide)


def green(picture, hit):
    """Foglie, e i colori che spiccano come loro: petali viola, rosa e azzurri, frutta rossa."""
    r, g, b = np.moveaxis(picture, -1, 0)
    leaf = (g > r * 1.02) & (g > b * 1.12)
    petal = (b > g * 1.1) & (np.maximum(r, b) - g > 35)
    fruit = (r > g * 1.9) & (r > 110)
    return hit & (leaf | petal | fruit)


def inside(hit):
    """La sagoma senza il bordo: lontano almeno due pixel dal cielo."""
    out = hit.copy()
    for k in (1, 2):
        for axis in (0, 1):
            out &= np.roll(hit, k, axis) & np.roll(hit, -k, axis)
    return out


def blocks(a, side=BLOCK):
    """La media di ogni quadratino di `side` pixel."""
    a = np.pad(a, [(0, -a.shape[0] % side), (0, -a.shape[1] % side), (0, 0)]).astype(np.float32)
    return a.reshape(a.shape[0] // side, side, a.shape[1] // side, side, -1).mean((1, 3))


def compare(near, far, away, png=None):
    """Quanto cambia il pezzo quando a `away` metri `far` diventa `near`."""
    low, high = near[0].min((0, 1)), near[0].max((0, 1))
    middle, reach = (low + high) / 2, np.linalg.norm(high - low) / 2
    away = max(away, reach * 0.75 + 1.0)
    pitch = PIXEL
    rows, sheets = [], []
    for s in range(SIDES):
        a = 2 * np.pi * (s + 0.35) / SIDES
        eye = middle + away * np.array([np.sin(a), 0, np.cos(a)])
        eye[1] = low[1] + EYE
        ahead = middle - eye
        ahead /= np.linalg.norm(ahead)
        right = np.cross(ahead, [0, 1, 0])
        right /= np.linalg.norm(right)
        up = np.cross(right, ahead)
        corners = np.array([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]) - eye
        depth = np.maximum(corners @ ahead, away * 0.35)
        half = [min(1.0, abs(corners @ k / depth).max()) for k in (right, up)]
        pitch = max(PIXEL, 2 * max(half) / MOST)
        wide, tall = [max(BLOCK, int(np.ceil(2 * h / pitch / BLOCK)) * BLOCK) for h in half]
        (p, hp), (q, hq) = [view(m, eye, right, up, ahead, pitch, wide, tall) for m in (near, far)]
        shape = blocks((hp | hq)[..., None])[..., 0]
        change = abs(blocks(p) - blocks(q)).max(-1)
        gp, gq = [blocks(green(*x)[..., None], TUFT * BLOCK)[..., 0] * TUFT**2 for x in ((p, hp), (q, hq))]
        zone, full = blocks((change * shape)[..., None], TUFT)[..., 0], blocks(shape[..., None], TUFT)[..., 0]
        rows.append([shape.sum(), (shape * (change > STEP)).sum(), abs(gp - gq).sum(), gp.sum(), gq.sum(), (full * (zone > full * STEP * 1.5)).sum() * TUFT**2, (inside(hp) & ~hq).sum() / BLOCK**2])
        if png:
            hot = np.kron(np.clip(change / STEP / 3, 0, 1), np.ones((BLOCK, BLOCK)))[..., None] * [255, 90, 0]
            sheets.append(np.concatenate([q, p, hot], 1))
    rows = np.array(rows)
    total = np.maximum(rows.sum(0), 1e-6)
    if png:
        best = int(np.argmax(rows[:, 1] + rows[:, 2] + rows[:, 5] * 5 + rows[:, 6] * 20))
        Image.fromarray(sheets[best].clip(0, 255).astype(np.uint8)).save(png)
    both = total[3] + total[4]
    return {
        "mosso": round(float(total[1] / total[0]), 3),
        "verde": round(float(total[2] / (both / 2)), 3) if both > 1e-5 else 0.0,
        "macchia": round(float((rows[:, 5] / np.maximum(rows[:, 0], 1)).max()), 3),
        "buchi": round(float((rows[:, 6] / np.maximum(rows[:, 0], 1)).max()), 4),
        "verde_vicino": round(float(total[3] / total[0]), 3),
        "verde_lontano": round(float(total[4] / total[0]), 3),
    }


def _much_green(row):
    return min(1.0, max(row["verde_vicino"], row["verde_lontano"]) / GREEN_LEAST)


def to_redo(row):
    return row["mosso"] > MOVED or row["macchia"] > PATCH or row["buchi"] > HOLES or (row["verde"] > GREEN and _much_green(row) == 1)


def weight(row):
    """Quanto si nota un cambio: 1 = al limite."""
    return row["mosso"] / MOVED + row["verde"] / GREEN * _much_green(row) + row["macchia"] / PATCH + row["buchi"] / HOLES


def tell(row):
    return f"mosso {row['mosso']:.2f} verde {row['verde']:.2f} macchia {row['macchia']:.3f} buchi {row['buchi']:.3f}"


def changes(steps):
    """Le distanze vere dei due cambi, come KitBuilding.changes."""
    if steps[0] < STEPS[0]:
        return [float(steps[0]), float(steps[1])]
    return [steps[0] * LATER, max(float(steps[1]), steps[0] * LATER * SECOND_LASTS)]


def textures(folder):
    """Le texture di colore del pezzo, dalla radice del repository."""
    found = set()
    for path in glob.glob(f"{folder}/{os.path.basename(folder)}*.glb"):
        data = open(path, "rb").read()
        info = json.loads(data[20 : 20 + struct.unpack("<I", data[12:16])[0]])
        for m in info.get("materials", []):
            base = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
            image = info["images"][info["textures"][base["index"]]["source"]] if base else {}
            if sprays(m.get("name", "")):
                found.add(os.path.relpath(sprays(m["name"]), f"{HERE}/../../.."))
            if bark(m.get("name", "")):
                found.add(os.path.relpath(bark(m["name"]), f"{HERE}/../../.."))
            if "uri" in image:
                found.add(os.path.relpath(os.path.join(folder, image["uri"]), f"{HERE}/../../.."))
    return found


def distances(entry, usual):
    if entry.get("building"):
        return changes(entry.get("lod", STEPS))
    return [float(x) for x in entry.get("steps", entry.get("lod", usual))[:2]]


def usual(folder):
    """Le distanze di un pezzo che il catalogo non nomina."""
    return LAND_STEPS.get(os.path.basename(os.path.dirname(os.path.abspath(folder))), SMALL_STEPS)


def catalogue():
    """Dai dati delle terre, per pezzo: a che distanze cambia e quante copie ce ne sono nella terra che ne ha di piu'."""
    asked, copies = {}, {}

    def walk(x, visit):
        if isinstance(x, dict):
            visit(x)
            for y in x.values():
                walk(y, visit)
        elif isinstance(x, list):
            for y in x:
                walk(y, visit)

    for land in glob.glob(f"{LEVELS}/*/data"):
        data = [json.load(open(p)) for p in glob.glob(f"{land}/**/*.json", recursive=True)]
        kinds, here = {}, {}
        steps = LAND_STEPS.get(land.split("/")[-2], SMALL_STEPS)

        def kind(x):
            for name, y in x.items():
                if isinstance(y, dict) and isinstance(y.get("kit"), str):
                    kinds[name] = y["kit"]
                    asked[y["kit"]] = distances(y, steps)

        def place(x):
            if isinstance(x.get("k"), str):
                name = kinds.get(x["k"], x["k"])
                here[name] = here.get(name, 0) + 1

        walk(data, kind)
        walk(data, place)
        for name, n in here.items():
            copies[name] = max(n, copies.get(name, 0))
    return asked, copies


def check(job):
    folder, steps, png = job
    name = os.path.basename(folder)
    rows = []
    try:
        models = []
        for end in ("", "_LOD1", "_LOD2"):
            path = f"{folder}/{name}{end}.glb"
            if not os.path.exists(path):
                break
            models.append(model(path))
        for i, away in list(enumerate(steps))[: len(models) - 1]:
            row = compare(models[i], models[i + 1], away, f"{png}/{name}_{i}{i + 1}.png" if png else None)
            row.update(pezzo=name, cambio=f"{i}>{i + 1}", metri=round(away, 1), triangoli=[len(models[i][0]), len(models[i + 1][0])])
            row["da_rifare"] = to_redo(row)
            rows.append(row)
    except (KeyError, ValueError, IndexError) as error:
        print(f"{name}: non letto ({error!r})", file=sys.stderr)
    return rows


def earlier(folder, steps, commit):
    """Quanto pesavano insieme i cambi del pezzo in un commit di prima; 0 se il pezzo non c'era."""
    name, home = os.path.basename(folder), os.path.normpath(f"{HERE}/../../..")
    models = []
    with tempfile.TemporaryDirectory() as place:
        for end in ("", "_LOD1", "_LOD2"):
            path = f"{place}/{name}{end}.glb"
            source = os.path.relpath(os.path.abspath(f"{folder}/{name}{end}.glb"), home)
            old = subprocess.run(["git", "show", f"{commit}:{source}"], cwd=home, capture_output=True, check=False)
            if old.returncode:
                break
            with open(path, "wb") as out:
                subprocess.run(["git", "lfs", "smudge"], cwd=home, input=old.stdout, stdout=out, check=True)
            models.append(model(path, folder))
    return sum(weight(compare(models[i], models[i + 1], away)) for i, away in list(enumerate(steps))[: max(0, len(models) - 1)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("what", nargs="+")
    parser.add_argument("--png")
    parser.add_argument("--json")
    parser.add_argument("--root", default=ROOT)
    parser.add_argument("--limit", type=float, help="esce con errore solo se un cambio pesa piu' di cosi' (1 = al limite)")
    parser.add_argument("--before", help="con --limit: un pezzo che in questo commit pesava gia' altrettanto non e' un errore")
    parser.add_argument("--textures", action="store_true", help="scrive le texture che servono, e basta")
    args = parser.parse_args()
    (asked, _), folders = catalogue(), []
    for word in args.what:
        folders += [word.rstrip("/")] if "/" in word else sorted(p[:-1] for p in glob.glob(f"{args.root}/{word}/*/") + glob.glob(f"{args.root}/*/{word}/") if glob.glob(f"{p}*_LOD1.glb"))
    if args.textures:
        print("\n".join(sorted({t for f in folders for t in textures(f)})))
        return
    if args.png:
        os.makedirs(args.png, exist_ok=True)
    with Pool() as pool:
        rows = [r for part in pool.imap(check, [(f, asked.get(os.path.basename(f), usual(f)), args.png) for f in folders]) for r in part]
    rows.sort(key=lambda r: -weight(r))
    for r in rows:
        if r["da_rifare"] or len(rows) < 12:
            print(f"{'RIFARE' if r['da_rifare'] else 'ok    '} {r['pezzo']:34} {r['cambio']} a {r['metri']:5} m  {tell(r)} ({r['verde_lontano']:.2f} > {r['verde_vicino']:.2f})")
    bad = sum(r["da_rifare"] for r in rows)
    print(f"{len(rows)} cambi in {len(folders)} pezzi, {bad} da rifare")
    if args.json:
        json.dump(rows, open(args.json, "w"), indent=1)
    if args.limit:
        heavy = [r for r in rows if weight(r) > args.limit]
        whole = {}
        for r in rows:  # un modello di mezzo migliore si allontana da quello povero: conta la somma dei due cambi
            whole[r["pezzo"]] = whole.get(r["pezzo"], 0) + weight(r)
        where = {os.path.basename(f): f for f in folders}
        was = {n: earlier(where[n], asked.get(n, usual(where[n])), args.before) for n in {r["pezzo"] for r in heavy}} if args.before else {}
        heavy = [r for r in heavy if whole[r["pezzo"]] > was.get(r["pezzo"], 0) * NOT_WORSE]
        for r in heavy:
            print(f"TROPPO: {r['pezzo']} {r['cambio']} pesa {weight(r):.1f}. Lancia relod.py sulla sua cartella e guarda con --png")
        sys.exit(len(heavy) > 0)
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
