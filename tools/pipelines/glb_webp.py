"""Rewrite the images embedded in .glb files as WebP (EXT_texture_webp).

Run after the Blender export, on the final file only:

    python3 -I tools/pipelines/glb_webp.py model.glb [more.glb ...]

Colour and emissive maps are saved at quality 95 (alpha at 100). Normal, ORM and every
other map are saved lossless. Each lossless image is decoded again and compared pixel by
pixel before the file is replaced. An image is left as it was when WebP is not smaller.
External textures (URI) are not touched. Needs Pillow.
"""

import io
import json
import os
import struct
import sys

from PIL import Image

COLOR_QUALITY = 95


def read_glb(path):
    with open(path, "rb") as handle:
        data = handle.read()
    magic, _, _ = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF":
        raise ValueError(f"{path}: not a .glb file (Git LFS pointer?)")
    json_length = struct.unpack_from("<I", data, 12)[0]
    document = json.loads(data[20 : 20 + json_length])
    return document, data[28 + json_length :]


def color_images(document):
    """Indices of the images used only as colour or emissive maps."""
    color, data = set(), set()
    textures = document.get("textures", [])

    def source(info):
        texture = textures[info["index"]]
        webp = texture.get("extensions", {}).get("EXT_texture_webp")
        return webp["source"] if webp else texture["source"]

    def walk(node, key=""):
        if isinstance(node, dict):
            if "index" in node and key.endswith("Texture"):
                is_color = key in ("baseColorTexture", "emissiveTexture", "diffuseTexture")
                (color if is_color else data).add(source(node))
            for name, child in node.items():
                walk(child, name)
        elif isinstance(node, list):
            for child in node:
                walk(child, key)

    walk(document.get("materials", []))
    return color - data


def encode(raw, lossy):
    image = Image.open(io.BytesIO(raw))
    image.load()
    if image.mode not in ("RGB", "RGBA"):
        if image.mode.startswith("I"):
            return None  # 16-bit maps: WebP is 8-bit, keep the original.
        has_alpha = "A" in image.mode or "transparency" in image.info
        image = image.convert("RGBA" if has_alpha else "RGB")
    output = io.BytesIO()
    if lossy:
        image.save(output, "WEBP", quality=COLOR_QUALITY, alpha_quality=100, method=6)
    else:
        image.save(output, "WEBP", lossless=True, exact=True, method=4)
        output.seek(0)
        decoded = Image.open(output).convert(image.mode)
        if decoded.tobytes() != image.tobytes():
            raise ValueError("lossless round trip changed some pixels")
    return output.getvalue()


def convert(path):
    document, binary = read_glb(path)
    color = color_images(document)
    views = document.get("bufferViews", [])
    replaced = {}
    converted = set()
    for index, image in enumerate(document.get("images", [])):
        if "bufferView" not in image or image.get("mimeType") == "image/webp":
            continue
        view = views[image["bufferView"]]
        start = view.get("byteOffset", 0)
        raw = binary[start : start + view["byteLength"]]
        encoded = encode(raw, index in color)
        if encoded is None or len(encoded) >= len(raw):
            continue
        replaced[image["bufferView"]] = encoded
        image["mimeType"] = "image/webp"
        converted.add(index)
    if not converted:
        return None

    for texture in document.get("textures", []):
        if texture.get("source") in converted:
            source = texture.pop("source")
            texture.setdefault("extensions", {})["EXT_texture_webp"] = {"source": source}
    for key in ("extensionsUsed", "extensionsRequired"):
        document[key] = sorted(set(document.get(key, []) + ["EXT_texture_webp"]))

    output = bytearray()
    for index, view in enumerate(views):
        start = view.get("byteOffset", 0)
        chunk = replaced.get(index, binary[start : start + view["byteLength"]])
        output += b"\0" * (-len(output) % 4)
        view["byteOffset"] = len(output)
        view["byteLength"] = len(chunk)
        output += chunk
    output += b"\0" * (-len(output) % 4)
    document["buffers"][0]["byteLength"] = len(output)

    text = json.dumps(document, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    temporary = path + ".tmp"
    with open(temporary, "wb") as handle:
        handle.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(output)))
        handle.write(struct.pack("<I4s", len(text), b"JSON") + text)
        handle.write(struct.pack("<I4s", len(output), b"BIN\0") + output)
    before = os.path.getsize(path)
    os.replace(temporary, path)
    return before, os.path.getsize(path)


def main(paths):
    if not paths:
        print(__doc__)
        return 2
    for path in paths:
        result = convert(path)
        if result is None:
            print(f"{path}: unchanged")
        else:
            print(f"{path}: {result[0] / 1e6:.1f} -> {result[1] / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
