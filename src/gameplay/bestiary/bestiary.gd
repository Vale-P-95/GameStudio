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

const SaveRead := preload("res://src/core/save/save_read.gd")
const KEY_STATE := "state"
const KEY_LINES := "lines"
const KEY_HEARD := "heard"
## Warden pages confirm deductions in blocks of this size (I-32).
const LINK_BLOCK := 3

var _entries: Dictionary[StringName, Dictionary] = {}
var _passages: Array[StringName] = []
var _notes: Array[StringName] = []
## Warden links waiting for a full block, by creature: [[note_a, note_b], ...].
var _pending_links: Dictionary[StringName, Array] = {}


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
		Events.creature_sighted.emit(id)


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


## Notebook notes found so far, in order.
func notes() -> Array[StringName]:
	return _notes.duplicate()


func has_note(note_id: StringName) -> bool:
	return _notes.has(note_id)


## Adds an observed note. Returns false if it was already in the notebook.
func add_note(note_id: StringName) -> bool:
	if _notes.has(note_id):
		return false
	_notes.append(note_id)
	return true


## Heard lines: listened to but not yet written (Act I has only Catalogue).
func heard_of(id: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	out.assign(_entry(id).get(KEY_HEARD, []))
	return out


func hear_line(id: StringName, line_id: StringName) -> bool:
	if heard_of(id).has(line_id) or has_line(id, line_id):
		return false
	var entry := _ensure(id)
	var heard: Array = entry.get(KEY_HEARD, [])
	heard.append(String(line_id))
	entry[KEY_HEARD] = heard
	return true


## Links two notes in the notebook. Minor creatures confirm at once:
## {"status": "confirmed" or "wrong"}. Warden pages wait for a block of
## three: {"status": "pending", "count": n} or {"status": "block", "correct": n}.
## {"status": "missing"} if a note is not owned.
func try_link(
	catalog: BestiaryCatalog, id: StringName, note_a: StringName, note_b: StringName
) -> Dictionary:
	if not (has_note(note_a) and has_note(note_b)) or note_a == note_b:
		return {"status": "missing"}
	var page := catalog.page(id)
	if page != null and page.warden:
		var pending: Array = _pending_links.get(id, [])
		pending.append([String(note_a), String(note_b)])
		if pending.size() < LINK_BLOCK:
			_pending_links[id] = pending
			return {"status": "pending", "count": pending.size()}
		_pending_links.erase(id)
		var correct := 0
		for link: Array in pending:
			var found := catalog.line_for_link(id, StringName(link[0]), StringName(link[1]))
			if found != null:
				correct += 1
				add_line(id, found.id)
		return {"status": "block", "correct": correct}
	var page_line := catalog.line_for_link(id, note_a, note_b)
	if page_line == null:
		return {"status": "wrong"}
	add_line(id, page_line.id)
	return {"status": "confirmed", "line": page_line.id}


## Links waiting for a Warden block.
func pending_link_count(id: StringName) -> int:
	return _pending_links.get(id, []).size()


## Save provider interface for GameSession.
func save_state() -> Dictionary:
	var entries := {}
	for id in _entries:
		entries[String(id)] = _entries[id].duplicate(true)
	var passage_names: Array[String] = []
	for p in _passages:
		passage_names.append(String(p))
	var note_names: Array[String] = []
	for n in _notes:
		note_names.append(String(n))
	var pending := {}
	for id in _pending_links:
		pending[String(id)] = _pending_links[id].duplicate(true)
	return {
		"entries": entries, "passages": passage_names, "notes": note_names, "pending_links": pending
	}


func load_state(state: Dictionary) -> void:
	_entries.clear()
	_passages.clear()
	_notes.clear()
	_pending_links.clear()
	var entries := SaveRead.as_dict(state.get("entries"))
	for key: Variant in entries:
		if not entries[key] is Dictionary:
			continue
		var entry: Dictionary = entries[key].duplicate(true)
		entry[KEY_STATE] = SaveRead.as_int(entry.get(KEY_STATE), State.UNKNOWN)
		entry[KEY_LINES] = Array(SaveRead.as_texts(entry.get(KEY_LINES)), TYPE_NIL, &"", null)
		entry[KEY_HEARD] = Array(SaveRead.as_texts(entry.get(KEY_HEARD)), TYPE_NIL, &"", null)
		_entries[StringName(str(key))] = entry
	for p in SaveRead.as_texts(state.get("passages")):
		_passages.append(StringName(p))
	for n in SaveRead.as_texts(state.get("notes")):
		_notes.append(StringName(n))
	var pending := SaveRead.as_dict(state.get("pending_links"))
	for key: Variant in pending:
		var links: Array = []
		for link: Variant in SaveRead.as_array(pending[key]):
			var pair := SaveRead.as_texts(link)
			if pair.size() == 2:
				links.append(Array(pair, TYPE_NIL, &"", null))
		_pending_links[StringName(str(key))] = links


func _entry(id: StringName) -> Dictionary:
	return _entries.get(id, {})


func _ensure(id: StringName) -> Dictionary:
	if not _entries.has(id):
		_entries[id] = {KEY_STATE: State.UNKNOWN, KEY_LINES: [], KEY_HEARD: []}
	return _entries[id]


func _set_state(id: StringName, value: State) -> void:
	_ensure(id)[KEY_STATE] = value
