#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""Draws which texels of each map the models really use (reads GLBs, so it is a separate script).

uv_masks.py <repo> <img>  ->  <img>/masks/<key>.png, white where a triangle reads the map.
No model of the sample tiles its maps (UV stay in 0..1), so nothing is wrapped. The loose maps, which
do tile, get no mask: all used.
"""
import hashlib
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

import extract

KINDS = {5126: "f4", 5123: "u2", 5125: "u4", 5121: "u1"}
WIDTH = {"SCALAR": 1, "VEC2": 2}


def accessor(doc: dict, body: bytes, index: int) -> np.ndarray:
    a = doc["accessors"][index]
    view = doc["bufferViews"][a["bufferView"]]
    kind, n = np.dtype(KINDS[a["componentType"]]), WIDTH[a["type"]]
    start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = view.get("byteStride", kind.itemsize * n)
    raw = np.ndarray((a["count"], n), kind, body, start, (stride, kind.itemsize))
    return raw / np.iinfo(kind).max if a.get("normalized") else raw


def main(repo: str, img: str) -> None:
    os.makedirs(f"{img}/masks", exist_ok=True)
    masks: dict = {}
    for path in extract.SAMPLE:
        data = extract.blob(repo, path)
        size = struct.unpack("<I", data[12:16])[0]
        doc, body = json.loads(data[20:20 + size]), data[28 + size:]
        keys = [(hashlib.sha256(raw).hexdigest()[:12], ext) for _, _, ext, raw in extract.glb_images(data)]
        for mesh in doc["meshes"]:
            for prim in mesh["primitives"]:
                mat = doc["materials"][prim["material"]]
                pbr = mat.get("pbrMetallicRoughness", {})
                slots = [pbr.get("baseColorTexture"), pbr.get("metallicRoughnessTexture"), mat.get("normalTexture"), mat.get("occlusionTexture"), mat.get("emissiveTexture")]
                used = set()
                for slot in filter(None, slots):
                    tex = doc["textures"][slot["index"]]
                    used.add(next((e["source"] for e in tex.get("extensions", {}).values() if "source" in e), tex.get("source")))
                uv = accessor(doc, body, prim["attributes"]["TEXCOORD_0"])
                order = accessor(doc, body, prim["indices"]).astype(int).ravel()
                for i in used:
                    key, ext = keys[i]
                    if key not in masks:
                        with Image.open(f"{img}/{key}.{ext}") as pic:
                            masks[key] = Image.new("L", pic.size)
                    draw = ImageDraw.Draw(masks[key])
                    corners = uv[order].reshape(-1, 3, 2) * np.array(masks[key].size)
                    for tri in corners.reshape(-1, 6).tolist():
                        draw.polygon(tri, fill=255)
    for key, mask in masks.items():
        mask.save(f"{img}/masks/{key}.png")
    print(len(masks), "masks")


if __name__ == "__main__":
    main(*sys.argv[1:])
