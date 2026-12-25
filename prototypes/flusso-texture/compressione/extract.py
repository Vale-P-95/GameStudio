#!/usr/bin/env python3
# PROTOTYPE - NOT FOR PRODUCTION
"""Pulls the sample pictures out of the git-lfs store into a folder outside the repo.

Never checks anything out: `git cat-file` gives the pointer, the pointer gives the object path,
and GLBs are parsed here only. Usage: extract.py <repo> <out folder>
Writes <out>/<id>.<ext> and <out>/manifest.json.
"""
import collections
import hashlib
import json
import os
import struct
import subprocess
import sys

A = "assets/art/3d/"
E = A + "environments/"
SAMPLE = [
    E + "cedar_deep/cedar_mature/cedar_mature.glb",
    E + "cedar_deep/cedar_mature/cedar_mature_LOD1.glb",
    E + "cedar_deep/cedar_mature/cedar_mature_LOD2.glb",
    E + "cedar_deep/cedar_tree_platform/cedar_tree_platform.glb",
    E + "cedar_deep/cedar_tree_platform/cedar_tree_platform_LOD1.glb",
    E + "cedar_deep/cedar_tree_platform/cedar_tree_platform_LOD2.glb",
    E + "cedar_deep/cedar_deep_fallen_log/cedar_deep_fallen_log.glb",
    E + "cedar_deep/cedar_deep_boulders/cedar_deep_boulders_LOD1.glb",
    E + "cedar_deep/cedar_timber_hall/cedar_timber_hall.glb",
    E + "eight_vales/eight_vales_pine/eight_vales_pine.glb",
    E + "eight_vales/eight_vales_pine/eight_vales_pine_LOD1.glb",
    E + "eight_vales/eight_vales_stone_lantern/eight_vales_stone_lantern.glb",
    E + "landing/landing_stilt_house/landing_stilt_house_LOD1.glb",
    E + "landing/landing_stilt_house/landing_stilt_house_LOD2.glb",
    E + "landing/landing_lantern_tower/landing_lantern_tower.glb",
    E + "landing/landing_reed_boat/landing_reed_boat_LOD2.glb",
    E + "hollow_plains/hollow_plains_cart/hollow_plains_cart.glb",
    E + "hollow_plains/hollow_plains_well/hollow_plains_well.glb",
    E + "stillmere/stillmere_alder_a/stillmere_alder_a_LOD1.glb",
    A + "weapons/hero/wpn_hero_crossbow.glb",
    A + "weapons/hero/wpn_hero_maul.glb",
    A + "weapons/hero/wpn_hero_serpent_blade.glb",
    A + "characters/wren/accessories/acc_horn_lantern.glb",
    A + "characters/wren/outfits/wren_outfit_water.glb",
    A + "characters/wren/outfits/wren_outfit_cedar.glb",
]
KIT = E + "hollow_plains/hp_house_kit/"
VILLAGE = E + "hollow_plains/hp_village_kit/"
STONE = E + "scrivenhold/limestone/scrivenhold_limestone_"
SENTINA = E + "sentina/textures/sentina_"
LOOSE = {
    KIT + "hp_house_kit_albedo.png": "colour",
    KIT + "hp_house_kit_normal.png": "normal",
    KIT + "hp_house_kit_orm.png": "ao+mr",
    KIT + "hp_grain_albedo.png": "colour",
    KIT + "hp_grain_normal.png": "normal",
    VILLAGE + "hp_village_kit_albedo.png": "colour",
    VILLAGE + "hp_village_kit_glow.png": "emission",
    STONE + "albedo.webp": "colour",
    STONE + "normal.webp": "normal",
    SENTINA + "rock.jpg": "colour",
    SENTINA + "rock_normal.jpg": "normal",
    SENTINA + "wood.jpg": "colour",
    SENTINA + "wood_normal.jpg": "normal",
}
EXT = {"image/png": "png", "image/webp": "webp", "image/jpeg": "jpg"}


def blob(repo: str, path: str) -> bytes | None:
    data = subprocess.run(["git", "-C", repo, "show", f"HEAD:{path}"], capture_output=True).stdout
    if data.startswith(b"version https://git-lfs"):
        oid = data.split(b"sha256:")[1].split()[0].decode()
        store = f"{repo}/.git/lfs/objects/{oid[:2]}/{oid[2:4]}/{oid}"
        if not os.path.exists(store):
            return None
        with open(store, "rb") as handle:
            return handle.read()
    return data or None


def glb_images(data: bytes):
    """Yields (name, role, extension, bytes) of the embedded pictures."""
    size = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + size])
    body = data[20 + size + 8:]
    roles = collections.defaultdict(set)

    def note(owner: dict, key: str, role: str) -> None:
        if key not in owner:
            return
        tex = doc["textures"][owner[key]["index"]]
        source = tex.get("source")
        for ext in tex.get("extensions", {}).values():
            source = ext.get("source", source)
        roles[source].add(role)

    for mat in doc.get("materials", []):
        pbr = mat.get("pbrMetallicRoughness", {})
        note(pbr, "baseColorTexture", "colour" if mat.get("alphaMode", "OPAQUE") == "OPAQUE" else "colour_alpha")
        note(pbr, "metallicRoughnessTexture", "mr")
        note(mat, "normalTexture", "normal")
        note(mat, "occlusionTexture", "ao")
        note(mat, "emissiveTexture", "emission")
    for i, image in enumerate(doc.get("images", [])):
        view = doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        yield image.get("name", str(i)), "+".join(sorted(roles[i])), EXT[image["mimeType"]], body[start:start + view["byteLength"]]


def main() -> None:
    repo, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    manifest = []

    def keep(source: str, name: str, role: str, ext: str, data: bytes) -> None:
        digest = hashlib.sha256(data).hexdigest()[:12]
        file = f"{digest}.{ext}"
        with open(f"{out}/{file}", "wb") as handle:
            handle.write(data)
        manifest.append({"source": source, "name": name, "role": role, "file": file, "bytes": len(data)})

    for path in SAMPLE:
        data = blob(repo, path)
        if data is None:
            print("missing object:", path)
            continue
        for item in glb_images(data):
            keep(path, *item)
    for path, role in LOOSE.items():
        data = blob(repo, path)
        if data is None:
            print("missing object:", path)
            continue
        name, ext = os.path.basename(path).rsplit(".", 1)
        keep(path, name, role, ext, data)
    with open(f"{out}/manifest.json", "w") as handle:
        json.dump(manifest, handle, indent=1)
    print(len(manifest), "pictures,", len({m["file"] for m in manifest}), "different")


if __name__ == "__main__":
    main()
