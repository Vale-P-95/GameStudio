# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## Slots of the physical cache in order of last use: a linked list in packed arrays, every operation O(1).
## Pinned slots leave the list and are never given away.

const NONE := -1

var capacity: int
var used := 0
var page_of := PackedInt64Array()  ## Page key held by each slot, NONE when empty.
var last_frame := PackedInt32Array()
var _next := PackedInt32Array()
var _previous := PackedInt32Array()
var _oldest := NONE
var _newest := NONE


func _init(slots: int) -> void:
	grow(slots)


## Adds empty slots; pages already held keep their slot.
func grow(slots: int) -> void:
	var first := capacity
	capacity = slots
	for array: Variant in [page_of, last_frame, _next, _previous]:
		array.resize(slots)
	for slot in range(first, slots):
		page_of[slot] = NONE
		last_frame[slot] = NONE
		_link_oldest(slot)


func touch(slot: int, frame: int) -> void:
	last_frame[slot] = frame
	if slot == _newest or (_next[slot] == NONE and _previous[slot] == NONE and slot != _oldest):
		return  # Already newest, or pinned.
	_unlink(slot)
	_previous[slot] = _newest
	if _newest != NONE:
		_next[_newest] = slot
	_newest = slot
	if _oldest == NONE:
		_oldest = slot


## Oldest slot not used in `frame` or later, or NONE: better a softer page than two pages that fight.
func victim(frame: int) -> int:
	return _oldest if _oldest != NONE and last_frame[_oldest] < frame else NONE


func assign(slot: int, page: int, frame: int) -> void:
	if page_of[slot] == NONE:
		used += 1
	page_of[slot] = page
	touch(slot, frame)


func pin(slot: int) -> void:
	_unlink(slot)


func _link_oldest(slot: int) -> void:
	_previous[slot] = NONE
	_next[slot] = _oldest
	if _oldest != NONE:
		_previous[_oldest] = slot
	_oldest = slot
	if _newest == NONE:
		_newest = slot


func _unlink(slot: int) -> void:
	var before := _previous[slot]
	var after := _next[slot]
	if before != NONE:
		_next[before] = after
	elif _oldest == slot:
		_oldest = after
	if after != NONE:
		_previous[after] = before
	elif _newest == slot:
		_newest = before
	_next[slot] = NONE
	_previous[slot] = NONE
