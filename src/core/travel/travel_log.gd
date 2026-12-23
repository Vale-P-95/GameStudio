## What Wren knows of the roads and refuges (D-062): the refuges she has read at, with the spot
## where she rested, and the stretches of road she has walked, per land scene.
## Saved under "travel" by GameSession.
class_name TravelLog
extends RefCounted

## Land scene path -> refuge id -> spot (Vector3).
var _refuges: Dictionary = {}
## Land scene path -> stretch id -> true.
var _roads: Dictionary = {}


## Records that Wren has read at refuge `id` of `land`, standing at `spot`.
func note_refuge(land: String, id: String, spot: Vector3) -> void:
	if not _refuges.has(land):
		_refuges[land] = {}
	_refuges[land][id] = spot


## The refuges read, as dictionaries {land, id, spot}, in the order they were first read.
func refuges() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for land: String in _refuges:
		for id: String in _refuges[land]:
			out.append({"land": land, "id": id, "spot": _refuges[land][id]})
	return out


## Records a walked stretch of road of `land`.
func learn(land: String, stretch_id: String) -> void:
	if not _roads.has(land):
		_roads[land] = {}
	_roads[land][stretch_id] = true


## True when the stretch has been walked before.
func knows(land: String, stretch_id: String) -> bool:
	return _roads.has(land) and _roads[land].has(stretch_id)


## Save provider.
func save_state() -> Dictionary:
	var refuge_state := {}
	for land: String in _refuges:
		refuge_state[land] = {}
		for id: String in _refuges[land]:
			var at: Vector3 = _refuges[land][id]
			refuge_state[land][id] = [at.x, at.y, at.z]
	var road_state := {}
	for land: String in _roads:
		road_state[land] = _roads[land].keys()
	return {"refuges": refuge_state, "roads": road_state}


## Save provider.
func load_state(state: Dictionary) -> void:
	_refuges = {}
	_roads = {}
	var refuge_state: Dictionary = state.get("refuges", {})
	for land: String in refuge_state:
		for id: String in refuge_state[land]:
			var at: Array = refuge_state[land][id]
			note_refuge(land, id, Vector3(float(at[0]), float(at[1]), float(at[2])))
	var road_state: Dictionary = state.get("roads", {})
	for land: String in road_state:
		for id: Variant in road_state[land]:
			learn(land, String(id))
