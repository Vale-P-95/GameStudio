"""Write the Weapon resources of the regional weapons (plates 49-75 and 80-81).

Usage: python make_regional_resources.py   (from the repository root)

Each weapon shows its own model and takes its numbers from the stock parts listed here, so
balance stays in src/resources/weapons/parts. Families whose .tres does not exist yet are
skipped: run it again once they are in. Edit these tables, not the .tres."""

import math
import os

OUT = "src/resources/weapons/regional"
SCENES = "src/gameplay/player/equipment/regional"
MODELS = "assets/art/3d/weapons/regional/wpn_%s.glb"
LANDS = {"stillmere": "Stillmere", "vales": "Eight Vales", "floe": "Floe"}
BINDING = {"stillmere": "waxed_cord", "vales": "iron_bands", "floe": "sinew_twist"}
# Lands with one weapon only, the prize of their hidden cache (land_uniques.py).
CACHE_LANDS = {"cedar": "Cedar Deep", "plains": "Hollow Plains", "narrows": "Narrows", "scrivenhold": "Scrivenhold"}
BINDING.update(cedar="glue_rope", plains="iron_bands", narrows="tarred_hemp", scrivenhold="leather_wrap")
# Haft by land when a weapon does not name one.
SHORT = {"stillmere": "short_oak", "vales": "short_oak", "floe": "bone_grip"}
LONG = {"stillmere": "oak_pole", "vales": "ash_pole", "floe": "ash_pole"}


def every(part):
    return dict.fromkeys((*LANDS, *CACHE_LANDS), part)


# weapon: (family, name, head, haft by land, start and end of the swing trail)
WEAPONS = {
    "capped_spear": ("pole", "iron-shod spear", "pitchfork", LONG, (0.75, 1.38)),
    "halberd": ("pole", "bill halberd", "billhook", LONG, (0.75, 1.40)),
    "pitchfork": ("pole", "hay fork", "pitchfork", LONG, (0.75, 1.42)),
    "reed_spear": ("pole", "reed spear", "pitchfork", every("reed_bundle"), (0.75, 1.38)),
    "boathook": ("pole", "boathook", "billhook", LONG, (0.75, 1.20)),
    "wrecker_pick": ("pole", "wrecker's pick", "billhook", LONG, (0.75, 1.20)),
    "warden_spear": ("pole", "warden's spear", "pitchfork", LONG, (0.75, 1.40)),
    "scale_cleaver": ("blade", "scaled cleaver", "serpent_blade", SHORT, (0.15, 0.70)),
    "reed_knife": ("blade", "cane blade", "reed_knife", SHORT, (0.12, 0.50)),
    "sickle": ("blade", "sickle", "sickle", SHORT, (0.12, 0.30)),
    "bone_knife": ("blade", "bone-hafted knife", "reed_knife", every("bone_grip"), (0.12, 0.40)),
    "cleaver": ("blade", "cleaver", "reed_knife", SHORT, (0.12, 0.35)),
    "beam_mallet": ("maul", "beam mallet", "binder_mallet", every("short_oak"), (0.25, 0.50)),
    "binders_mallet": ("maul", "binder's mallet", "binder_mallet", every("short_oak"), (0.25, 0.47)),
    "pestle": ("maul", "paper pestle", "paper_pestle", every("short_oak"), (0.22, 0.50)),
    "root_club": ("maul", "root club", "paper_pestle", every("oak_pole"), (0.25, 0.54)),
    "stone_hammer": ("maul", "stone hammer", "binder_mallet", every("oak_pole"), (0.25, 0.46)),
    "barrel_mallet": ("maul", "cask mallet", "binder_mallet", every("oak_pole"), (0.25, 0.48)),
    "threshing_bar": ("flail", "threshing flail", "threshing_bar", every("iron_chain"), (0.40, 0.80)),
    "spiked_ball": ("flail", "spiked flail", "chain_weight", every("iron_chain"), (0.40, 0.70)),
    "netted_stone": ("flail", "netted stone", "threshing_bar", every("hemp_rope"), (0.40, 0.68)),
    "bell_flail": ("flail", "bell flail", "threshing_bar", every("iron_chain"), (0.40, 0.64)),
    "triple_sticks": ("flail", "three-stick flail", "threshing_bar", every("hemp_rope"), (0.40, 0.64)),
    "harpoon": ("hook", "harpoon", "harpoon", every("hemp_rope"), (0.25, 0.65)),
    "reel_grapnel": ("hook", "reel grapnel", "grapnel", every("hemp_rope"), (0.20, 0.39)),
    "chain_hook": ("hook", "chain hook", "grapnel", every("iron_chain"), (0.20, 0.38)),
    "bone_hook": ("hook", "bone hook", "harpoon", every("hemp_rope"), (0.15, 0.30)),
    "anchor": ("hook", "boat anchor", "grapnel", every("hemp_rope"), (0.10, 0.36)),
    "twin_sickle": ("twin", "twin sickles", "needle_cutter", SHORT, (0.12, 0.31)),
    "awl": ("twin", "binder's awls", "binder_awl", SHORT, (0.10, 0.35)),
    "binding_knife": ("twin", "binder's knives", "needle_cutter", SHORT, (0.10, 0.35)),
    "needle": ("twin", "sail needles", "binder_awl", SHORT, (0.10, 0.36)),
    "cutter": ("twin", "wire cutters", "needle_cutter", SHORT, (0.10, 0.23)),
    "chisel": ("twin", "chisels", "binder_awl", SHORT, (0.10, 0.33)),
    "pruning_hook": ("twin", "pruning hooks", "needle_cutter", SHORT, (0.10, 0.31)),
    "corded_knife": ("twin", "corded knives", "binder_awl", SHORT, (0.10, 0.29)),
    "staff_sling": ("sling", "staff sling", "river_stone", every("forked_stick"), None),
    "strap_sling": ("sling", "strap sling", "river_stone", every("leather_strap"), None),
    "reed_sling": ("sling", "reed sling", "river_stone", every("leather_strap"), None),
    "shell_sling": ("sling", "shell sling", "river_stone", every("leather_strap"), None),
    "sack_sling": ("sling", "sack sling", "river_stone", every("leather_strap"), None),
    "longbow": ("shortbow", "tall bow", "hunting_arrow", every("cedar_limbs"), None),
    "recurve_bow": ("shortbow", "recurve bow", "hunting_arrow", every("cedar_limbs"), None),
    "wrapped_bow": ("shortbow", "wrapped bow", "hunting_arrow", every("cedar_limbs"), None),
    "horn_bow": ("shortbow", "horn bow", "hunting_arrow", every("cedar_limbs"), None),
    "dark_bow": ("shortbow", "dark bow", "hunting_arrow", every("cedar_limbs"), None),
    "hunting_crossbow": ("crossbow", "hunting crossbow", "hunting_bolt", every("hunting_stock"), None),
    "light_crossbow": ("crossbow", "light crossbow", "hunting_bolt", every("light_stock"), None),
    "linden_crossbow": ("crossbow", "linden crossbow", "hunting_bolt", every("light_stock"), None),
    "crank_crossbow": ("crossbow", "crank crossbow", "barbed_bolt", every("hunting_stock"), None),
    "carved_crossbow": ("crossbow", "carved crossbow", "hunting_bolt", every("hunting_stock"), None),
    "marking_maul": ("maul", "marking maul", "binder_mallet", every("oak_pole"), (0.58, 0.79)),
    "coulter_blade": ("blade", "coulter blade", "serpent_blade", every("short_oak"), (0.18, 0.75)),
    "line_caster": ("crossbow", "line-caster", "barbed_bolt", every("hunting_stock"), None),
    "parted_dividers": ("twin", "parted dividers", "needle_cutter", every("short_oak"), (0.08, 0.33)),
    "lever_crossbow": ("crossbow", "lever crossbow", "barbed_bolt", every("hunting_stock"), None),
}


HOLDER = MODELS % "%s_stow_frog"


def stow(turn, x, y, z=0.0):
    """Transform3D on the back: `turn` degrees about its outward axis, then moved (metres) across,
    away from the back and toward the foot of the rig's diagonal seat."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return "Transform3D(%.4g, 0, %.4g, 0, 1, 0, %.4g, 0, %.4g, %.4g, %.4g, %.4g)" % (c, s, -s, c, x, y, z)


# family: (pose on the back, height of the strap on the weapon, haft there / strap's own radius)
CARRIED = {
    "maul": (stow(0, 0, 0.0), 0.20, 1.0),
    # Head down, so that the chain hangs straight.
    "flail": (stow(180, 0, 0.0, -0.40), 0.18, 0.95),
    "hook": (stow(0, 0, 0.0), 0.02, 1.0),
    # Crossed over the small of the back, points down.
    "twin": (stow(-170, 0.083, 0.0, -0.177), 0.0, 0.95),
    "crossbow": (stow(0, 0, 0.02, 0.13), 0.22, 1.25),
}
# Too big for the pose of its family: the head lies flat behind the shoulder, clear of the hair.
OWN_POSE = {"marking_maul": stow(-10, 0.03, 0.03, 0.08)}
# Blades ride hilt up over the shoulder; the short ones sit lower, hilt at the scarf.
SHORT_BLADES = ("bone_knife", "cleaver", "reed_knife", "sickle")
# Models whose edge faces up in the hand: a quarter turn lays them flat on the coat.
FLAT = ("pole", "blade", "hook", "twin")

# One-off weapons (plates 80-81) exist in one land only.
ONLY = {"wrecker_pick": "floe", "warden_spear": "stillmere", "marking_maul": "cedar", "coulter_blade": "plains",
        "line_caster": "narrows", "parted_dividers": "scrivenhold"}
# Twin tools whose second half is another model: the file is <weapon>_off.glb.
PARTED = ("parted_dividers",)


def save(path, text):
    with open(path, "w") as f:
        f.write(text)


def bow_scene(name, land):
    path = "%s/%s.tscn" % (SCENES, name)
    save(path, """[gd_scene format=3]

[ext_resource type="Script" path="res://src/gameplay/player/equipment/bow_visual.gd" id="1_bow"]
[ext_resource type="PackedScene" path="res://%s" id="2_model"]
[ext_resource type="PackedScene" path="res://%s" id="3_arrow"]

[node name="Shortbow" type="Node3D"]
script = ExtResource("1_bow")
arrow_scene = ExtResource("3_arrow")

[node name="Model" parent="." instance=ExtResource("2_model")]
transform = Transform3D(1, 0, 0, 0, 0, -1, 0, 1, 0, 0, 0, 0)
""" % (MODELS % name, MODELS % (land + "_arrow_broad")))
    return path


# A chain hangs and lashes; the straps of a sling stay taut. Same SLING bones, other springs.
CHAIN = """stiffness = 0.12
drag = 0.06
weight = 1.2
pouch_length = 0.25
"""


def swing_scene(name, model, springs=""):
    path = "%s/%s_hand.tscn" % (SCENES, name)
    save(path, """[gd_scene format=3]

[ext_resource type="PackedScene" path="res://%s" id="1_model"]
[ext_resource type="Script" path="res://src/gameplay/player/equipment/sling_swing.gd" id="2_swing"]

[node name="Swing" type="Node3D"]
script = ExtResource("2_swing")
%s
[node name="Model" parent="." instance=ExtResource("1_model")]
""" % (model, springs))
    return path


def crossbow_scene(name, land):
    path = "%s/%s_hand.tscn" % (SCENES, name)
    save(path, """[gd_scene format=3]

[ext_resource type="Script" path="res://src/gameplay/player/equipment/crossbow_visual.gd" id="1_bow"]
[ext_resource type="PackedScene" path="res://%s" id="2_model"]
[ext_resource type="PackedScene" path="res://%s" id="3_bolt"]

[node name="Crossbow" type="Node3D"]
script = ExtResource("1_bow")
bolt_scene = ExtResource("3_bolt")

[node name="Model" parent="." instance=ExtResource("2_model")]
""" % (MODELS % name, MODELS % (land + "_bolt")))
    return path


def weapon(land, kind):
    family, label, head, hafts, trail = WEAPONS[kind]
    name = "%s_%s" % (land, kind)
    parts = "src/resources/weapons/parts/%s.tres"
    uses = [
        ("Script", "src/data/weapons/weapon.gd", None),
        ("Resource", "src/resources/weapons/families/%s.tres" % family, "family"),
        ("Resource", parts % ("head_" + head), "head"),
        ("Resource", parts % ("haft_" + hafts[land]), "haft"),
        ("Resource", parts % ("binding_" + BINDING[land]), "binding"),
        ("PackedScene", bow_scene(name, land) if family == "shortbow" else MODELS % name, "hero_scene"),
    ]
    if family in ("sling", "flail"):
        held = MODELS % (name + "_hand" if family == "sling" else name)
        uses.append(("PackedScene", swing_scene(name, held, CHAIN if family == "flail" else ""), "hand_scene"))
    if family == "crossbow":
        uses.append(("PackedScene", crossbow_scene(name, land), "hand_scene"))
    if kind in PARTED:
        uses.append(("PackedScene", MODELS % (name + "_off"), "off_hand_scene"))
    if family in CARRIED:
        uses.append(("PackedScene", HOLDER % land, "stow_holder"))
    lines = ['[gd_resource type="Resource" script_class="Weapon" format=3]', ""]
    # Models go by path, so that the numbers do not pull the textures in memory (LazyScene).
    for i, (kind_, path, _) in enumerate(uses, 1):
        assert os.path.exists(path), path
        if kind_ == "PackedScene":
            continue
        lines.append('[ext_resource type="%s" path="res://%s" id="%d"]' % (kind_, path, i))
    lines += ["", "[resource]", 'script = ExtResource("1")', 'display_name = "%s %s"' % ({**LANDS, **CACHE_LANDS}[land], label)]
    for i, (kind_, path, key) in enumerate(uses, 1):
        if kind_ == "PackedScene":
            lines.append('%s_path = "res://%s"' % (key, path))
        elif key:
            lines.append('%s = ExtResource("%d")' % (key, i))
    # The bench rebuilds the weapon from its parts once one of them changes.
    lines += ['hero_%s = ExtResource("%d")' % (key, i) for i, key in ((3, "head"), (4, "haft"), (5, "binding"))]
    if trail:
        lines.append("trail_span = Vector2(%s, %s)" % trail)
    if family in CARRIED:
        pose, at, wide = CARRIED[family]
        lines += ["stow_offset = " + OWN_POSE.get(kind, pose), "stow_holder_fit = Vector2(%s, %s)" % (at, wide)]
    if kind in SHORT_BLADES:
        lines.append("stow_offset = " + stow(0, 0, 0.0, 0.16))
    if family in FLAT or kind in OWN_POSE:
        lines.append("stow_roll_degrees = 90.0")
    if family == "crossbow":
        # Rail up in the hand. The second half turn leaves it on the back as it was.
        lines += ["hero_roll_degrees = 180.0", "stow_roll_degrees = 180.0"]
    save("%s/%s.tres" % (OUT, name), "\n".join(lines) + "\n")


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SCENES, exist_ok=True)
    made = 0
    for kind, (family, *_) in WEAPONS.items():
        if not os.path.exists("src/resources/weapons/families/%s.tres" % family):
            continue
        for land in (*LANDS, *CACHE_LANDS):
            if ONLY.get(kind, land if land in LANDS else None) == land:
                weapon(land, kind)
                made += 1
    print("WEAPONS", made)


if __name__ == "__main__":
    main()
