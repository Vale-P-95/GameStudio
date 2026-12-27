## A thread of living ink on the ground and water that runs along a tracking
## path and flows toward where it leads (I-26): a physical trace instead of a
## marker on the map. Built in short pieces so far ones are not drawn.
class_name InkTrail
extends Node3D

const SHADER_PATH := "res://src/levels/stillmere/ink_trail.gdshader"
const MOTES_PATH := "res://src/levels/stillmere/ink_motes.gdshader"

## Width of the thread, metres.
@export var width: float = 0.34
## Distance between two points of the ribbon, metres.
@export var step: float = 1.0
## Height over the ground or the water.
@export var lift: float = 0.16
## Sideways wander, metres: a thread, not a ruled line.
@export var wander: float = 0.6
## Points in one piece.
@export var piece_points: int = 12
## A piece is drawn within this distance of the camera.
@export var visible_to: float = 45.0

var _points: PackedVector3Array = PackedVector3Array()
var _pieces: Array[MeshInstance3D] = []
var _unrolled := 1.0


## Lays the thread along `route` (x and z used). `surface` is a
## Callable(x, z) giving the height of the ground or water.
func build(route: PackedVector3Array, surface: Callable) -> void:
	_points = sample(route, step, wander)
	for i in _points.size():
		_points[i].y = float(surface.call(_points[i].x, _points[i].z)) + lift
	var material := ShaderMaterial.new()
	material.shader = load(SHADER_PATH)
	var mote := QuadMesh.new()
	mote.size = Vector2(0.07, 0.07)
	var speck := ShaderMaterial.new()
	speck.shader = load(MOTES_PATH)
	mote.material = speck
	var first := 0
	while first < _points.size() - 1:
		var last := mini(first + piece_points, _points.size() - 1)
		var piece := _piece(first, last, material)
		piece.add_child(_motes(first, last, piece.position, mote))
		add_child(piece)
		_pieces.append(piece)
		first = last


## Draws the thread up to `share` of its length, 0..1, each piece growing after the one before;
## at 0 nothing is drawn.
func unroll(share: float) -> void:
	visible = share > 0.0
	if share == _unrolled:
		return
	_unrolled = share
	for i in _pieces.size():
		var grown := clampf(share * _pieces.size() - i, 0.0, 1.0)
		_pieces[i].visible = grown > 0.0
		_pieces[i].scale = Vector3.ONE * maxf(smoothstep(0.0, 1.0, grown), 0.001)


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


## Two specks per metre of thread, each with its own moment to lift off.
func _motes(first: int, last: int, centre: Vector3, mesh: Mesh) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = mesh
	many.instance_count = (last - first) * 2
	for i in many.instance_count:
		var at := _points[first + i / 2].lerp(_points[first + i / 2 + 1], (i % 2) * 0.5)
		many.set_instance_transform(i, Transform3D(Basis.IDENTITY, at - centre))
		many.set_instance_custom_data(i, Color(fposmod((first * 2 + i) * 0.618, 1.0), 0, 0))
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_range_end = visible_to
	return node
