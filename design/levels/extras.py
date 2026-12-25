"""Aggiunte tematiche ai livelli: ogni tema sta in un file proprio, `<terra>/extra_<tema>.py`, e il generatore della terra le unisce in coda.

Un file extra puo' definire:
  REMOVE = [(pezzo, x, z)]                    toglie l'oggetto di quel tipo piu' vicino al punto (entro 1,5 m)
  MOVE = [((pezzo, x, z), dict(x=, z=, ...))] cambia i campi dell'oggetto; con x o z nuovi la quota va data, se serve
  CLEAR = [(x, z, raggio)]                    radura: niente alberi e cespugli seminati nel cerchio (si aggiunge a `trodden`)
  LAMPS, SMOKES, FIRES, PAVED = [...]                nel formato della terra
  objects(ground) -> [dict(k=, x=, z=, yaw=, zone=, y=, s=)]
Se nella cartella c'e' `placed.json` (pezzi posati a mano prima degli extra) entra per primo: {remove: [[pezzo, x, z]], add: {objects, lamps, ...}}.
Un pezzo tolto o spostato che non si trova ferma il generatore: cosi' una correzione vecchia non resta appesa.
"""
import importlib.util
import json
import math
import pathlib


def load(folder):
    out = []
    for path in sorted(pathlib.Path(folder).glob("extra_*.py")):
        spec = importlib.util.spec_from_file_location(path.stem, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        out.append(module)
    return out


def _find(items, kind, x, z, name):
    near = [(math.hypot(o["x"] - x, o["z"] - z), i) for i, o in enumerate(items) if o["k"] == kind]
    if not near or min(near)[0] > 1.5:
        raise SystemExit(f"{name}: {kind} vicino a ({x}, {z}) non c'e'")
    return min(near)[1]


def apply(folder, data, ground):
    """Applica tutti gli extra della cartella a `data` (il dizionario del livello), sul posto."""
    items = data["objects"]
    by_hand = pathlib.Path(folder) / "placed.json"
    if by_hand.exists():
        placed = json.loads(by_hand.read_text(encoding="utf-8"))
        for kind, x, z in placed["remove"]:
            items.pop(_find(items, kind, x, z, by_hand.name))
        for key, more in placed["add"].items():
            data[key] = data[key] + more if key != "objects" else data[key]
        items += placed["add"]["objects"]
    for module in load(folder):
        name = module.__name__
        for kind, x, z in getattr(module, "REMOVE", []):
            items.pop(_find(items, kind, x, z, name))
        for (kind, x, z), change in getattr(module, "MOVE", []):
            items[_find(items, kind, x, z, name)].update(change)
        if hasattr(module, "objects"):
            items += module.objects(ground)
        data["trodden"] = data["trodden"] + [list(c) for c in getattr(module, "CLEAR", [])]
        for key in ("lamps", "smokes", "fires", "paved"):
            if hasattr(module, key.upper()):
                data[key] = data[key] + [list(v) for v in getattr(module, key.upper())]
