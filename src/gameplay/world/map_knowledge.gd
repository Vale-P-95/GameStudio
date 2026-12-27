## What the map knows: the places Wren has a note about and the map sheets
## she bought (I-15: the map is bought sheet by sheet and shows only what
## has a note).
##
## Pure model, owned by GameSession and saved under the "map" key. The
## landmarks themselves live in the level (MapLandmark nodes); this only
## keeps their ids, so a save never stores world positions.
class_name MapKnowledge
extends RefCounted

## A place was written on the map for the first time.
signal place_noted(id: StringName)

const SaveRead := preload("res://src/core/save/save_read.gd")
const KEY_KNOWN := "known"
const KEY_SHEETS := "sheets"

var _known: Array[StringName] = []
var _sheets: Array[StringName] = []


## True once the place `id` has a note.
func is_known(id: StringName) -> bool:
	return _known.has(id)


## Notes the place `id`. Returns true the first time.
func note(id: StringName) -> bool:
	if id == &"" or _known.has(id):
		return false
	_known.append(id)
	place_noted.emit(id)
	return true


## Ids of every noted place, in the order they were noted.
func known() -> Array[StringName]:
	return _known.duplicate()


## Adds a bought map sheet.
func add_sheet(sheet: StringName) -> void:
	if sheet != &"" and not _sheets.has(sheet):
		_sheets.append(sheet)


## True if the sheet is owned. The empty sheet is always owned.
func has_sheet(sheet: StringName) -> bool:
	return sheet == &"" or _sheets.has(sheet)


## True if `landmark` is drawn: noted and on an owned sheet.
func is_shown(landmark: MapLandmark) -> bool:
	return landmark != null and is_known(landmark.id) and has_sheet(landmark.sheet)


## The landmarks of `landmarks` that are drawn on the map.
func shown(landmarks: Array) -> Array[MapLandmark]:
	var out: Array[MapLandmark] = []
	for node: Variant in landmarks:
		var landmark := node as MapLandmark
		if is_shown(landmark):
			out.append(landmark)
	return out


## Notes every landmark of `landmarks` within its notice radius of
## `position`. Returns the ids noted by this call.
func notice(position: Vector3, landmarks: Array) -> Array[StringName]:
	var noted: Array[StringName] = []
	for node: Variant in landmarks:
		var landmark := node as MapLandmark
		if landmark == null or is_known(landmark.id):
			continue
		if in_reach(landmark.global_position, position, landmark.notice_radius):
			if note(landmark.id):
				noted.append(landmark.id)
	return noted


## True if `b` is within `radius` of `a` on the ground plane (height ignored).
static func in_reach(a: Vector3, b: Vector3, radius: float) -> bool:
	return Vector2(a.x - b.x, a.z - b.z).length_squared() <= radius * radius


func save_state() -> Dictionary:
	return {KEY_KNOWN: _strings(_known), KEY_SHEETS: _strings(_sheets)}


func load_state(state: Dictionary) -> void:
	_known.clear()
	_sheets.clear()
	for id in SaveRead.as_texts(state.get(KEY_KNOWN)):
		_known.append(StringName(id))
	for sheet in SaveRead.as_texts(state.get(KEY_SHEETS)):
		_sheets.append(StringName(sheet))


static func _strings(ids: Array[StringName]) -> Array[String]:
	var out: Array[String] = []
	for id in ids:
		out.append(String(id))
	return out
