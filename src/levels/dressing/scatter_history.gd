## Lets a layout change its paths, worn spots and objects without reshuffling its forest: the
## dressing is seeded on the older layout (`scatter_base`), then loses what stands on the changes.
class_name ScatterHistory
extends RefCounted

var _now: Dictionary
var _before: Dictionary
var _later_objects: Array
var _cell: float


## `now` and `before` are the blocked cells of the two layouts, `cell` their side (m).
func _init(now: Dictionary, before_cells: Dictionary, later_objects: Array, cell: float) -> void:
	_now = now
	_before = before_cells
	_later_objects = later_objects
	_cell = cell


## The layout as it was before the changes listed in `base`.
static func before(layout: StillmereLayout, base: Dictionary) -> StillmereLayout:
	var older := StillmereLayout.new()
	older.data = layout.data.duplicate()
	var paths: Dictionary = layout.paths().duplicate()
	paths.merge(base.get("paths", {}), true)
	older.data["paths"] = paths
	var later: Array = base.get("trodden_later", [])
	var spots: Array = layout.data.get("trodden", []).filter(
		func(spot: Array) -> bool: return not spot in later
	)
	spots.append_array(base.get("trodden_dropped", []))
	older.data["trodden"] = spots
	var added := {}
	for at: Array in base.get("objects_later", []):
		added[Vector2(float(at[0]), float(at[1]))] = true
	var objects: Array = layout.data.get("objects", []).filter(
		func(item: Dictionary) -> bool:
			return not added.has(Vector2(float(item["x"]), float(item["z"])))
	)
	for at: Array in base.get("objects_dropped", []):
		objects.append({"x": at[0], "z": at[1]})
	older.data["objects"] = objects
	return older


## Takes from the plants of `rule` those that a later change wants gone.
func drop(rule: Dictionary, transforms: Array[Transform3D], colors: Array[Color]) -> void:
	# Backwards, so that the indices still to look at stay good.
	for i in range(transforms.size() - 1, -1, -1):
		var at := transforms[i].origin
		if _clears(rule, at.x, at.z, transforms[i].basis.x.length()):
			transforms.remove_at(i)
			colors.remove_at(i)


func _clears(rule: Dictionary, x: float, z: float, scale: float) -> bool:
	if not (rule.get("avoid_paths", true) or rule.get("solid", false)):
		return false
	if _newly_blocked(x, z):
		return true
	var clear := float(rule.get("clear", 0.0)) * scale
	if clear > 0.0:
		for i in 8:
			var at := Vector2(x, z) + Vector2.from_angle(TAU * i / 8.0) * clear
			if _newly_blocked(at.x, at.y):
				return true
	var reach := float(rule.get("off_objects", 0.0))
	if reach > 0.0:
		for at: Array in _later_objects:
			if Vector2(float(at[0]) - x, float(at[1]) - z).length() < reach:
				return true
	return false


func _newly_blocked(x: float, z: float) -> bool:
	var cell := Vector2i(floori(x / _cell), floori(z / _cell))
	return _now.has(cell) and not _before.has(cell)


## Drops what fell inside `outline` ([x, z] corners): nobody leaves a boulder in a flooded field.
## It works on what is already placed, so everything else stays where it was.
static func clear(outlines: Array, transforms: Array[Transform3D], colors: Array[Color]) -> void:
	for outline: Array in outlines:
		var shape := PackedVector2Array()
		for corner: Array in outline:
			shape.append(Vector2(float(corner[0]), float(corner[1])))
		for i in range(transforms.size() - 1, -1, -1):
			var at := transforms[i].origin
			if Geometry2D.is_point_in_polygon(Vector2(at.x, at.z), shape):
				transforms.remove_at(i)
				colors.remove_at(i)
