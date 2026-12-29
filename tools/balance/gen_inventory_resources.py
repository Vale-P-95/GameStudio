#!/usr/bin/env python3
"""Writes the material and consumable .tres files from armi-oggetti.json.

Numbers come from the JSON; the English names shown in game live here.
Run from the repository root: python3 tools/balance/gen_inventory_resources.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "design/mechanics/data/armi-oggetti.json"
NAMES = {
    "ash_wood": "Ash wood", "oak_wood": "Oak wood", "reed": "Reeds", "rush": "Rushes",
    "leather": "Leather", "iron": "Iron", "waxed_thread": "Waxed thread",
    "hide_glue": "Hide glue", "rope": "Rope", "beeswax": "Beeswax", "honey": "Honey", "dried_food": "Dried meat and fish", "lead": "Lead",
    "heron_feather": "Heron feather", "clay": "Clay", "river_stone": "River stones",
    "linen": "Bandage linen", "herbs": "Healing herbs", "common_ink": "Common ink",
    "paper": "Paper", "pitch": "Pitch", "cedar_resin": "Cedar resin", "ox_bone": "Ox bone",
    "ox_horn": "Ox horn", "hemp": "Hemp", "copper": "Copper", "tar": "Tar",
    "sinew": "Sinew", "steel": "Steel", "linden_wood": "Linden wood",
    "bandage": "Bandage", "herbal_remedy": "Herbal remedy", "smoke_pouch": "Smoke pouch",
    "clay_shot": "Clay shot", "colour_ball": "Colour balls", "lure": "Bait",
    "offering": "Tale offering", "snare_kit": "Snare kit", "warming_broth": "Hot broth",
    "barbed_bolt": "Barbed bolts",
    "tidewort": "Tidewort", "limpetwort": "Limpetwort", "harbour_holly": "Harbour holly",
}


def resource(script_class: str, script: str, lines: list[str]) -> str:
    head = f'[gd_resource type="Resource" script_class="{script_class}" format=3]\n\n'
    head += f'[ext_resource type="Script" path="res://src/data/inventory/{script}" id="1"]\n\n'
    return head + "[resource]\nscript = ExtResource(\"1\")\n" + "\n".join(lines) + "\n"


def main() -> None:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    for item in data["materials"]:
        how = 1 if item["how"] == "acquisto" else 0
        lines = [
            f'id = &"{item["id"]}"',
            f'display_name = "{NAMES[item["id"]]}"',
            "max_stack = 9999",
            f'land = {item["land"]}',
            f"how = {how}",
        ]
        path = ROOT / f'src/resources/materials/{item["id"]}.tres'
        path.write_text(resource("MaterialData", "material_data.gd", lines), encoding="utf-8")
    for item in data["consumables"]:
        text = item["refill"]
        refill = 0 if text.startswith("gratis") else 2 if text.startswith("acquisto") else 1
        base, top = item["kit_limit"]
        recipe = item["recipe"] if isinstance(item["recipe"], dict) else {}
        entries = ", ".join(f'&"{key}": {value}' for key, value in recipe.items())
        lines = [
            f'id = &"{item["id"]}"',
            f'display_name = "{NAMES[item["id"]]}"',
            "kind = 1",
            f"max_stack = {top}",
            f"kit_base = {base}",
            f"kit_max = {top}",
            f"refill = {refill}",
            f"recipe = Dictionary[StringName, int]({{{entries}}})",
            f'land = {item["land"]}',
        ]
        path = ROOT / f'src/resources/consumables/{item["id"]}.tres'
        path.write_text(resource("ConsumableData", "consumable_data.gd", lines), encoding="utf-8")
    print(f'{len(data["materials"])} materials, {len(data["consumables"])} consumables')


if __name__ == "__main__":
    main()
