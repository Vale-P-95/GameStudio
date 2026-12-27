"""PROTOTYPE - NOT FOR PRODUCTION
Copies the game models of the checks, with their textures, from the Git LFS objects of this disk (no
network): prendi_modelli.py <repository> <folder>. Keeps the folders of the repository."""
import json, os, re, shutil, struct, sys

HOME = "assets/art/3d/"
MODELS = """environments/hollow_plains/interiors/furniture/bucket.glb
environments/hollow_plains/field_rocks/field_rocks_LOD1.glb
environments/hollow_plains/jar_rope/jar_rope.glb
environments/hollow_plains/jar_rope/jar_rope_LOD1.glb
environments/hollow_plains/fallen_trunk/fallen_trunk.glb
environments/hollow_plains/fallen_trunk/fallen_trunk_LOD1.glb
environments/scrivenhold/hold_mill_wheel/hold_mill_wheel.glb
environments/scrivenhold/hold_handcart/hold_handcart.glb
environments/cedar_deep/forest_boundary_rock/forest_boundary_rock.glb
environments/scrivenhold/hold_mill_cottage_a/hold_mill_cottage_a.glb
characters/wren/char_wren_v01.glb""".split()


def take(repository, name, folder):
    path = os.path.join(repository, HOME, name)
    if os.path.getsize(path) < 1024:
        found = re.search(rb"sha256:(\w+)", open(path, "rb").read())
        if found:
            oid = found[1].decode()
            path = f"{repository}/.git/lfs/objects/{oid[:2]}/{oid[2:4]}/{oid}"
    to = os.path.join(folder, name)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    if not os.path.exists(path):
        print("missing on this disk:", name)
        return None
    shutil.copyfile(path, to)
    return to


repository, folder = sys.argv[1:3]
images = set()
for model in MODELS:
    copy = take(repository, model, folder)
    if copy is None:
        continue
    with open(copy, "rb") as file:
        file.read(12)
        size, _ = struct.unpack("<II", file.read(8))
        for image in json.loads(file.read(size)).get("images", []):
            if "uri" in image:
                images.add(os.path.normpath(os.path.join(os.path.dirname(model), image["uri"])))
for image in sorted(images):
    take(repository, image, folder)
