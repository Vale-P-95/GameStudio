## A path on the ground as a line with lengths: where a given metre is, and which metre is the
## nearest to a spot. Pure maths, no nodes.
extends RefCounted

## Two stretches that meet with a cosine under this turn back (120 degrees).
const TURN_BACK := -0.5

var points: PackedVector2Array
var length := 0.0

var _starts := PackedFloat32Array()


func _init(line: PackedVector2Array) -> void:
	for point in line:
		if points.is_empty() or points[-1].distance_to(point) > 0.01:
			points.append(point)
	for i in points.size():
		if i > 0:
			length += points[i - 1].distance_to(points[i])
		_starts.append(length)


## The spot `metre` metres from the start, held inside the line.
func at(metre: float) -> Vector2:
	if metre <= 0.0 or points.size() < 2:
		return points[0]
	for i in range(1, points.size()):
		if metre <= _starts[i]:
			var part := (metre - _starts[i - 1]) / (_starts[i] - _starts[i - 1])
			return points[i - 1].lerp(points[i], part)
	return points[-1]


## The metre of the first turn back after `metre`, no further than `reach`, or INF: where the line
## comes back on itself a spot further on may be the one already reached.
func turn_after(metre: float, reach: float) -> float:
	for i in range(1, points.size() - 1):
		if _starts[i] <= metre or _starts[i] > metre + reach:
			continue
		var before := points[i - 1].direction_to(points[i])
		if before.dot(points[i].direction_to(points[i + 1])) < TURN_BACK:
			return _starts[i]
	return INF


## The metre of the line nearest to `spot`, looking only from `from` to `to`: a path that comes
## back over itself does not make the walker skip a loop.
func nearest(spot: Vector2, from: float, to: float) -> float:
	var best := from
	var gap := INF
	for i in range(1, points.size()):
		if _starts[i] < from or _starts[i - 1] > to:
			continue
		var foot := Geometry2D.get_closest_point_to_segment(spot, points[i - 1], points[i])
		var metre := clampf(_starts[i - 1] + points[i - 1].distance_to(foot), from, to)
		var distance := at(metre).distance_to(spot)
		if distance < gap - 0.001:
			gap = distance
			best = metre
	return best


## Smallest distance of `spot` from the whole line.
func distance_to(spot: Vector2) -> float:
	var gap := INF
	for i in range(1, points.size()):
		var foot := Geometry2D.get_closest_point_to_segment(spot, points[i - 1], points[i])
		gap = minf(gap, foot.distance_to(spot))
	return gap
