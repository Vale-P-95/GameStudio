#!/usr/bin/env python3
"""Generates the Bestiary page resources from the encounter data.

Reads an encounter file (lines, routes, reveals, loose notes) and writes one
BestiaryPage .tres per creature plus a catalog into src/resources/bestiary/.
Tales and curator notes come from the TEXTS table below (sources:
design/narrative/vertical-slice-script.md and act2-cedar-deep-script.md,
"Bestiary pages", and design/bestiary/bestiario.md for creatures the scripts
do not cover yet).

Usage: python3 tools/scripts/gen_bestiary_pages.py            (both sets)
       python3 tools/scripts/gen_bestiary_pages.py slice      (one set)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SETS = {
    "slice": (ROOT / "design/mechanics/data/incontri-slice.json", "slice_catalog.tres"),
    "cedar_deep": (ROOT / "design/mechanics/data/incontri-cedar-deep.json", "cedar_deep_catalog.tres"),
}
OUT = ROOT / "src/resources/bestiary"
CATEGORY = {"appearance": 0, "place": 1, "habit": 2, "fear_respect": 3, "tale": 4}
KIND = {"seen": 0, "heard": 1}
ROUTE = {"observe": 0, "deduce": 1, "fight": 2, "listen": 3}
WARDENS = {"tarantasio", "humbaba"}
NAMES = {"hodag": "Hodag", "kappa": "Kappa", "tarantasio": "Tarantasio", "leshy": "Leshy", "squonk": "Squonk",
         "curupira": "Curupira", "basajaun": "Basajaun", "humbaba": "Ḫumbaba",
         "sasabonsam": "Sasabonsam"}
TEXTS = {
    "sasabonsam": {
        "tales": [("whole", "", "The hunters tell of the thing that waits without moving on the branches. When a man passes below, two hairy legs come down and take him with their hooks. It lifts him into the leaves, and nobody sees him again. So whoever enters the deep forest looks up.")],
        "curator": "Sasabonsam: forest being of Akan folklore, in Ghana and the lands around it. He sits in the tallest trees with his long legs hanging and takes with his hooked feet the hunters who pass below. The tales kept people out of the deep forest on the days when it had to rest.",
    },
    "hodag": {
        "tales": [("whole", "", "A beast of the wooded marsh, horned and spined, foul-smelling and loud. It hides near the cut woods and frightens the woodcutters without ever coming close. A timber merchant swore he had caught one and showed it at a fair, behind a curtain, where it moved and bellowed and many paid to look. Later he owned that it was a trick. By then nobody cared. The hodag had been told too many times to stop being true.")],
        "curator": "Hodag: lumberjack folklore of northern Wisconsin, made famous by Eugene Shepard's staged capture near Rhinelander (1893-1896), later admitted to be a hoax.",
    },
    "kappa": {
        "tales": [("whole", "", "A spirit of rivers, ponds and fords. Once it was a killer: it drowned people and dragged horses and oxen under. Now it is more mischief than malice. A farmer saw one hauling his horse into the river. The horse hauled the kappa to the stable instead, and the farmer tore off its arm. The kappa wept and begged for it. In return it swore to do no more harm and gave him the recipe for a medicine. People still leave cucumbers in the stream.")],
        "curator": "Kappa: river spirit of Japanese folklore. The bow, the water dish, the cucumbers and the bone-setting medicine recipe come from Edo-period tales.",
    },
    "tarantasio": {
        "tales": [
            ("boatmen", "The boatmen", "For centuries the dragon held the lake and the land around it. A knight came for glory and killed it, and his house has carried a serpent on its crest ever since. After, the lake sank away, and great bones are still shown in a shrine."),
            ("gran", "Gran", "For centuries the dragon held the lake and the land around it. A holy man came down to help the boatmen and stopped it. After, the lake sank away, and great bones are still shown in a shrine."),
        ],
        "curator": "Tarantasio: dragon of Lake Gerundo in Lombard legend, whose breath brought fever; linked to the Visconti serpent and to Saint Christopher. The lake was drained over the Middle Ages.",
    },
    "leshy": {
        "tales": [("whole", "", "Lord of the forest, keeper of trees and wild animals. Man-shaped, pale or greenish, bearded with grass and moss, tall as the trees or small as a blade of grass. He wears his clothes the wrong way round and casts no shadow. He makes travellers walk in circles. In autumn he goes under the ground until spring. A hunter who left no offering walked in circles all day, until he remembered old advice, turned his clothes inside out, and saw the path again.")],
        "curator": "Leshy: forest spirit of Slavic folklore. The offerings of bread and salt and the clothes turned inside out to break his spell are recorded across Russian and Belarusian village lore.",
    },
    "squonk": {
        "tales": [("whole", "", "A small shy animal of the cold fir woods, always unhappy. Its skin fits badly and hangs loose, covered in warts. It goes out only at dusk so as not to be seen, and leaves a trail of tears. A hunter followed the trail, shut it in a sack and set off home. The sack grew light. Inside were only tears and bubbles.")],
        "curator": "Squonk: a 'fearsome critter' of lumberjack folklore in the hemlock forests of Pennsylvania, written down by William T. Cox in Fearsome Creatures of the Lumberwoods (1910).",
    },
    "curupira": {
        "tales": [("whole", "", "A guardian spirit of the great forest, small and wild-haired, with feet turned backwards so that its tracks lead the wrong way. It whistles like a forest bird and calls in human voices to draw hunters off the path. The old ones feared it and left feathers and arrows to calm it. Later hunters left tobacco and drink for its favour. Who hunts with respect comes home. Who takes too much is lost for good.")],
        "curator": "Curupira: forest guardian of Brazilian folklore, of Tupi origin, first described by the Jesuit José de Anchieta in 1560. Its backward feet and its fondness for tobacco offerings are part of the oldest accounts.",
    },
    "basajaun": {
        "tales": [("whole", "", "The lord of the wood: a giant covered in long hair, who lives in the mountain forests and caves and moves unseen. He watches over the flocks, and cries out to warn the herders before a storm or a wolf, and the sheep shake their bells when he is near. Once only the basajaunak knew how to sow wheat and work iron. A clever man went to their cave, tricked them, and ran off with the seeds and the secrets of the crafts. Since then people know how to work the land.")],
        "curator": "Basajaun: the 'lord of the forest' of Basque mythology, guardian of flocks and keeper of the crafts that a man stole from him, recorded by José Miguel de Barandiarán.",
    },
    "humbaba": {
        "tales": [("whole", "", "The keeper of the great cedar forest, a man of the mountain with a strange and dreadful face. \u201cHis voice is the flood, his word is fire, his breath is death.\u201d He was set there to guard the trees and to frighten people, and he watches without rest. Seven splendours wrap him like armour, and he lives with his seven sons. A king and his companion entered the forest for fame and for the wood. They overcame him: the king struck his neck, the companion finished him, and they killed the sons. Those who had set the keeper there were angry, and the companion was doomed to die.")],
        "curator": "\u1e2aumbaba (Huwawa): guardian of the Cedar Forest in Mesopotamian myth, set there by Enlil. Gilgamesh and Enkidu kill him in the Epic of Gilgamesh (tablet V); the seven auras and the curse on Enkidu come from the Sumerian and Babylonian versions.",
    },
}


def q(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def page_tres(enc: dict) -> str:
    cid = enc["id"]
    scripts = [("page", "res://src/data/bestiary/bestiary_page.gd"), ("line", "res://src/data/page_line_data.gd"),
               ("route", "res://src/data/bestiary/discovery_route.gd"), ("note", "res://src/data/bestiary/note_data.gd"),
               ("tale", "res://src/data/bestiary/tale_version.gd")]
    out = ['[gd_resource type="Resource" script_class="BestiaryPage" format=3]', ""]
    for sid, path in scripts:
        out.append(f'[ext_resource type="Script" path="{path}" id="{sid}"]')
    out.append("")
    notes, line_ids, tale_ids = [], [], []
    seen_notes = set()
    for ln in enc["lines"]:
        route_ids = []
        for i, r in enumerate(ln["routes"]):
            rid = f"route_{ln['id']}_{i}"
            route_ids.append(rid)
            out.append(f'[sub_resource type="Resource" id="{rid}"]')
            out.append('script = ExtResource("route")')
            out.append(f"kind = {ROUTE[r['type']]}")
            key = r.get("clue") or r.get("source") or ""
            if r["type"] == "fight":
                key = r["event"] + (":" + r["part"] if r.get("part") else "") + (":" + str(r["phase"]) if r.get("phase") else "")
            if key:
                out.append(f"key = &{q(key)}")
            if r["type"] == "deduce":
                out.append(f"note_a = &{q(r['notes'][0])}")
                out.append(f"note_b = &{q(r['notes'][1])}")
            if r.get("where") or r.get("detail"):
                out.append(f"where = {q(r.get('where') or r.get('detail'))}")
            out.append("")
            if r["type"] == "observe" and r["clue"] not in seen_notes:
                seen_notes.add(r["clue"])
                notes.append((r["clue"], r.get("where", "")))
        lid = f"line_{ln['id']}"
        line_ids.append(lid)
        out.append(f'[sub_resource type="Resource" id="{lid}"]')
        out.append('script = ExtResource("line")')
        out.append(f"id = &{q(ln['id'])}")
        out.append(f"text = {q(ln['text'])}")
        out.append(f"category = {CATEGORY[ln['category']]}")
        out.append(f"kind = {KIND[ln['kind']]}")
        out.append('routes = Array[ExtResource("route")]([' + ", ".join(f'SubResource("{r}")' for r in route_ids) + "])")
        out.append("reveals = Array[StringName]([" + ", ".join(f"&{q(v)}" for v in ln["reveals"]) + "])")
        if ln.get("by_choice"):
            out.append("by_choice = true")
        out.append("")
    for n in enc.get("notes", []):
        if n["id"] not in seen_notes:
            seen_notes.add(n["id"])
            notes.append((n["id"], n.get("where", "")))
    note_ids = []
    for nid, text in notes:
        sid = f"note_{nid}"
        note_ids.append(sid)
        out += [f'[sub_resource type="Resource" id="{sid}"]', 'script = ExtResource("note")', f"id = &{q(nid)}", f"text = {q(text)}", ""]
    for tid, teller, text in TEXTS[cid]["tales"]:
        sid = f"tale_{tid}"
        tale_ids.append(sid)
        out += [f'[sub_resource type="Resource" id="{sid}"]', 'script = ExtResource("tale")', f"id = &{q(tid)}", f"teller = {q(teller)}", f"text = {q(text)}", ""]
    out += ["[resource]", 'script = ExtResource("page")', f"creature_id = &{q(cid)}", f"display_name = {q(NAMES[cid])}"]
    if cid in WARDENS:
        out.append("warden = true")
    out.append(f"as_found = {q(enc['page_as_found'])}")
    out.append('lines = Array[ExtResource("line")]([' + ", ".join(f'SubResource("{x}")' for x in line_ids) + "])")
    out.append('notes = Array[ExtResource("note")]([' + ", ".join(f'SubResource("{x}")' for x in note_ids) + "])")
    out.append('tale_versions = Array[ExtResource("tale")]([' + ", ".join(f'SubResource("{x}")' for x in tale_ids) + "])")
    out.append(f"curator_note = {q(TEXTS[cid]['curator'])}")
    return "\n".join(out) + "\n"


def write_set(data_path: Path, catalog_name: str) -> None:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    ids = []
    for enc in data["encounters"]:
        if enc["id"] not in TEXTS:
            continue
        (OUT / f"page_{enc['id']}.tres").write_text(page_tres(enc), encoding="utf-8")
        ids.append(enc["id"])
    cat = ['[gd_resource type="Resource" script_class="BestiaryCatalog" format=3]', "",
           '[ext_resource type="Script" path="res://src/data/bestiary/bestiary_catalog.gd" id="catalog"]',
           '[ext_resource type="Script" path="res://src/data/bestiary/bestiary_page.gd" id="page"]']
    for cid in ids:
        cat.append(f'[ext_resource type="Resource" path="res://src/resources/bestiary/page_{cid}.tres" id="p_{cid}"]')
    cat += ["", "[resource]", 'script = ExtResource("catalog")',
            'pages = Array[ExtResource("page")]([' + ", ".join(f'ExtResource("p_{c}")' for c in ids) + "])"]
    (OUT / catalog_name).write_text("\n".join(cat) + "\n", encoding="utf-8")
    print(f"{catalog_name}:", ", ".join(ids))


def main() -> None:
    names = sys.argv[1:] or list(SETS)
    for name in names:
        write_set(*SETS[name])


if __name__ == "__main__":
    main()
