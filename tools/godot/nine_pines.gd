## Nine pines of the harbour and what would stand in their place: a trial, to be seen and measured
## before anything is chosen. The game does not use it. Where the trees stand is written by
## `semina_alberi.py prova`; the numbers are those of the map shown to Valerio.
class_name NinePines
extends RefCounted

const FOLDER := "res://tools/godot/nove_pini/"
const PINES: Dictionary[int, Vector2] = {
	2: Vector2(-23.8, -51.4),
	5: Vector2(-20.6, -59.6),
	7: Vector2(45.8, -28.6),
	9: Vector2(49.0, -64.0),
	11: Vector2(71.0, -63.0),
	13: Vector2(78.0, -63.2),
	16: Vector2(80.0, -56.0),
	17: Vector2(75.0, -55.2),
	18: Vector2(86.5, -56.0),
}
const PINE_NODES: Array[NodePath] = [^"HarbourShore/Pines", ^"PinetaAlberi"]
## A pine stands where the map says, give or take this much (m).
const NEAR := 0.4
## What the new trees take from the full trees already in the harbour.
const LIKE: Array[StringName] = [
	&"trunk_radius", &"library", &"until", &"earth_material", &"fallen", &"fallen_until", &"room"
]

## The nine pines away.
var felled := false:
	set(value):
		felled = value
		_show()
## The new trees in their place.
var planted := false:
	set(value):
		planted = value
		_show()
## Both together, as it would be.
var swapped := false:
	set(value):
		swapped = value
		felled = value
		planted = value
## How many of the nine were found.
var found := 0

var _pines: Array[MeshInstance3D] = []
var _under: Array[MeshInstance3D] = []
var _trees: TrialTrees
## The grass among their roots.
var _tufts: ShorePlants


func _init(level: Node3D) -> void:
	var pines: Array[Node] = []
	for path in PINE_NODES:
		pines.append_array(level.get_node(path).find_children("*", "MeshInstance3D", false, false))
	for spot: Vector2 in PINES.values():
		var here := _standing_at(pines, spot, NEAR)
		found += 1 if here.size() >= ShorePlants.LEVELS else 0
		_pines.append_array(here)
	_trees = TrialTrees.new()
	_trees.name = "NinePines"
	var full := level.get_node(^"HarbourShore/TrialTrees") as TrialTrees
	for what in LIKE:
		_trees.set(what, full.get(what))
	_trees.planting = load(FOLDER + "harbour_trial_trees.tres")
	_trees.feet = load(FOLDER + "harbour_trial_feet.tres")
	# What grows where a trunk would stand.
	var low: Array[Node] = []
	for plants in level.find_children("*", "", true, false):
		if plants is ShorePlants and plants is not TrialTrees and not _holds_pines(level, plants):
			low.append_array(plants.find_children("*", "MeshInstance3D", false, false))
	for place in _trees.planting.places:
		var spot := Vector2(place.origin.x, place.origin.z)
		_under.append_array(_standing_at(low, spot, full.room))
	var grass := level.get_node(^"HarbourShore/TrialTufts") as ShorePlants
	_tufts = ShorePlants.new()
	_tufts.name = "NinePinesTufts"
	_tufts.library = grass.library
	_tufts.until = grass.until
	_tufts.planting = load(FOLDER + "harbour_trial_tufts.tres")
	for new: Node in [_trees, _tufts]:
		level.get_node(^"HarbourShore").add_child(new)
	_show()


static func _holds_pines(level: Node3D, plants: Node) -> bool:
	return PINE_NODES.any(func(path: NodePath) -> bool: return level.get_node(path) == plants)


static func _standing_at(among: Array[Node], spot: Vector2, near: float) -> Array[MeshInstance3D]:
	var here: Array[MeshInstance3D] = []
	for drawn: MeshInstance3D in among:
		var at := drawn.global_position
		if Vector2(at.x, at.z).distance_to(spot) < near:
			here.append(drawn)
	return here


func _show() -> void:
	# Without their mesh, because the shadows lent between levels already use `visible`.
	for pine in _pines:
		_hide(pine, felled)
	for plant in _under:
		_hide(plant, planted)
	_trees.visible = planted
	_tufts.visible = planted


static func _hide(drawn: MeshInstance3D, away: bool) -> void:
	if away == drawn.has_meta(&"away"):
		return
	if away:
		drawn.set_meta(&"away", drawn.mesh)
		drawn.mesh = null
	else:
		drawn.mesh = drawn.get_meta(&"away")
		drawn.remove_meta(&"away")
