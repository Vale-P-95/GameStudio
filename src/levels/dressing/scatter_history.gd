## Lets a layout change its paths, worn spots and objects without reshuffling its forest: the
## dressing is seeded on the older layout (`scatter_base`), then loses what stands on the changes.
class_name ScatterHistory
extends RefCounted

var _now: Dictionary
var _before: Dictionary
var _later_objects: Array
var _remade: Array
## Spots x, z, radius that a tree may lean over, like a pool among its roots: their fourth value.
var _soft_spots: Array
var _cell: float


## `now` and `before` are the blocked cells of the two layouts (false in a cell that only a soft
## spot blocks), `cell` their side (m), `base` the changes between them.
func _init(now: Dictionary, before_cells: Dictionary, base: Dictionary, cell: float) -> void:
	_now = now
	_before = before_cells
	_later_objects = base.get("objects_later", [])
	_soft_spots = base.get("trodden_later", []).filter(
		func(spot: Array) -> bool: return spot.size() > 3
	)
	_remade = base.get("remade", [])
	_cell = cell


## True where the ground itself changed later ([x0, z0, x1, z1] in "remade"): its slope of today
## must not refuse a plant while the numbers are drawn, only take it away afterwards.
func is_remade(x: float, z: float) -> bool:
	for box: Array in _remade:
		if x > float(box[0]) and z > float(box[1]) and x < float(box[2]) and z < float(box[3]):
			return true
	return false


## The layout as it was before the changes listed in `base`.
static func before(layout: StillmereLayout, base: Dictionary) -> StillmereLayout:
	var older := StillmereLayout.new()
	older.data = layout.data.duplicate()
	var paths: Dictionary = layout.paths().duplicate()
	paths.merge(base.get("paths", {}), true)
	for key: String in base.get("paths_later", []):
		paths.erase(key)
	older.data["paths"] = paths
	var new_places: Array = base.get("pois_later", [])
	older.data["pois"] = layout.data.get("pois", []).filter(
		func(poi: Dictionary) -> bool: return not poi["id"] in new_places
	)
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
	var tree := float(rule.get("room", 0.0)) > 0.0
	# A log reaches half its length away from its middle, whichever way it lies.
	var half := float((rule.get("bush", {}) as Dictionary).get("lying", 0.0)) * scale * 0.5
	if tree or half > 0.0:
		for spot: Array in _soft_spots:
			var away := Vector2(float(spot[0]) - x, float(spot[1]) - z).length()
			if away < float(spot[2]) + half:
				return true
	if _newly_blocked(x, z, tree):
		return true
	var clear := float(rule.get("clear", 0.0)) * scale
	if clear > 0.0:
		for i in 8:
			var at := Vector2(x, z) + Vector2.from_angle(TAU * i / 8.0) * clear
			if _newly_blocked(at.x, at.y, tree):
				return true
	var reach := float(rule.get("off_objects", 0.0))
	if reach > 0.0:
		for at: Array in _later_objects:
			if Vector2(float(at[0]) - x, float(at[1]) - z).length() < reach:
				return true
	return false


func _newly_blocked(x: float, z: float, tree: bool) -> bool:
	var cell := Vector2i(floori(x / _cell), floori(z / _cell))
	return _now.has(cell) and not _before.has(cell) and (_now[cell] or not tree)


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
