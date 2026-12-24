## Gold sparks of living ink that spiral up with their tails, and optionally a ring of light
## brushed on the ground (assets/art/shaders/ink_sparks.gdshader). One draw, no light, no CPU
## particles: the shader moves everything.
class_name InkSparks
extends MeshInstance3D

const SHADER := "res://assets/art/shaders/ink_sparks.gdshader"
## Quads along one tail, and around the ground ring.
const TAIL_STEPS := 7
const RING_STEPS := 64
## Height of the ground ring over the ground (m).
const LIFT := 0.04
const PART_TAIL := 0.0
const PART_HEAD := 1.0
const PART_GROUND := 2.0


## `count` sparks; `params` are shader parameters by name (radii, rise, spark size...). With a
## `level` Callable(point) -> height of the ground, the ring of light is drawn too.
static func create(count: int, params: Dictionary = {}, level := Callable()) -> InkSparks:
	var sparks := InkSparks.new()
	sparks.name = "InkSparks"
	var paint := ShaderMaterial.new()
	paint.shader = load(SHADER)
	for key: String in params:
		paint.set_shader_parameter(key, params[key])
	sparks.mesh = build(
		count,
		level,
		float(params.get("ground_radius", 1.35)),
		float(params.get("ground_width", 0.45))
	)
	sparks.material_override = paint
	sparks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var reach := float(params.get("outer_radius", 1.45)) + 1.0
	var top := float(params.get("rise", 1.3)) + 0.5
	sparks.custom_aabb = AABB(Vector3(-reach, -0.5, -reach), Vector3(reach * 2.0, top, reach * 2.0))
	return sparks


## How much of them shows, 0..1; at 0 nothing is drawn.
func set_strength(value: float) -> void:
	visible = value > 0.0
	(material_override as ShaderMaterial).set_shader_parameter(&"strength", clampf(value, 0.0, 1.0))


## The tails, the heads and, with a valid `level`, the ground ring.
static func build(count: int, level: Callable, radius: float, width: float) -> ArrayMesh:
	var points := PackedVector3Array()
	var across := PackedVector2Array()
	var kinds := PackedVector2Array()
	var indices := PackedInt32Array()
	if level.is_valid():
		for i in RING_STEPS + 1:
			var share := float(i) / RING_STEPS
			var out := Vector3(cos(share * TAU), 0.0, sin(share * TAU))
			for side: float in [-1.0, 1.0]:
				var spot := out * (radius + side * width)
				spot.y = float(level.call(spot)) + LIFT
				points.append(spot)
				across.append(Vector2(side, share))
				kinds.append(Vector2(0.0, PART_GROUND))
		_join(indices, 0, RING_STEPS)
	for spark in count:
		var first := points.size()
		for step_at in TAIL_STEPS + 1:
			for side: float in [-1.0, 1.0]:
				points.append(Vector3.ZERO)
				across.append(Vector2(side, float(step_at) / TAIL_STEPS))
				kinds.append(Vector2(spark, PART_TAIL))
		_join(indices, first, TAIL_STEPS)
		first = points.size()
		for corner: Vector2 in [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, -1), Vector2(1, 1)]:
			points.append(Vector3.ZERO)
			across.append(corner)
			kinds.append(Vector2(spark, PART_HEAD))
		_join(indices, first, 1)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = across
	arrays[Mesh.ARRAY_TEX_UV2] = kinds
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh_made := ArrayMesh.new()
	mesh_made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh_made


## Triangles of a strip of `quads` whose vertices come in pairs from `first`.
static func _join(indices: PackedInt32Array, first: int, quads: int) -> void:
	for i in quads:
		var a := first + i * 2
		for k: int in [0, 1, 2, 1, 3, 2]:
			indices.append(a + k)
