## Loads data resources (creatures, passages) from folders by id.
##
## Instances are plain objects so tests can build one over a fixture folder.
## In exported builds resources are listed as `*.tres.remap`; the suffix is
## stripped before loading.
class_name DataRegistry
extends RefCounted

const CREATURES_DIR := "res://src/resources/creatures"
const PASSAGES_DIR := "res://src/resources/passages"

var _creatures: Dictionary[StringName, CreatureData] = {}
var _passages: Dictionary[StringName, PassageData] = {}


func _init(creatures_dir: String = CREATURES_DIR, passages_dir: String = PASSAGES_DIR) -> void:
	for res in load_dir(creatures_dir):
		if res is CreatureData:
			var creature: CreatureData = res
			_creatures[creature.id] = creature
	for res in load_dir(passages_dir):
		if res is PassageData:
			var passage: PassageData = res
			_passages[passage.id] = passage


## Returns the passage with `id`, or null.
func get_passage(id: StringName) -> PassageData:
	return _passages.get(id)


## Returns the creature with `id`, or null.
func get_creature(id: StringName) -> CreatureData:
	return _creatures.get(id)


## All creature ids, sorted.
func creature_ids() -> Array[StringName]:
	var ids: Array[StringName] = []
	ids.assign(_creatures.keys())
	ids.sort()
	return ids


## Loads every `.tres`/`.res` in `dir` (not recursive).
static func load_dir(dir: String) -> Array[Resource]:
	var out: Array[Resource] = []
	for file in DirAccess.get_files_at(dir):
		var name := file.trim_suffix(".remap")
		if name.ends_with(".tres") or name.ends_with(".res"):
			var res := load(dir.path_join(name))
			if res != null:
				out.append(res)
	return out
