## What the ground of the harbour is made of, for the sound of the steps. The whole layout is one
## body with a shape for each piece, so the piece under her feet tells: by its own name in
## data/porto_suoni.json where the grass or the gravel covers the rock, else by its material.
class_name HarbourFloors
extends RefCounted

## The slope her body walks on over the steps of a stair is called this and the name of the stair.
const SLOPE := "piano di "
## How far over and under her feet the ground is looked for (m).
const OVER := 0.4
const UNDER := 0.6

var _by_piece: Dictionary[String, String] = {}
var _named: Dictionary = {}


## `pieces` is the list of the layout ("pezzi"), `said` the "passi" of data/porto_suoni.json.
func _init(pieces: Array, said: Dictionary) -> void:
	_named = said["pezzi"]
	var materials: Dictionary = said["materiali"]
	for piece: Dictionary in pieces:
		if piece.has("materiale"):
			_by_piece[piece["nome"]] = materials.get(piece["materiale"], "stone")


## The floor called `shape`, which may carry the number Godot gives to a name already taken.
func of(shape: String) -> String:
	var piece := shape.rstrip("0123456789").trim_prefix(SLOPE)
	if _by_piece.has(shape) and not _named.has(piece):
		piece = shape
	for start: String in _named:
		if piece.begins_with(start):
			return _named[start]
	return _by_piece.get(piece, "stone")


## The floor under `at`, or "" with nothing there.
func under(space: PhysicsDirectSpaceState3D, at: Vector3, mask: int) -> String:
	var query := PhysicsRayQueryParameters3D.create(
		at + Vector3.UP * OVER, at + Vector3.DOWN * UNDER, mask
	)
	query.hit_from_inside = false
	var hit := space.intersect_ray(query)
	if hit.is_empty():
		return ""
	var body := hit["collider"] as CollisionObject3D
	if body == null:
		return ""
	if body.has_meta(&"floor"):
		return String(body.get_meta(&"floor"))
	var shape := body.shape_owner_get_owner(body.shape_find_owner(hit["shape"])) as Node
	return of(String(shape.name)) if shape != null else ""
