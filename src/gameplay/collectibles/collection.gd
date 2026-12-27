## What Wren has put in the notebook (D-057): the collectibles found, by land
## and family. Each land lists its own in <land>_collectibles.json. Saved by
## GameSession under "collection".
class_name Collection
extends RefCounted

signal changed

const SaveRead := preload("res://src/core/save/save_read.gd")
const LANDS := {
	"stillmere": "res://src/levels/stillmere/data/stillmere_collectibles.json",
	"cedar_deep": "res://src/levels/cedar_deep/data/cedar_deep_collectibles.json",
}
## Families in the order of the notebook.
const FAMILIES: Array[StringName] = [&"keepsake", &"tale", &"sketch", &"recipe", &"torn_page"]
## Families that are worth a skill point when a land's set is complete.
const POINT_FAMILIES: Array[StringName] = [&"tale", &"sketch"]

var found: Array[StringName] = []
## The land last entered, for the notebook. Not saved.
var current_land := "stillmere"
## Land -> rows (id, family, x, z, model), read once.
var _rows: Dictionary[String, Array] = {}


## The rows of `land`, or of one of its families.
func rows(land: String, family: StringName = &"") -> Array:
	if not _rows.has(land):
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LANDS[land]))
		_rows[land] = data["items"]
	if family == &"":
		return _rows[land]
	return _rows[land].filter(
		func(row: Dictionary) -> bool: return StringName(row["family"]) == family
	)


func has(id: StringName) -> bool:
	return found.has(id)


func count(land: String, family: StringName) -> int:
	return (
		rows(land, family)
		. filter(func(row: Dictionary) -> bool: return has(StringName(row["id"])))
		. size()
	)


func is_complete(land: String, family: StringName) -> bool:
	var total := rows(land, family).size()
	return total > 0 and count(land, family) == total


## Writes `id` in the notebook. False if it was already there.
func add(id: StringName) -> bool:
	if has(id):
		return false
	found.append(id)
	changed.emit()
	return true


func save_state() -> Dictionary:
	return {"found": found.map(func(s: StringName) -> String: return String(s))}


func load_state(state: Dictionary) -> void:
	found.clear()
	for id in SaveRead.as_texts(state.get("found")):
		found.append(StringName(id))
	changed.emit()


## Translation key of the name, text or hint of a collectible.
static func key(id: StringName, what: String) -> String:
	return "COLL.%s.%s" % [String(id).to_upper(), what]
