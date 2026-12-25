## Which sound a loose object makes, from its kind: one when it leaves its
## place and one when it comes back down. Files that are not there stay silent.
class_name PropSounds
extends RefCounted

const SFX := "res://audio/sfx/sfx_%s_%%02d.wav"
const WREN := "res://audio/wren/wren_%s_%%02d.wav"

## prop_kind -> [leaves its place, comes back down], as sound names.
const BY_KIND := {
	&"apple": ["prop_food", "prop_food"],
	&"ball": ["prop_cloth", "prop_cloth"],
	&"basket": ["prop_wicker", "prop_wicker"],
	&"bell": ["prop_metal_lift", "prop_metal_set"],
	&"book": ["page_turn", "book_close"],
	&"boots": ["prop_leather", "prop_leather"],
	&"bottle": ["prop_glass", "prop_glass"],
	&"bowl": ["prop_ceramic_lift", "prop_ceramic_set"],
	&"box": ["prop_wood_lift", "prop_wood_set"],
	&"broth": ["prop_ceramic_lift", "prop_ceramic_set"],
	&"bucket": ["prop_wood_lift", "prop_bucket_set"],
	&"candle": ["prop_wax", "prop_wax"],
	&"chart": ["page_turn", "page_turn"],
	&"chisel": ["prop_metal_lift", "prop_metal_set"],
	&"claylump": ["prop_food", "prop_food"],
	&"coil": ["prop_rope_lift", "prop_rope_set"],
	&"coins": ["prop_coins", "prop_coins"],
	&"cushion": ["prop_cloth", "prop_cloth"],
	&"dried": ["prop_food", "prop_food"],
	&"feather": ["prop_quill", "prop_quill"],
	&"folded": ["prop_cloth", "prop_cloth"],
	&"grapes": ["prop_food", "prop_food"],
	&"hat": ["prop_cloth", "prop_cloth"],
	&"herbs": ["pick_herb", "pick_herb"],
	&"honeypot": ["prop_ceramic_lift", "prop_ceramic_set"],
	&"ingot": ["prop_metal_lift", "prop_metal_set"],
	&"instrument": ["prop_wood_lift", "prop_wood_set"],
	&"jar": ["prop_ceramic_lift", "prop_ceramic_set"],
	&"jug": ["prop_ceramic_lift", "prop_ceramic_set"],
	&"keepsake": ["prop_wood_lift", "prop_wood_set"],
	&"key": ["prop_key", "prop_key"],
	&"knife": ["prop_metal_lift", "prop_metal_set"],
	&"lantern": ["prop_metal_lift", "prop_metal_set"],
	&"linen": ["prop_cloth", "prop_cloth"],
	&"loaf": ["prop_food", "prop_food"],
	&"logs": ["pick_wood", "pick_wood"],
	&"mallet": ["prop_wood_lift", "prop_wood_set"],
	&"mortar": ["pick_stone", "pick_stone"],
	&"papers": ["page_turn", "page_turn"],
	&"picture": ["prop_wood_lift", "prop_wood_set"],
	&"plate": ["prop_ceramic_lift", "prop_ceramic_set"],
	&"quill": ["prop_quill", "prop_quill"],
	&"rag": ["prop_cloth", "prop_cloth"],
	&"remedy": ["prop_glass", "prop_glass"],
	&"resin": ["prop_wax", "prop_wax"],
	&"sack": ["prop_cloth", "prop_cloth"],
	&"scoop": ["prop_wood_lift", "prop_wood_set"],
	&"sheets": ["page_turn", "page_turn"],
	&"shell": ["prop_ceramic_lift", "prop_ceramic_set"],
	&"spool": ["prop_wood_lift", "prop_wood_set"],
	&"spoon": ["prop_wood_lift", "prop_wood_set"],
	&"stool": ["prop_wood_lift", "prop_wood_set"],
	&"stub": ["prop_wax", "prop_wax"],
	&"tankard": ["prop_wood_lift", "prop_wood_set"],
	&"tool": ["prop_wood_lift", "prop_wood_set"],
	&"toy": ["prop_wood_lift", "prop_wood_set"],
	&"veg": ["prop_food", "prop_food"],
}
## Sounds that live with Wren's own, not with the world's.
const OF_WREN: Array[String] = ["page_turn", "book_close"]


## Path with one %02d for the take, "" for an unknown kind. `object_name` tells
## the pewter tankards from the wooden ones.
static func format_for(kind: StringName, object_name: String, down: bool) -> String:
	if not BY_KIND.has(kind):
		return ""
	var sound: String = BY_KIND[kind][int(down)]
	if kind == &"tankard" and object_name.begins_with("tankard_pewter"):
		sound = "prop_metal_set" if down else "prop_metal_lift"
	return (WREN if OF_WREN.has(sound) else SFX) % sound


static func play(parent: Node3D, body: Node3D, down := false) -> void:
	var kind := StringName(body.get_meta(&"prop_kind", &""))
	var format := format_for(kind, body.name, down)
	if format != "":
		Sfx.play_at(parent, body.global_position, format, 4.0)
