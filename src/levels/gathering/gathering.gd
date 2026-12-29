## The gathering points of a land, read from JSON (id, item, count, x, z). The
## height comes from the terrain, so the points follow it when the levels
## change; a row with `y` stands on a floor of its own. Taken points grow back at
## a rest; picking goes straight into the Stores.
class_name Gathering
extends Node3D

## Which sound each material makes when it is picked up, and how many takes it has.
const PICK_SOUND := "res://audio/sfx/sfx_pick_%s_%02d.wav"
const PICK_KINDS := {
	&"reed": "reed",
	&"rush": "reed",
	&"ash_wood": "wood",
	&"oak_wood": "wood",
	&"river_stone": "stone",
	&"clay": "stone",
}
const TAKES := {"herb": 4, "reed": 4, "wood": 2, "stone": 2}

var points: Array[GatherPoint] = []
var _pick := AudioStreamPlayer.new()


func _init() -> void:
	_pick.name = "Pick"
	_pick.bus = &"SFX"
	add_child(_pick)


## Builds the points of `path`. `ground` returns the height at (x, z).
func build(path: String, ground: Callable, water_level: float, player_layer: int) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	for row: Dictionary in data.get("points", []):
		var point := GatherPoint.create(
			StringName(row["item"]), int(row["count"]), player_layer, row.get("model", "")
		)
		point.name = row["id"]
		var x := float(row["x"])
		var z := float(row["z"])
		# `y` puts a point on a floor above the ground (a granary, a loft).
		var height := float(row["y"]) if row.has("y") else maxf(ground.call(x, z), water_level)
		point.position = Vector3(x, height, z)
		add_child(point)
		points.append(point)


## The point `body` can pick from now, or null.
func in_reach(body: Node3D) -> GatherPoint:
	for point in points:
		if not point.taken and point.overlaps_body(body):
			return point
	return null


## Display name of what a point gives, in the current language.
static func item_name(point: GatherPoint, catalog: ItemCatalog) -> String:
	var material := catalog.get_material(point.item_id)
	if material != null:
		return TranslationServer.translate(material.display_name)
	var consumable := catalog.get_consumable(point.item_id)
	if consumable == null:
		return String(point.item_id)
	return TranslationServer.translate(consumable.display_name)


## Puts the point's yield, `times` over, in the stores. False if already taken.
func collect(point: GatherPoint, stores: Stores, catalog: ItemCatalog, times: int = 1) -> bool:
	if point.taken:
		return false
	var consumable := catalog.get_consumable(point.item_id)
	if consumable != null:
		stores.add_consumable(consumable, point.count * times)
	else:
		stores.add_material(point.item_id, point.count * times)
	point.set_taken(true)
	_play_pick(point.item_id)
	return true


## Herbs, feathers and offerings rustle like herbs.
func _play_pick(item: StringName) -> void:
	var kind: String = PICK_KINDS.get(item, "herb")
	var takes := AudioStreamRandomizer.new()
	for take in TAKES[kind]:
		takes.add_stream(-1, load(PICK_SOUND % [kind, take + 1]))
	_pick.stream = takes
	if _pick.is_inside_tree():
		_pick.play()


func regrow() -> void:
	for point in points:
		point.set_taken(false)
