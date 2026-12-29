## What the player writes on the chart of a land: one destination and any number of pinned notes.
##
## Kept in a small file of its own, one for each save slot, written at every change: a note is the
## player's, so going back to the last reading does not take it away. A new game starts clean.
class_name ChartNotes
extends RefCounted

## The destination or a note changed.
signal changed

const SaveRead := preload("res://src/core/save/save_read.gd")
const FILE := "user://chart_%s_%d.json"
## Signs a note can carry, in the order they are offered.
const SIGNS: Array[StringName] = [&"star", &"danger", &"chest", &"herb"]
const LONGEST := 120
const MOST := 60

## Where to go, or empty: {"at": Vector3, "name": a key or words, "loose": bool}.
## Loose means a point picked by hand: it is reached at any height.
var destination: Dictionary = {}
## Each {"at": Vector3, "sign": StringName, "text": String}.
var notes: Array[Dictionary] = []

var _path := ""


## Reads the notes at `path`; an empty path keeps everything in memory only.
func open(path: String) -> void:
	_path = path
	var state: Variant = null
	if path != "" and FileAccess.file_exists(path):
		state = JSON.parse_string(FileAccess.get_file_as_string(path))
	load_state(SaveRead.as_dict(state))


func set_destination(at: Vector3, title: String, loose: bool) -> void:
	destination = {"at": at, "name": title, "loose": loose}
	_keep()


func clear_destination() -> void:
	if destination.is_empty():
		return
	destination = {}
	_keep()


## Pins a note and returns its index, or -1 when the chart is full.
func add(at: Vector3, sign_name: StringName, text: String) -> int:
	if notes.size() >= MOST:
		return -1
	notes.append({"at": at, "sign": _known(sign_name), "text": _short(text)})
	_keep()
	return notes.size() - 1


func edit(index: int, sign_name: StringName, text: String) -> void:
	if index < 0 or index >= notes.size():
		return
	notes[index]["sign"] = _known(sign_name)
	notes[index]["text"] = _short(text)
	_keep()


func remove(index: int) -> void:
	if index < 0 or index >= notes.size():
		return
	notes.remove_at(index)
	_keep()


## True when someone at `from` has reached the destination.
func is_reached(from: Vector3, radius: float, height: float) -> bool:
	if destination.is_empty():
		return false
	var at: Vector3 = destination["at"]
	if Vector2(at.x - from.x, at.z - from.z).length() > radius:
		return false
	return destination["loose"] or absf(at.y - from.y) <= height


func save_state() -> Dictionary:
	var state := {"notes": []}
	for note in notes:
		state["notes"].append(
			{"at": _numbers(note["at"]), "sign": String(note["sign"]), "text": note["text"]}
		)
	if not destination.is_empty():
		state["destination"] = {
			"at": _numbers(destination["at"]),
			"name": destination["name"],
			"loose": destination["loose"],
		}
	return state


func load_state(state: Dictionary) -> void:
	notes.clear()
	for entry: Variant in SaveRead.as_array(state.get("notes")):
		var note := SaveRead.as_dict(entry)
		if not _is_place(note.get("at")) or notes.size() >= MOST:
			continue
		(
			notes
			. append(
				{
					"at": SaveRead.as_vector3(note["at"]),
					"sign": _known(StringName(SaveRead.as_text(note.get("sign")))),
					"text": _short(SaveRead.as_text(note.get("text"))),
				}
			)
		)
	destination = {}
	var goal := SaveRead.as_dict(state.get("destination"))
	if _is_place(goal.get("at")):
		destination = {
			"at": SaveRead.as_vector3(goal["at"]),
			"name": SaveRead.as_text(goal.get("name")),
			"loose": SaveRead.as_bool(goal.get("loose")),
		}
	changed.emit()


## The file of the chart `land` in save slot `slot`.
static func path_of(land: String, slot: int) -> String:
	return FILE % [land, slot]


## Takes away every chart written in `slot`: a new game starts there.
static func forget(slot: int) -> void:
	for file in DirAccess.get_files_at("user://"):
		if file.begins_with("chart_") and file.ends_with("_%d.json" % slot):
			DirAccess.remove_absolute("user://" + file)


func _keep() -> void:
	changed.emit()
	if _path == "":
		return
	# Beside first, then over: a crash halfway leaves the old notes whole.
	var file := FileAccess.open(_path + ".tmp", FileAccess.WRITE)
	if file == null:
		push_warning("Chart notes not written: %s" % error_string(FileAccess.get_open_error()))
		return
	file.store_string(JSON.stringify(save_state()))
	file.close()
	var err := DirAccess.rename_absolute(_path + ".tmp", _path)
	if err != OK:
		push_warning("Chart notes not written: %s" % error_string(err))


static func _known(sign_name: StringName) -> StringName:
	return sign_name if SIGNS.has(sign_name) else SIGNS[0]


static func _short(text: String) -> String:
	return text.strip_edges().left(LONGEST)


static func _numbers(at: Vector3) -> Array:
	return [snappedf(at.x, 0.01), snappedf(at.y, 0.01), snappedf(at.z, 0.01)]


static func _is_place(value: Variant) -> bool:
	return value is Array and (value as Array).size() == 3
