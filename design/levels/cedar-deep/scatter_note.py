"""Dopo una modifica al layout: annota in scatter_base.json le differenze di terreni battuti e oggetti
rispetto al layout precedente, cosi' la semina del bosco non si rimescola (vedi ScatterHistory).

Uso: python3 scatter_note.py <layout_precedente.json>
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "scatter_base.json")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _note(base, added, removed, key_added, key_removed):
    for item in added:
        if item in base.setdefault(key_removed, []):
            base[key_removed].remove(item)
        else:
            base.setdefault(key_added, []).append(item)
    for item in removed:
        if item in base.setdefault(key_added, []):
            base[key_added].remove(item)
        else:
            base[key_removed].append(item)


def main():
    old, new, base = _read(sys.argv[1]), _read(os.path.join(HERE, "cedar_deep_layout.json")), _read(BASE)
    for key, later, dropped, of in (
        ("trodden", "trodden_later", "trodden_dropped", list),
        ("objects", "objects_later", "objects_dropped", lambda o: [o["x"], o["z"]]),
    ):
        was, now = [of(i) for i in old[key]], [of(i) for i in new[key]]
        _note(base, [i for i in now if i not in was], [i for i in was if i not in now], later, dropped)
    for name, path in old["paths"].items():
        if new["paths"].get(name) != path:
            base.setdefault("paths", {}).setdefault(name, path)
    with open(BASE, "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False)
    print({k: len(v) for k, v in base.items() if isinstance(v, list)})


if __name__ == "__main__":
    main()
