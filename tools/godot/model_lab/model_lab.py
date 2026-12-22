#!/usr/bin/env python3
"""Does Godot show the model as Blender does? The check to run before every merge of a 3D model.

  python3 tools/godot/model_lab/model_lab.py <model.glb | res://path.glb> --out <folder>
      [--focus X Y Z --size M] [--yaws 0,40] [--project <Godot project>] [--lights-only]
      [--concept camere.json] [--night]

1. Renders the model alone in Blender and in Godot (Forward+, the renderer of the game), with the
   same camera and the same neutral light, and measures how far apart they are.
2. Renders it in the light of the game: morning, noon in the shade, sunset.
3. Writes confronto.jpg, tre_luci.jpg and misure.json in the output folder.

With --concept (cameras measured on the concept, as head_from_base/camere.json) it also renders
godot_concept_<n>.png with the camera, scale and light of the concept: the only fair comparison.
With --night, godot_night_*.png: nothing on the model may glow in the dark.

Exit code 1 when a measure is over its limit. The numbers say where to look; a person looks.
Default framing: the whole model. --focus and --size are in metres, glTF axes (Y up, face to +Z).
"""

import argparse
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
PIXELS = 1000
LIGHTS = ["morning", "noon_shade", "sunset"]
PRESETS = "res://src/levels/stillmere/data/stillmere_light_presets.json"
# Limits, out of 255. Calibrated on Wren's head (README.md): Forward+ passes, Compatibility fails.
LIMITS = {"media": 16.0, "macchie": 42.0}


def bounds(path):
    """Box of the whole model from the accessors of the GLB (rest pose, nodes at the origin)."""
    data = Path(path).read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    gltf = json.loads(data[20 : 20 + size])
    low, high = np.full(3, np.inf), np.full(3, -np.inf)
    for mesh in gltf["meshes"]:
        for part in mesh["primitives"]:
            box = gltf["accessors"][part["attributes"]["POSITION"]]
            low, high = np.minimum(low, box["min"]), np.maximum(high, box["max"])
    return low, high


def load(path):
    return Image.open(path).convert("RGB")


def measure(blender_path, godot_path):
    """Distances on the model, out of 255.

    media: mean distance. macchie: worst patches once the overall tint is removed (shadow blobs,
    burnt skin). Crumbs of the texture import are too small to show here: pad_textures.py stops them.
    """
    raw = Image.open(blender_path).convert("RGBA")
    # Away from the outline: a pixel of silhouette is not a difference of shading.
    solid = np.asarray(raw.getchannel("A").filter(ImageFilter.MinFilter(9))) > 250
    a = np.asarray(raw.convert("RGB"), np.float32)
    b = np.asarray(load(godot_path), np.float32)
    delta = b - a
    mean = float(np.abs(delta[solid]).mean())
    tint = np.median(delta[solid], 0)
    tile = 20
    count = PIXELS // tile
    weight = solid.reshape(count, tile, count, tile).sum((1, 3))
    rest = ((delta - tint) * solid[..., None]).reshape(count, tile, count, tile, 3).sum((1, 3))
    patch = np.abs(rest / np.maximum(weight, 1)[..., None]).mean(-1)
    worst = float(np.percentile(patch[weight > tile * tile * 0.6], 98))
    return {"media": round(mean, 1), "macchie": round(worst, 1), "tinta": tint.round(1).tolist()}


def sheet(rows, path):
    side = 700
    page = Image.new("RGB", (side * max(map(len, rows)), side * len(rows)))
    for y, row in enumerate(rows):
        for x, name in enumerate(row):
            page.paste(load(name).resize((side, side), Image.LANCZOS), (x * side, y * side))
    page.save(path, quality=93)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("model")
    parser.add_argument("--out", required=True)
    parser.add_argument("--focus", nargs=3, type=float)
    parser.add_argument("--size", type=float)
    parser.add_argument("--yaws", default="0,40")
    parser.add_argument("--project", default=str(HERE.parents[2]))
    parser.add_argument("--presets", default=PRESETS)
    parser.add_argument("--blender", default=os.environ.get("BLENDER", "blender"))
    parser.add_argument("--lights-only", action="store_true", help="skip the Blender comparison")
    parser.add_argument("--concept", help="cameras measured on the concept views")
    parser.add_argument("--night", action="store_true", help="also at 23:00")
    args = parser.parse_args()

    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    file = args.model.replace("res://", args.project.rstrip("/") + "/")
    file = str(Path(file).resolve())
    low, high = bounds(file)
    yaws = [float(v) for v in args.yaws.split(",")]
    job = {
        "model": args.model if args.model.startswith("res://") else file,
        "file": file,
        "out": str(out),
        "focus": args.focus or ((low + high) / 2).tolist(),
        "size": args.size or float((high - low).max() * 1.1),
        "yaws": yaws,
        "pixels": PIXELS,
        "presets": args.presets,
        "lights": [*([] if args.lights_only else ["neutral"]), *LIGHTS, *(["night"] if args.night else [])],
    }
    if args.concept:
        cameras = json.loads(Path(args.concept).read_text())
        job["concept"] = {"scale": cameras["scale"], "views": cameras["views"]}
    note = out / "job.json"
    note.write_text(json.dumps(job, indent=1))
    for old in out.glob("godot_*.png"):
        old.unlink()

    script = "res://tools/godot/model_lab/model_lab.gd"
    subprocess.run(
        [str(HERE / "godot_forward.sh"), "--path", args.project, "-s", script, "--", str(note)],
        check=True, stdout=subprocess.DEVNULL, env={**os.environ, "SCREEN": f"{PIXELS}x{PIXELS}"},
    )
    names = [int(v) for v in yaws]
    sheet([[out / f"godot_{light}_{v}.png" for light in LIGHTS] for v in names], out / "tre_luci.jpg")
    if args.lights_only:
        return 0
    subprocess.run(
        [args.blender, "-b", "--python-exit-code", "1", "--python",
         str(HERE / "model_lab_blender.py"), "--", str(note)],
        check=True, stdout=subprocess.DEVNULL,
    )
    pairs = {v: (out / f"blender_neutral_{v}.png", out / f"godot_neutral_{v}.png") for v in names}
    sheet([[pair[side] for pair in pairs.values()] for side in (0, 1)], out / "confronto.jpg")
    report, failed = {}, False
    for v, pair in pairs.items():
        report[v] = measure(*pair)
        over = [key for key, limit in LIMITS.items() if report[v][key] > limit]
        failed = failed or bool(over)
        print(f"MODEL_LAB vista {v}: {report[v]} {'OLTRE ' + ', '.join(over) if over else 'ok'}")
    (out / "misure.json").write_text(json.dumps({"limiti": LIMITS, "viste": report}, indent=1))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
