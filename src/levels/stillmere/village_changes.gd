## The Landing answers every creature back on its page with three new props
## (I-13). What appears is data (stillmere_village_changes.json); which sets
## are out comes from the Bestiary, so a loaded save shows the same village.
## Props are scenery only: no collision, nothing to pick up.
class_name VillageChanges
extends Node3D

const DATA_PATH := "res://src/levels/stillmere/data/stillmere_village_changes.json"
## The village furniture takes its textures from the interior kit.
const FURNITURE_DIR := "res://assets/art/3d/environments/hollow_plains/interiors/"

var _rules: Dictionary = {}


func _ready() -> void:
	name = "VillageChanges"
	_rules = load_rules(DATA_PATH)
	Events.creature_catalogued.connect(_on_catalogued)
	Events.game_loaded.connect(_on_game_loaded)
	refresh()


## Creature id -> list of prop entries.
static func load_rules(path: String) -> Dictionary:
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		return {}
	return parsed.get("creatures", {})


## Matches the props to the Bestiary as it is now.
func refresh() -> void:
	for id: String in _rules:
		var back := GameSession.bestiary.state_of(StringName(id)) >= Bestiary.State.CATALOGUED
		var group := get_node_or_null(id)
		if back and group == null:
			_add_set(id)
		elif not back and group != null:
			remove_child(group)
			group.queue_free()


func _add_set(id: String) -> void:
	var group := Node3D.new()
	group.name = id
	add_child(group)
	for entry: Dictionary in _rules[id]:
		var model := (load(entry["model"]) as PackedScene).instantiate() as Node3D
		var at: Array = entry["at"]
		model.position = Vector3(at[0], at[1], at[2])
		model.rotation_degrees.y = float(entry.get("yaw", 0.0))
		model.scale = Vector3.ONE * float(entry.get("scale", 1.0))
		group.add_child(model)
		if String(entry["model"]).begins_with(FURNITURE_DIR):
			InteriorRoom.dress(model)
		if entry.get("lantern", false):
			var lamp := LanternPost.new()
			lamp.position = Vector3(1.6, 0.0, 0.0)
			model.add_child(lamp)
		if entry.get("light", false):
			var light := OmniLight3D.new()
			light.position = Vector3(0.0, 4.0, 0.0)
			light.light_color = Color(1.0, 0.72, 0.4)
			light.omni_range = 14.0
			model.add_child(light)


func _on_catalogued(_creature_id: StringName) -> void:
	refresh()


func _on_game_loaded(_slot: int) -> void:
	refresh()
