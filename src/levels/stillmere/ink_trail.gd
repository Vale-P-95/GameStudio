## A thread of living ink on the ground and water that runs along a tracking
## path and flows toward where it leads (I-26): a physical trace instead of a
## marker on the map. Built in short pieces so far ones are not drawn.
class_name InkTrail
extends Node3D

const SHADER_PATH := "res://src/levels/stillmere/ink_trail.gdshader"

## Width of the thread, metres.
@export var width: float = 0.22
## Distance between two points of the ribbon, metres.
@export var step: float = 1.0
## Height over the ground or the water.
@export var lift: float = 0.07
## Sideways wander, metres: a thread, not a ruled line.
@export var wander: float = 0.6
## Points in one piece.
@export var piece_points: int = 12
## A piece is drawn within this distance of the camera.
@export var visible_to: float = 45.0

var _points: PackedVector3Array = PackedVector3Array()


## Lays the thread along `route` (x and z used). `surface` is a
## Callable(x, z) giving the height of the ground or water.
func build(route: PackedVector3Array, surface: Callable) -> void:
	_points = sample(route, step, wander)
	for i in _points.size():
		_points[i].y = float(surface.call(_points[i].x, _points[i].z)) + lift
	var material := ShaderMaterial.new()
	material.shader = load(SHADER_PATH)
	var first := 0
	while first < _points.size() - 1:
		var last := mini(first + piece_points, _points.size() - 1)
		add_child(_piece(first, last, material))
		first = last


## The points of the thread, from the start of the route to its end.
func points() -> PackedVector3Array:
	return _points


## `route` resampled every `spacing` metres, swaying by `sway` metres.
static func sample(route: PackedVector3Array, spacing: float, sway: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	if route.size() < 2 or spacing <= 0.0:
		return out
	var walked := 0.0
	for i in route.size() - 1:
		var a := route[i]
		var b := route[i + 1]
		var length := Vector2(b.x - a.x, b.z - a.z).length()
		if length <= 0.0:
			continue
		var side := Vector3(-(b.z - a.z), 0.0, b.x - a.x) / length
		var along := 0.0 if out.is_empty() else spacing - fmod(walked, spacing)
		while along < length:
			var total := walked + along
			out.append(a.lerp(b, along / length) + side * sin(total * 0.45) * sway)
			along += spacing
		walked += length
	out.append(route[route.size() - 1])
	return out


func _piece(first: int, last: int, material: Material) -> MeshInstance3D:
	var centre := _points[(first + last) / 2]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in range(first, last + 1):
		var ahead := _points[mini(i + 1, _points.size() - 1)] - _points[maxi(i - 1, 0)]
		var side := Vector3(-ahead.z, 0.0, ahead.x).normalized() * width * 0.5
		for edge in 2:
			tool.set_uv(Vector2(edge, i * step))
			tool.set_normal(Vector3.UP)
			tool.add_vertex(_points[i] + side * (1.0 if edge == 0 else -1.0) - centre)
	var mesh := MeshInstance3D.new()
	mesh.mesh = tool.commit()
	mesh.material_override = material
	mesh.position = centre
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mesh.visibility_range_end = visible_to
	mesh.visibility_range_end_margin = 8.0
	mesh.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	return mesh
