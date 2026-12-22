## A ploughed field of the layout: the ridges of FieldRows inside an uneven outline and with a
## slight bend, so that a field never reads as a flat rectangle laid on the grass.
class_name PloughedField
extends FieldRows

## How far the ridges bend sideways (m).
const BEND := 1.4
const CORNER := 9.0
const VISIBLE_TO := 900.0

var _center := Vector2.ZERO
var _half := Vector2.ONE
var _turn := 0.0
var _phase := 0.0


## `field` is an entry of `fields` in the layout; `height_at` gives the ground at x, z;
## `colours` and `patches` are the blocks `field_soil` and `patches` of the dressing.
func setup(
	field: Dictionary, height_at: Callable, colours: Dictionary = {}, patches: Dictionary = {}
) -> void:
	name = String(field["id"])
	_center = Vector2(float(field["c"][0]), float(field["c"][1]))
	_half = Vector2(float(field["size"][0]), float(field["size"][1])) * 0.5
	_turn = deg_to_rad(float(field["yaw"]))
	_phase = _center.x * 0.37 + _center.y * 0.11
	var ground: float = height_at.call(_center.x, _center.y)
	var at := Transform3D(Basis(Vector3.UP, _turn), Vector3(_center.x, ground, _center.y))
	build(_half * 2.0, at, height_at, colours, patches, VISIBLE_TO)


## Distance of a point of the world from the edge of the field: negative inside (m).
func edge_distance(x: float, z: float) -> float:
	var spot := (Vector2(x, z) - _center).rotated(_turn)
	return -_inside(spot.x, spot.y)


func _inside(x: float, z: float) -> float:
	var side := 1.0 if x > 0.0 else 2.3
	var reach_x := _half.x * (0.88 + 0.12 * sin(z * 0.16 + _phase * side))
	var reach_y := _half.y * (0.9 + 0.1 * sin(x * 0.11 + _phase))
	var inner := Vector2(reach_x - absf(x), reach_y - absf(z))
	# Rounded corners: a plough turns there.
	var short := Vector2.ONE * CORNER - inner
	if short.x > 0.0 and short.y > 0.0:
		return CORNER - short.length()
	return minf(inner.x, inner.y)


func _bend(x: float) -> float:
	return BEND * sin(x * 0.055 + _phase)
