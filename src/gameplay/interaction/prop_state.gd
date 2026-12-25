## What Wren has changed among the loose objects of the world: the ones taken
## and where the moved ones were left. Saved by GameSession under "props".
class_name PropState
extends RefCounted
const SaveRead := preload("res://src/core/save/save_read.gd")

var taken: Dictionary[String, bool] = {}
## Key -> [x, y, z, rx, ry, rz] in the space of the prop's parent.
var moved: Dictionary[String, Array] = {}


## Stable name of a prop: its room (or the parent's name) and its own name.
static func key_of(prop: Node3D) -> String:
	var node := prop.get_parent()
	while node != null:
		if node.get("room_id") != null and node.get("room_id") != &"":
			return "%s/%s" % [node.get("room_id"), prop.name]
		node = node.get_parent()
	return "%s/%s" % [prop.get_parent().name, prop.name]


func take(prop: Node3D) -> void:
	var key := key_of(prop)
	taken[key] = true
	moved.erase(key)


func keep_place(prop: Node3D) -> void:
	var at := prop.position
	var turn := prop.rotation
	moved[key_of(prop)] = [at.x, at.y, at.z, turn.x, turn.y, turn.z]


## Applies what is remembered to `prop`. Returns false if it had been taken.
func apply(prop: Node3D) -> bool:
	var key := key_of(prop)
	if taken.has(key):
		return false
	if moved.has(key):
		var v := moved[key]
		prop.position = Vector3(v[0], v[1], v[2])
		prop.rotation = Vector3(v[3], v[4], v[5])
	return true


func save_state() -> Dictionary:
	return {"taken": taken.keys(), "moved": moved.duplicate()}


func load_state(state: Dictionary) -> void:
	taken.clear()
	for key in SaveRead.as_texts(state.get("taken")):
		taken[key] = true
	moved.clear()
	var places := SaveRead.as_dict(state.get("moved"))
	for key: Variant in places:
		var place := SaveRead.as_array(places[key])
		var numbers := place.filter(func(v: Variant) -> bool: return v is float or v is int)
		if place.size() == 6 and numbers.size() == 6:
			moved[str(key)] = place
