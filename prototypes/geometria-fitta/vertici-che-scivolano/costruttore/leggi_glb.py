# PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
"""Prepara un GLB del gioco per il costruttore: leggi_glb.py <radice repo> <glb nel repo> <nome> <cartella dati> [lato texture].

Scrive <nome>.forma (posizioni, normali, uv, indici della primitiva più grande) e <nome>_{colore,normale,orm}.png.
Se il file è un puntatore Git LFS lo cerca fra gli oggetti già sul disco: non scarica nulla.
"""
import io
import json
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
TIPI = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
CANALI = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

radice, relativo, nome, dati = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
lato = int(sys.argv[5]) if len(sys.argv) > 5 else 2048
grezzo = (radice / relativo).read_bytes()
puntatore = re.match(rb"version https://git-lfs.*?sha256:([0-9a-f]{64})", grezzo, re.S)
if puntatore:
    oid = puntatore[1].decode()
    grezzo = (radice / ".git/lfs/objects" / oid[:2] / oid[2:4] / oid).read_bytes()
dati.mkdir(parents=True, exist_ok=True)
(dati / f"{nome}.glb").write_bytes(grezzo)

n = struct.unpack_from("<I", grezzo, 12)[0]
gltf, corpo = json.loads(grezzo[20 : 20 + n]), grezzo[20 + n + 8 :]


def accessore(i):
    a = gltf["accessors"][i]
    v = gltf["bufferViews"][a["bufferView"]]
    tipo, c = np.dtype(TIPI[a["componentType"]]), CANALI[a["type"]]
    da, passo = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", 0) or tipo.itemsize * c
    r = np.ndarray((a["count"], c), tipo, corpo, da, (passo, tipo.itemsize)).copy()
    return r / np.iinfo(tipo).max if a.get("normalized") else r


prim = max((p for m in gltf["meshes"] for p in m["primitives"]), key=lambda p: gltf["accessors"][p["indices"]]["count"])
pos, nor, uv = (accessore(prim["attributes"][k]).astype("<f4") for k in ("POSITION", "NORMAL", "TEXCOORD_0"))
idx = accessore(prim["indices"]).astype("<u4").ravel()
with open(dati / f"{nome}.forma", "wb") as f:
    f.write(struct.pack("<II", len(pos), len(idx)))
    for a in (pos, nor, uv, idx):
        f.write(a.tobytes())

mat = gltf["materials"][prim["material"]]
pbr = mat.get("pbrMetallicRoughness", {})
for canale, t in (("colore", pbr.get("baseColorTexture")), ("normale", mat.get("normalTexture")), ("orm", pbr.get("metallicRoughnessTexture"))):
    if t is None:
        continue
    v = gltf["bufferViews"][gltf["images"][gltf["textures"][t["index"]]["source"]]["bufferView"]]
    da = v.get("byteOffset", 0)
    img = Image.open(io.BytesIO(corpo[da : da + v["byteLength"]])).convert("RGB")
    print(canale, img.size, "->", lato)
    img.resize((lato, lato), Image.LANCZOS).save(dati / f"{nome}_{canale}.png", compress_level=1)
print(nome, len(idx) // 3, "triangoli", len(pos), "vertici", "uv", uv.min(0), uv.max(0), "ignorati:", [k for k in prim["attributes"] if k not in ("POSITION", "NORMAL", "TEXCOORD_0")])
