## The hint system of the first quarter hour
## (design/levels/stillmere/onboarding-15-minuti.md, sections 1 and 5).
##
## One line at a time, each shown at most once: `request()` shows a hint if it
## was never shown and no other is on screen, `complete()` takes it away when
## the player does the right thing. What was shown is saved (key "hints") and
## listed again on the notebook's help page.
class_name HintBook
extends RefCounted

## A hint appeared on screen.
signal shown(hint: HintData)
## The hint on screen went away (done, or replaced by nothing).
signal cleared(hint: HintData)

const SaveRead := preload("res://src/core/save/save_read.gd")

## Every hint, in help-page order.
var catalog: Array[HintData] = []
## The hint on screen now, or null.
var current: HintData

var _shown: Dictionary[StringName, bool] = {}


func _init(hints: Array[HintData] = []) -> void:
	catalog = hints


## Returns the hint with `id`, or null.
func get_hint(id: StringName) -> HintData:
	for hint in catalog:
		if hint.id == id:
			return hint
	return null


## True once the hint has been on screen.
func was_shown(id: StringName) -> bool:
	return _shown.has(id)


## Shows hint `id` if it was never shown and the line is free. Returns true if shown.
func request(id: StringName) -> bool:
	var hint := get_hint(id)
	if hint == null or was_shown(id) or current != null:
		return false
	_shown[id] = true
	current = hint
	shown.emit(hint)
	return true


## Takes hint `id` off the screen if it is the one showing.
func complete(id: StringName) -> void:
	if current == null or current.id != id:
		return
	var done := current
	current = null
	cleared.emit(done)


## Hints already shown, in catalog order (the help page).
func help_page() -> Array[HintData]:
	var out: Array[HintData] = []
	for hint in catalog:
		if was_shown(hint.id):
			out.append(hint)
	return out


## Save provider: the ids already shown.
func save_state() -> Dictionary:
	var ids: Array[String] = []
	for id in _shown:
		ids.append(String(id))
	return {"shown": ids}


## Save provider: restores the shown ids. The screen starts empty.
func load_state(state: Dictionary) -> void:
	_shown.clear()
	current = null
	for id in SaveRead.as_texts(state.get("shown")):
		_shown[StringName(id)] = true
