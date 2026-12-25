# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## Table of one virtual texture: for every page of every level, the slot and the level of the nearest
## resident page (itself or an ancestor). Four bytes per page: 12 bits of slot, 4 bits
## of level, 8 bits of arrival time (0 = arrived long ago), one byte unused.
## The shader needs one read; the walk up to a coarser page is already done here.

const VtLayout := preload("res://vt_layout.gd")
const NONE := -1

var levels: int
var dirty := true
var _slots: Array[PackedInt32Array] = []  # Own slot per page, NONE when not resident.
var _stamps: Array[PackedByteArray] = []  # Arrival tick per page, 1 to 255; 0 = the fade is over.
var _below: Array[PackedInt32Array] = []  # Resident pages strictly below each page.
var _tables: Array[Image] = []


func _init(levels_: int) -> void:
	levels = levels_
	for level in levels:
		var side := VtLayout.pages_per_side(levels, level)
		var empty := PackedInt32Array()
		empty.resize(side * side)
		_below.append(empty.duplicate())
		var times := PackedByteArray()
		times.resize(side * side)
		_stamps.append(times)
		empty.fill(NONE)
		_slots.append(empty)
		_tables.append(Image.create_empty(side, side, false, Image.FORMAT_RGBA8))


func slot_of(level: int, x: int, y: int) -> int:
	return _slots[level][(y << (levels - 1 - level)) + x]


## Makes a page resident. The coarsest page must be the first one. `stamp`: see vt_now in the shader.
func insert(level: int, x: int, y: int, slot: int, stamp := 0) -> void:
	_slots[level][(y << (levels - 1 - level)) + x] = slot
	_stamps[level][(y << (levels - 1 - level)) + x] = stamp
	_count(level, x, y, 1)
	_paint(level, x, y, slot, level)
	dirty = true


## The fade of this page is over: forget the time before the 8-bit clock comes round again.
func settle(level: int, x: int, y: int) -> void:
	var at := (y << (levels - 1 - level)) + x
	if _slots[level][at] == NONE or _stamps[level][at] == 0:
		return
	_stamps[level][at] = 0
	_paint(level, x, y, _slots[level][at], level)
	dirty = true


func stamp_of(level: int, x: int, y: int) -> int:
	return _stamps[level][(y << (levels - 1 - level)) + x]


## Removes a page: whatever pointed to it now points to its nearest resident ancestor.
func remove(level: int, x: int, y: int) -> void:
	_slots[level][(y << (levels - 1 - level)) + x] = NONE
	_count(level, x, y, -1)
	var above := level + 1
	while slot_of(above, x >> (above - level), y >> (above - level)) == NONE:
		above += 1
	var shift := above - level
	_paint(level, x, y, slot_of(above, x >> shift, y >> shift), above)
	dirty = true


## What the shader reads: x = slot, y = level.
func lookup(level: int, x: int, y: int) -> Vector2i:
	var texel := _tables[level].get_pixel(x, y)
	return Vector2i(texel.r8 | ((texel.g8 & 15) << 8), texel.g8 >> 4)


## All levels, finest first: the layout of a texture with mipmaps.
func data() -> PackedByteArray:
	var bytes := PackedByteArray()
	for table in _tables:
		bytes.append_array(table.get_data())
	return bytes


func _count(level: int, x: int, y: int, change: int) -> void:
	for above in range(level + 1, levels):
		var shift := above - level
		_below[above][((y >> shift) << (levels - 1 - above)) + (x >> shift)] += change


func _paint(level: int, x: int, y: int, slot: int, slot_level: int) -> void:
	var shift := slot_level - level
	var stamp := stamp_of(slot_level, x >> shift, y >> shift)
	var entry := Color8(slot & 255, (slot >> 8) | (slot_level << 4), stamp)
	for finer in range(level, -1, -1):
		var side := 1 << (level - finer)
		_tables[finer].fill_rect(Rect2i(x * side, y * side, side, side), entry)
	if _below[level][(y << (levels - 1 - level)) + x] > 0:
		_repaint_children(level, x, y)


func _repaint_children(level: int, x: int, y: int) -> void:
	var child_level := level - 1
	var stride := levels - 1 - child_level
	for child_y in [y * 2, y * 2 + 1]:
		for child_x in [x * 2, x * 2 + 1]:
			var at: int = (child_y << stride) + child_x
			if _slots[child_level][at] != NONE:
				_paint(child_level, child_x, child_y, _slots[child_level][at], child_level)
			elif _below[child_level][at] > 0:
				_repaint_children(child_level, child_x, child_y)
