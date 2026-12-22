## A ploughed field: ridges of earth that follow the ground and bend a little, inside an
## uneven outline, so that a field never reads as a flat rectangle laid on the grass.
class_name PloughedField
extends MeshInstance3D

const ROW_STEP := 1.15
const RIDGE_WIDTH := 0.8
const RIDGE_HEIGHT := 0.17
## Length of one piece of ridge: short enough to follow the slopes (m).
const PIECE := 2.0
## How far the ridges bend sideways (m).
const BEND := 1.4
const EARTH := Color("#7A4A30")
const EARTH_DRY := Color("#96623F")
const VISIBLE_TO := 420.0

var _center := Vector2.ZERO
var _half := Vector2.ONE
var _turn := 0.0
var _phase := 0.0


## `field` is an entry of `fields` in the layout; `height_at` gives the ground at x, z.
func setup(field: Dictionary, height_at: Callable) -> void:
	name = String(field["id"])
	_center = Vector2(float(field["c"][0]), float(field["c"][1]))
	_half = Vector2(float(field["size"][0]), float(field["size"][1])) * 0.5
	_turn = deg_to_rad(float(field["yaw"]))
	_phase = _center.x * 0.37 + _center.y * 0.11
	position = Vector3(_center.x, height_at.call(_center.x, _center.y), _center.y)
	mesh = _build(height_at)
	visibility_range_end = VISIBLE_TO


## Distance of a point of the world from the edge of the field: negative inside (m).
func edge_distance(x: float, z: float) -> float:
	var spot := (Vector2(x, z) - _center).rotated(_turn)
	return maxf(absf(spot.x) - _reach_x(spot), absf(spot.y) - _reach_y(spot.x))


func _reach_x(spot: Vector2) -> float:
	var side := 1.0 if spot.x > 0.0 else 2.3
	return _half.x * (0.88 + 0.12 * sin(spot.y * 0.16 + _phase * side))


func _reach_y(along: float) -> float:
	return _half.y * (0.9 + 0.1 * sin(along * 0.11 + _phase))


func _build(height_at: Callable) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows := int(_half.y * 2.0 / ROW_STEP)
	for row in rows:
		var across := -_half.y + (row + 0.5) * ROW_STEP
		var shade := EARTH.lerp(EARTH_DRY, 0.5 + 0.5 * sin(row * 2.4 + _phase))
		var along := -_half.x
		while along < _half.x:
			var from := Vector2(along, across + _bend(along))
			along += PIECE
			var to := Vector2(along, across + _bend(along))
			if _inside(from) and _inside(to):
				_add_piece(tool, from, to, shade, height_at)
	tool.generate_normals()
	var built := tool.commit()
	if built.get_surface_count() > 0:
		var material := StandardMaterial3D.new()
		material.vertex_color_use_as_albedo = true
		material.vertex_color_is_srgb = true
		material.roughness = 1.0
		built.surface_set_material(0, material)
	return built


func _bend(along: float) -> float:
	return BEND * sin(along * 0.055 + _phase)


func _inside(spot: Vector2) -> bool:
	return absf(spot.x) < _reach_x(spot) and absf(spot.y) < _reach_y(spot.x)


func _add_piece(
	tool: SurfaceTool, from: Vector2, to: Vector2, shade: Color, height_at: Callable
) -> void:
	var side := Vector2(0.0, RIDGE_WIDTH * 0.5)
	var low := -0.04
	var crest_a := _ground(from, RIDGE_HEIGHT, height_at)
	var crest_b := _ground(to, RIDGE_HEIGHT, height_at)
	for way: float in [-1.0, 1.0]:
		var foot_a := _ground(from + side * way, low, height_at)
		var foot_b := _ground(to + side * way, low, height_at)
		var corners := [crest_a, foot_a, foot_b, crest_a, foot_b, crest_b]
		if way > 0.0:
			corners.reverse()
		for i in corners.size():
			var corner: Vector3 = corners[i]
			tool.set_color(shade.lightened(0.12) if corner in [crest_a, crest_b] else shade)
			tool.add_vertex(corner)


func _ground(spot: Vector2, lift: float, height_at: Callable) -> Vector3:
	var flat := spot.rotated(-_turn)
	var ground: float = height_at.call(flat.x + _center.x, flat.y + _center.y)
	return Vector3(flat.x, ground + lift - position.y, flat.y)
