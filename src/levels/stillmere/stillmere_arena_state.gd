## Holds the changeable state of the Stillmere arenas (design doc 4.5, D-042).
## Today it drives the three inkwells: `alive` while the creature roams,
## `quiet` once it is bound to its page. Later it also takes reed density,
## water level and wrecks for the return to Stillmere (chapter 8).
class_name StillmereArenaState
extends Node

signal inkwell_changed(inkwell_id: String, state: StringName)

const SaveRead := preload("res://src/core/save/save_read.gd")
const ALIVE := &"alive"
const QUIET := &"quiet"

var _states: Dictionary[String, StringName] = {}


## Sets the state of one inkwell (`S06i`, `S08f` or `S10i`).
func set_inkwell_state(inkwell_id: String, state: StringName) -> void:
	if _states.get(inkwell_id, ALIVE) == state:
		return
	_states[inkwell_id] = state
	inkwell_changed.emit(inkwell_id, state)


func inkwell_state(inkwell_id: String) -> StringName:
	return _states.get(inkwell_id, ALIVE)


## Saveable contract of GameSession: only the changes, not the whole world.
func save_state() -> Dictionary:
	var out := {}
	for id in _states:
		out[id] = String(_states[id])
	return {"inkwells": out}


func load_state(state: Dictionary) -> void:
	var saved := SaveRead.as_dict(state.get("inkwells"))
	for id: String in _states.keys():
		if not saved.has(id):
			set_inkwell_state(id, ALIVE)
	for id: Variant in saved:
		set_inkwell_state(str(id), StringName(SaveRead.as_text(saved[id], String(ALIVE))))
