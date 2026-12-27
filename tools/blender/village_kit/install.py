"""Costruisce pezzi del kit, li copia nella cartella della terra, li importa in Godot e li iscrive nel catalogo del livello.

Uso:  python tools/blender/village_kit/install.py [--kind '{"visible_to": 300, "steps": [18, 45]}'] nome [nome...]
Piu' processi insieme non si pestano: ognuno ha la sua cartella d'uscita e un progetto Godot temporaneo, il catalogo si scrive sotto lucchetto.
I campi del catalogo gia' presenti restano; misure e porte si rileggono dal modello. Godot si cerca in $GODOT o nel PATH.
"""
import argparse
import fcntl
import glob
import json
import os
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
KIT = ROOT / "assets/art/3d/environments/hollow_plains/hp_house_kit"
LANDS = {"forest": "cedar_deep", "coast": "narrows", "mountain": "eight_vales", "floe": "floe", "marsh": "stillmere", "hold": "scrivenhold"}


def linked_images(glb):
    raw = glb.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    return [glb.parent / im["uri"] for im in json.loads(raw[20:20 + size]).get("images", []) if "uri" in im]


def godot_import(files):
    """Importa i file in un progetto temporaneo e riporta i risultati nella cache di questo progetto."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "project.godot").write_text('config_version=5\n[application]\nconfig/name="kit"\nconfig/features=PackedStringArray("4.7", "Forward Plus")\n')
        wanted = set(files)
        for f in files:
            if f.suffix == ".glb":
                wanted |= {pathlib.Path(os.path.normpath(p)) for p in linked_images(f)}
        for f in wanted:
            for one in (f, pathlib.Path(str(f) + ".import")):
                if one.exists():
                    to = tmp / one.relative_to(ROOT)
                    to.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(one, to)
        subprocess.run([os.environ.get("GODOT") or shutil.which("godot") or os.path.expanduser("~/bin/godot"), "--headless", "--path", str(tmp), "--import"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600, check=False)
        for f in files:
            done = glob.glob(f"{tmp}/.godot/imported/{glob.escape(f.name)}-*")
            if not done:
                raise SystemExit(f"non importato: {f}")
            for one in done:
                shutil.copy(one, ROOT / ".godot/imported")
            shutil.copy(tmp / (str(f.relative_to(ROOT)) + ".import"), str(f) + ".import")


def catalogue(name, stats, extra):
    land = LANDS[name.split("_")[0]]
    path = ROOT / f"src/levels/{land}/data/{land}_objects.json"
    if not path.exists():
        return
    with open(path, "r+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        text = f.read()
        data = json.loads(text)
        e = data["kinds"].get(name) or {"kit": name, "shape": "", "size": [], "collide": "kit", "visible_to": 200, "shadow": True, "steps": [18, 45]}
        w, d, h = stats["misure"]
        e["size"] = [w, h, d]
        if stats.get("porte"):
            e["doors"] = [{"file": pathlib.Path(d["file"]).stem, "at": [round(d["pos"][0], 3), round(d["pos"][2], 3), round(-d["pos"][1], 3)], "yaw": d["rot_z"], "width": d["largh"], "open": d["apri"]} for d in stats["porte"]]
        e.update(extra)
        data["kinds"][name] = e
        rows = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in data["kinds"].items())
        f.seek(0)
        f.truncate()
        f.write('{\n "source": ' + json.dumps(data["source"], ensure_ascii=False) + ',\n "kinds": {\n' + rows + "\n }\n}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--kind", default="{}", help="campi del catalogo da fissare, in JSON")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as out:
        log = subprocess.run([sys.executable, str(ROOT / "tools/blender/village_kit/build.py"), str(KIT), out, *a.names], capture_output=True, text=True)
        print("\n".join(line for line in log.stdout.splitlines() if line.startswith(("EDIFICIO", "LATE", "OK"))))
        if log.returncode:
            raise SystemExit(log.stderr[-3000:])
        stats = json.loads((pathlib.Path(out) / f"stats/{a.names[0]}.json").read_text())
        files = []
        for name in a.names:
            if name not in stats:
                raise SystemExit(f"il kit non conosce {name}")
            land = LANDS[name.split("_")[0]]
            to = ROOT / f"assets/art/3d/environments/{land}/{name}"
            to.mkdir(parents=True, exist_ok=True)
            for glb in sorted(pathlib.Path(out, land, name).glob("*.glb")):
                shutil.copy(glb, to)
                files.append(to / glb.name)
        godot_import(files)
        for name in a.names:
            catalogue(name, stats[name], json.loads(a.kind))
    print("installati:", *a.names)


if __name__ == "__main__":
    main()
