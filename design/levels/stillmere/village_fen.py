"""Acqua bassa sotto le palafitte di Stillmere Landing (tavola 05-stillmere-palafitte).

Il borgo sta su una piana 0,9 m sopra il lago: MarshPools vi scava canali e pozze profondi 0,36 m, che
si guadano. Case, passerelle e pontili hanno pali lunghi 2 m e restano dove sono; sotto ogni altro
oggetto, reperto, animale di cortile e strada resta un piede asciutto, scritto qui come `dry`.

Uso: python3 design/levels/stillmere/village_fen.py   (riscrive pools.fens in stillmere_dressing.json;
da rilanciare quando si spostano gli oggetti del borgo)
"""

import json
import pathlib
import struct

ROOT = pathlib.Path(__file__).resolve().parents[3]
DATA = ROOT / "src/levels/stillmere/data"
KIT = ROOT / "assets/art/3d/environments"
AREA = [-262, 26, -164, 150]
# Pali che scendono almeno a 1,2 m sotto il piano: l'acqua ci passa sotto.
STILT_DEPTH = 1.2
MARGIN = 0.5
SPEC = {"seed": 505, "depth": 0.36, "rise": 0.0, "metres": 19, "wet": 0.72, "path": 1.8,
        "fade": 3.2, "flat_up_to": 1.4, "poi": 2.0}


def bounds(piece):
    """Minimo y e mezza larghezza del pezzo, dal suo GLB."""
    path = next(KIT.glob(f"*/{piece}/{piece}.glb"), None)
    if path is None:
        return 0.0, 1.5
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    doc = json.loads(raw[20:20 + size])
    boxes = [doc["accessors"][p["attributes"]["POSITION"]] for m in doc["meshes"] for p in m["primitives"]]
    low = min(b["min"][1] for b in boxes)
    wide = max(max(abs(b[k][i]) for i in (0, 2)) for b in boxes for k in ("min", "max"))
    return low, wide


def inside(x, z):
    return AREA[0] <= x <= AREA[2] and AREA[1] <= z <= AREA[3]


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def dry_spots():
    spots = []
    for p in load("stillmere_levels.json")["pieces"]:
        if not inside(p["x"], p["z"]):
            continue
        low, wide = bounds(p["piece"])
        # Un'ombrella di chioma o un letto di canne non chiede terra sotto tutta la sua larghezza.
        if "alder" in p["piece"] or "willow" in p["piece"]:
            wide = 1.2
        if "reed_bed" in p["piece"] or "reed_boat" in p["piece"] or low <= -STILT_DEPTH:
            continue
        spots.append([round(p["x"], 1), round(p["z"], 1), round(wide * p.get("sy", 1.0) + MARGIN, 1)])
    spots += [[i["x"], i["z"], 1.0] for i in load("stillmere_collectibles.json")["items"] if inside(i["x"], i["z"])]
    spots += [[i["x"], i["z"], 1.5] for i in load("stillmere_gathering.json")["points"] if inside(i["x"], i["z"])]
    spots += [[i["x"], i["z"], 3.0] for i in load("stillmere_landing.json")["props"]
              if inside(i["x"], i["z"]) and "boat" not in i["id"]]
    wild = next((ROOT / "src").rglob("stillmere_wildlife.json"))
    spots += [[g["x"], g["z"], g["r"]] for g in json.loads(wild.read_text(encoding="utf-8"))["groups"]
              if g["kind"] == "hen" and inside(g["x"], g["z"])]
    return spots


def main():
    path = DATA / "stillmere_dressing.json"
    rules = json.loads(path.read_text(encoding="utf-8"))
    fen = dict(SPEC, areas=[AREA], dry=dry_spots())
    rules["pools"]["fens"] = [fen]
    # Il file tiene una regola per riga: si riscrive soltanto quella delle pozze.
    lines = path.read_text(encoding="utf-8").split("\n")
    row = next(i for i, line in enumerate(lines) if line.startswith('  "pools": '))
    lines[row] = f'  "pools": {json.dumps(rules["pools"])},'
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"village_fen: {len(fen['dry'])} piedi asciutti")


if __name__ == "__main__":
    main()
