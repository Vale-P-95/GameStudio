## The Bestiary as data: one entry per creature, its state, its written
## lines and the Passages it gave (design section 4).
##
## Pure model, owned by GameSession and saved under the "bestiary" key.
## Seen lines are written in common ink: they help the player but do not
## change the creature. Emits Events signals so UI and quests can react.
class_name Bestiary
extends RefCounted

## Page states. Annotated, Rewritten and Returned come with Acts II and III.
enum State { UNKNOWN, SIGHTED, STUDIED, CATALOGUED, REDACTED }

const KEY_STATE := "state"
const KEY_LINES := "lines"

var _entries: Dictionary[StringName, Dictionary] = {}
var _passages: Array[StringName] = []


## State of a creature's page.
func state_of(id: StringName) -> State:
	return _entry(id).get(KEY_STATE, State.UNKNOWN)


## Ids of the lines written on a page, in the order they were found.
func lines_of(id: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	out.assign(_entry(id).get(KEY_LINES, []))
	return out


func has_line(id: StringName, line_id: StringName) -> bool:
	return lines_of(id).has(line_id)


## Passages granted so far.
func passages() -> Array[StringName]:
	return _passages.duplicate()


func has_passage(passage_id: StringName) -> bool:
	return _passages.has(passage_id)


## The creature was seen: a sketch appears on the page.
func sight(id: StringName) -> void:
	if state_of(id) == State.UNKNOWN:
		_set_state(id, State.SIGHTED)


## Writes a seen line (observing, deducing, fighting or listening).
## Returns false if it was already written.
func add_line(id: StringName, line_id: StringName) -> bool:
	if has_line(id, line_id):
		return false
	var entry := _ensure(id)
	var lines: Array = entry.get(KEY_LINES, [])
	lines.append(String(line_id))
	entry[KEY_LINES] = lines
	if state_of(id) < State.STUDIED:
		entry[KEY_STATE] = State.STUDIED
	Events.page_line_unlocked.emit(id, line_id)
	return true


## The formula was spoken: the creature is back on its page.
## Returns false if it already was. Grants `passage_id` if given.
func catalogue(id: StringName, passage_id: StringName = &"") -> bool:
	if state_of(id) >= State.CATALOGUED:
		return false
	_set_state(id, State.CATALOGUED)
	Events.creature_catalogued.emit(id)
	if passage_id != &"" and not _passages.has(passage_id):
		_passages.append(passage_id)
		Events.passage_granted.emit(passage_id)
	return true


## The Redactor drew black bars over the page (end of Act I).
func redact(id: StringName) -> void:
	_set_state(id, State.REDACTED)


## Number of creatures back in the book.
func catalogued_count() -> int:
	var count := 0
	for id in _entries:
		if state_of(id) >= State.CATALOGUED:
			count += 1
	return count


## Builds the page text for `data`: As found, then the seen lines.
## Lines the player has not found are left out (white on the page).
func page_text(data: CreatureData) -> PackedStringArray:
	var out := PackedStringArray()
	if state_of(data.id) == State.UNKNOWN:
		return out
	out.append(data.page_as_found)
	for line in data.page_lines:
		if has_line(data.id, line.id):
			out.append(line.text)
	return out


## Save provider interface for GameSession.
func save_state() -> Dictionary:
	var entries := {}
	for id in _entries:
		entries[String(id)] = _entries[id].duplicate(true)
	var passage_names: Array[String] = []
	for p in _passages:
		passage_names.append(String(p))
	return {"entries": entries, "passages": passage_names}


func load_state(state: Dictionary) -> void:
	_entries.clear()
	_passages.clear()
	var entries: Dictionary = state.get("entries", {})
	for key: String in entries:
		var entry: Dictionary = entries[key].duplicate(true)
		entry[KEY_STATE] = int(entry.get(KEY_STATE, State.UNKNOWN))
		_entries[StringName(key)] = entry
	for p: String in state.get("passages", []):
		_passages.append(StringName(p))


func _entry(id: StringName) -> Dictionary:
	return _entries.get(id, {})


func _ensure(id: StringName) -> Dictionary:
	if not _entries.has(id):
		_entries[id] = {KEY_STATE: State.UNKNOWN, KEY_LINES: []}
	return _entries[id]


func _set_state(id: StringName, value: State) -> void:
	_ensure(id)[KEY_STATE] = value
