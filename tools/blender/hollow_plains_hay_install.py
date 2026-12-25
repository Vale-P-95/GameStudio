"""Rifa' le piante e la paglia delle Pianure e le importa nel gioco senza importare tutto il progetto:
pagliaio, balle, covone (village_kit/late_plains_hay.py), girasoli secchi e paglia sparsa (hollow_plains_dettagli.py),
le tre varianti del girasole (flora/hollow_plains.py, senza ridipingere l'atlante). Nessuna texture nuova.
Uso: python3 tools/blender/hollow_plains_hay_install.py
"""
import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
LAND = ROOT / "assets/art/3d/environments/hollow_plains"
TREES = ROOT / "assets/art/3d/environments/trees"
HAY = ["haystack", "hay_bale_a", "hay_bale_b", "sheaf"]
DETAILS = ["dried_sunflowers", "straw_pile"]
FLOWERS = ["sunflower_plains_a", "sunflower_plains_b", "sunflower_plains_c"]
FLORA = """
import sys
sys.path.insert(0, sys.argv[1])
import hollow_plains as h
for name in sys.argv[3:]:
    build, height = h.PLANTS[name]
    h.export(f"tree_{name}", sys.argv[2], h.LAYOUT, height, build)
"""


def run(*args):
    done = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(done.stderr[-3000:])


def main():
    files = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        run(ROOT / "tools/blender/village_kit/build.py", LAND / "hp_house_kit", tmp / "kit", *HAY)
        run(ROOT / "tools/blender/hollow_plains_dettagli.py", tmp / "details", *DETAILS)
        run("-c", FLORA, ROOT / "tools/blender/flora", tmp / "flora", *FLOWERS)
        for names, source in ((HAY, tmp / "kit/hollow_plains"), (DETAILS, tmp / "details")):
            for name in names:
                for glb in sorted((source / name).glob("*.glb")):
                    files.append(pathlib.Path(shutil.copy(glb, LAND / name)))
        for one in sorted((tmp / "flora").glob("tree_*")):
            to = pathlib.Path(shutil.copy(one, TREES))
            if to.suffix == ".glb":
                files.append(to)
        fresh = json.loads((tmp / "details/dettagli_stats.json").read_text())
        path = LAND / "dettagli_stats.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), **fresh}, indent=1))
    spec = importlib.util.spec_from_file_location("kit_install", ROOT / "tools/blender/village_kit/install.py")
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    kit.godot_import(files)
    print(f"installati {len(files)} modelli")


if __name__ == "__main__":
    main()
