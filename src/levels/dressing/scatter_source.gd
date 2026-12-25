## Candidate positions for one dressing rule. By default they are uniform over the land; a rule
## can ask for a band along the paths, the stream or a named set of lines of the layout
## (`near`: line, from, to, side) and for groups (`clusters`: count, radius), so flowers grow in
## patches and stones line the roads. Rules whose `clusters` have the same `shared` name take the
## same centres (give them the same count and band): boulders, bushes and tall grass of one
## outcrop. `side` 1 or -1 keeps one side only: 1 is the right hand of
## who walks the line, seen from above.
## `around` (kinds, from, to, zones): a ring of metres around the objects of the layout of those
## kinds, such as the straw at the foot of a haystack; `zones` keeps the objects whose zone
## begins with one of these names. `rows` (step, yaw): the places snap to a grid
## that follows the yaw of the rule, each used once, so the rows of a mown field meet.
class_name ScatterSource
extends RefCounted

var _rng: RandomNumberGenerator
var _area: Array
var _near: Dictionary
var _segments: Array[PackedVector2Array] = []
var _reach := PackedFloat32Array()
var _centers := PackedVector2Array()
var _radius := 0.0
var _around := PackedVector2Array()
var _ring := Vector2.ZERO
var _rows: Dictionary
var _taken: Dictionary[Vector2i, bool] = {}


func _init(
	rule: Dictionary, layout: StillmereLayout, half: float, rng: RandomNumberGenerator
) -> void:
	_rng = rng
	_area = rule.get("area", [-half, -half, half, half])
	_near = rule.get("near", {})
	if not _near.is_empty():
		_collect(layout)
	if rule.has("around"):
		_ring = Vector2(float(rule["around"]["from"]), float(rule["around"]["to"]))
		for item: Dictionary in layout.data.get("objects", []):
			if item["k"] in rule["around"]["kinds"] and _in_zones(rule["around"], item):
				_around.append(Vector2(float(item["x"]), float(item["z"])))
	_rows = rule.get("rows", {})
	var clusters: Dictionary = rule.get("clusters", {})
	if not clusters.is_empty():
		_radius = float(clusters["radius"])
		var centers := PackedVector2Array()
		if clusters.has("shared"):
			_rng = RandomNumberGenerator.new()
			_rng.seed = hash(String(clusters["shared"]))
		for i in int(clusters["count"]):
			centers.append(_base())
		_rng = rng
		_centers = centers


## The next candidate, as (x, z).
func next() -> Vector2:
	if _rows.is_empty():
		return _free()
	var turn := deg_to_rad(float(_rows["yaw"]))
	var step := float(_rows["step"])
	var cell := Vector2i((_free().rotated(turn) / step).round())
	if _taken.has(cell):
		return Vector2.INF
	_taken[cell] = true
	return (Vector2(cell) * step).rotated(-turn)


func _free() -> Vector2:
	if not _around.is_empty():
		var middle := _around[_rng.randi() % _around.size()]
		# The square root keeps the straw even over the ring.
		var away := sqrt(lerpf(_ring.x * _ring.x, _ring.y * _ring.y, _rng.randf()))
		return middle + Vector2.from_angle(_rng.randf() * TAU) * away
	if _centers.is_empty():
		return _base()
	var center := _centers[_rng.randi() % _centers.size()]
	return center + Vector2.from_angle(_rng.randf() * TAU) * _radius * _rng.randf()


static func _in_zones(around: Dictionary, item: Dictionary) -> bool:
	if not around.has("zones"):
		return true
	return around["zones"].any(
		func(start: String) -> bool: return String(item.get("zone", "")).begins_with(start)
	)


func _base() -> Vector2:
	if _segments.is_empty():
		return Vector2(
			_rng.randf_range(float(_area[0]), float(_area[2])),
			_rng.randf_range(float(_area[1]), float(_area[3]))
		)
	# Long segments get more candidates: the pick runs over the summed length.
	var pick := _reach.bsearch(_rng.randf() * _reach[_reach.size() - 1])
	var segment := _segments[mini(pick, _segments.size() - 1)]
	var along := segment[1] - segment[0]
	var hand := float(_near.get("side", 1.0 if _rng.randf() < 0.5 else -1.0))
	var side := -along.orthogonal().normalized() * hand
	var away := _rng.randf_range(float(_near["from"]), float(_near["to"]))
	return segment[0] + along * _rng.randf() + side * away


func _collect(layout: StillmereLayout) -> void:
	var lines: Array = []
	var named: Dictionary = layout.data.get("lines", {})
	if _near["line"] == "stream":
		lines.append(layout.data["stream"]["pts"])
	elif named.has(_near["line"]):
		lines = named[_near["line"]]
	else:
		var paths := layout.paths()
		for key: String in paths:
			if paths[key]["kind"] in ["road", "trail"]:
				lines.append(paths[key]["pts"])
	var total := 0.0
	for points: Array in lines:
		for i in points.size() - 1:
			var a := Vector2(float(points[i][0]), float(points[i][1]))
			var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
			_segments.append(PackedVector2Array([a, b]))
			total += a.distance_to(b)
			_reach.append(total)
