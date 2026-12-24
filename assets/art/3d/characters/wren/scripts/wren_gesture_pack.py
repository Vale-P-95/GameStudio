"""Carve Wren's draw/stow gestures into their own small animation library.

Usage: python wren_gesture_pack.py <generated_pack.glb> <combat_pack.glb> <out.glb>

<generated_pack.glb> is the full output of wren_blade_combat.py (the version
with video_gesture()). Only the gestures are kept, and the armed end of the
blade ones is eased onto the guard of the combat pack the game ships, so that the
handover between the two libraries does not pop.
"""

import json
import struct
import sys

import numpy as np

KEEP = ("Draw_Back", "Stow_Back", "Draw_Pole", "Stow_Pole", "Draw_Bow", "Stow_Bow", "Draw_Hip")
GUARDED = ("Draw_Back", "Stow_Back")  # the pole is carried at ease, not in guard
GUARD = "Blade_Guard_Loop"
EASE = 0.3  # seconds blended between the gesture and the shipped guard
FLOAT = 5126
WIDTH = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read(path):
    data = open(path, "rb").read()
    size = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20 : 20 + size]), data[28 + size :]


def accessor(doc, blob, index):
    acc = doc["accessors"][index]
    view = doc["bufferViews"][acc["bufferView"]]
    assert acc["componentType"] == FLOAT and "byteStride" not in view
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    width = WIDTH[acc["type"]]
    out = np.frombuffer(blob, np.float32, acc["count"] * width, start)
    return out.reshape(acc["count"], width).copy()


def first_pose(doc, blob, name):
    """(bone, path) -> value at the first key of a clip."""
    anim = next(a for a in doc["animations"] if a["name"] == name)
    pose = {}
    for channel in anim["channels"]:
        bone = doc["nodes"][channel["target"]["node"]]["name"]
        output = anim["samplers"][channel["sampler"]]["output"]
        pose[bone, channel["target"]["path"]] = accessor(doc, blob, output)[0]
    return pose


def eased(times, values, guard, is_draw, is_rotation):
    """Blend the armed end of the gesture into the guard value."""
    distance = times[-1] - times if is_draw else times - times[0]
    k = np.clip(1.0 - distance / EASE, 0.0, 1.0)
    k = (k * k * (3.0 - 2.0 * k))[:, None]
    target = np.broadcast_to(guard, values.shape).copy()
    if is_rotation:
        target[np.sum(target * values, axis=1) < 0] *= -1
    out = values + (target - values) * k
    if is_rotation:
        out /= np.linalg.norm(out, axis=1, keepdims=True)
    return out


def main(generated_path, combat_path, out_path):
    doc, blob = read(generated_path)
    guard = first_pose(*read(combat_path), GUARD)
    out_blob = bytearray()
    views, accessors = [], []

    def add(data, kind):
        raw = np.ascontiguousarray(data, np.float32)
        views.append({"buffer": 0, "byteOffset": len(out_blob), "byteLength": raw.nbytes})
        out_blob.extend(raw.tobytes())
        acc = {"bufferView": len(views) - 1, "componentType": FLOAT, "count": len(raw), "type": kind}
        if kind == "SCALAR":
            acc.update(min=[float(raw.min())], max=[float(raw.max())])
        accessors.append(acc)
        return len(accessors) - 1

    animations = []
    for name in KEEP:
        anim = next(a for a in doc["animations"] if a["name"] == name)
        samplers, channels = [], []
        for channel in anim["channels"]:
            sampler = anim["samplers"][channel["sampler"]]
            bone = doc["nodes"][channel["target"]["node"]]["name"]
            path = channel["target"]["path"]
            times = accessor(doc, blob, sampler["input"])[:, 0]
            values = accessor(doc, blob, sampler["output"])
            if name in GUARDED and (bone, path) in guard and len(times) == len(values):
                values = eased(times, values, guard[bone, path], name.startswith("Draw"), path == "rotation")
            kind = doc["accessors"][sampler["output"]]["type"]
            channels.append({"sampler": len(samplers), "target": channel["target"]})
            samplers.append(
                {"input": add(times[:, None], "SCALAR"), "output": add(values, kind),
                 "interpolation": sampler.get("interpolation", "LINEAR")}
            )
        animations.append({"name": name, "channels": channels, "samplers": samplers})

    for skin in doc.get("skins", []):
        matrices = accessor(doc, blob, skin["inverseBindMatrices"])
        skin["inverseBindMatrices"] = add(matrices, "MAT4")
    assert "meshes" not in doc and "images" not in doc, "expected an armature-only pack"
    doc.update(animations=animations, accessors=accessors, bufferViews=views,
               buffers=[{"byteLength": len(out_blob)}])
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    out_blob += b"\0" * (-len(out_blob) % 4)
    with open(out_path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(out_blob)))
        f.write(struct.pack("<I4s", len(text), b"JSON") + text)
        f.write(struct.pack("<I4s", len(out_blob), b"BIN\0") + bytes(out_blob))


if __name__ == "__main__":
    main(*sys.argv[1:4])
