## Prints pressed in the snow: wolf, boots and sled runners, along the `tracks` of a layout. Each
## print is a flat card on the ground whose shader digs the shape, so hundreds of them cost one
## draw call per track.
class_name SnowTracks
extends Node3D

const SHADER := preload("res://assets/art/shaders/snow_print.gdshader")
## By kind: number of the shape in the shader, width and length of a print, metres between two
## prints along the way, and distance from the middle of the way (m).
const KINDS := {
	"wolf": {"shape": 0, "size": Vector2(0.44, 0.50), "step": 0.72, "side": 0.24},
	"boots": {"shape": 1, "size": Vector2(0.17, 0.36), "step": 0.62, "side": 0.13},
	"sled": {"shape": 2, "size": Vector2(1.10, 1.04), "step": 1.0, "side": 0.0},
}
## Over the ground, so the card never sinks in it (m).
const LIFT := 0.03
const VISIBLE_TO := 70.0
## Longest stretch drawn as one group, for culling (m).
const GROUP_METRES := 40.0
const SEED := 1010

var _height_at: Callable


## `tracks`: [{kind, pts: [[x, z], ...]}]; `height_at` is a Callable(x, z) -> float.
func setup(tracks: Array, height_at: Callable) -> void:
	_height_at = height_at
	var rng := RandomNumberGenerator.new()
	rng.seed = SEED
	var looks: Dictionary[String, ShaderMaterial] = {}
	for track: Dictionary in tracks:
		var kind := String(track["kind"])
		if not looks.has(kind):
			looks[kind] = _look(kind)
		var spots := _spots(track["pts"], KINDS[kind], rng)
		var share := ceili(GROUP_METRES / float(KINDS[kind]["step"]))
		for from in range(0, spots.size(), share):
			_add_group(spots.slice(from, from + share), KINDS[kind], looks[kind])


func _look(kind: String) -> ShaderMaterial:
	var look := ShaderMaterial.new()
	look.shader = SHADER
	look.set_shader_parameter("shape", int(KINDS[kind]["shape"]))
	look.set_shader_parameter("fade_to", VISIBLE_TO)
	return look


## Where the prints fall: left and right in turn, a little uneven, turned along the way.
func _spots(points: Array, spec: Dictionary, rng: RandomNumberGenerator) -> Array[Transform3D]:
	var curve := Curve2D.new()
	for point: Array in points:
		curve.add_point(Vector2(float(point[0]), float(point[1])))
	var spots: Array[Transform3D] = []
	var step := float(spec["step"])
	var side := float(spec["side"])
	for i in floori(curve.get_baked_length() / step):
		var run := (i + 0.5) * step
		var at := curve.sample_baked(run)
		var ahead := curve.sample_baked(run + 0.4)
		var way := (ahead - at).normalized() if ahead != at else Vector2.UP
		if side > 0.0:
			var turn := 1.0 if i % 2 == 0 else -1.0
			at += way.orthogonal() * (side * turn + rng.randf_range(-0.04, 0.04))
			at += way * rng.randf_range(-0.06, 0.06)
			way = way.rotated(rng.randf_range(-0.12, 0.12))
		spots.append(_on_ground(at, way))
	return spots


func _on_ground(at: Vector2, way: Vector2) -> Transform3D:
	var reach := 0.5
	var slope := Vector3(
		_height(at - Vector2(reach, 0.0)) - _height(at + Vector2(reach, 0.0)),
		reach * 2.0,
		_height(at - Vector2(0.0, reach)) - _height(at + Vector2(0.0, reach))
	)
	var up := slope.normalized()
	var ahead := Vector3(way.x, 0.0, way.y)
	ahead = (ahead - up * ahead.dot(up)).normalized()
	var place := Vector3(at.x, _height(at) + LIFT, at.y)
	return Transform3D(Basis(ahead.cross(up), up, -ahead), place)


func _height(at: Vector2) -> float:
	return float(_height_at.call(at.x, at.y))


func _add_group(spots: Array[Transform3D], spec: Dictionary, look: ShaderMaterial) -> void:
	var card := PlaneMesh.new()
	card.size = spec["size"]
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = card
	many.instance_count = spots.size()
	var origin := spots[0].origin
	for i in spots.size():
		many.set_instance_transform(i, Transform3D(spots[i].basis, spots[i].origin - origin))
	var group := MultiMeshInstance3D.new()
	group.position = origin
	group.multimesh = many
	group.material_override = look
	group.visibility_range_end = VISIBLE_TO + GROUP_METRES
	group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(group)
