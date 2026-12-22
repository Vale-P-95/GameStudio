## The tell of a low sweep (piano B1): a brush stroke of red ink that draws
## itself on the ground around the creature while the sweep winds up, and
## closes as the blow lands. It says "jump".
class_name LowSweepMark
extends MeshInstance3D

const SHADER := preload("res://src/shaders/ink_ground_stroke.gdshader")
## Longest radius drawn: far sweeps keep a readable ring near the body.
const MAX_RADIUS := 11.0
const WIDTH := 0.5
const SEGMENTS := 96
## The pen starts behind the creature, where the tail is.
const START_ANGLE := PI * 0.5

var _creature: Creature
var _material: ShaderMaterial
var _radius := -1.0


func _ready() -> void:
	_creature = get_parent() as Creature
	name = "LowSweepMark"
	_material = ShaderMaterial.new()
	_material.shader = SHADER
	_material.set_shader_parameter(&"ink", Creature.TELEGRAPH_DODGE)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_process(0.0)


func _process(_delta: float) -> void:
	var progress := -1.0 if _creature == null else _creature.low_sweep_progress()
	visible = progress >= 0.0
	if not visible:
		return
	ring_radius(minf(_creature.current_attack.reach, MAX_RADIUS))
	_material.set_shader_parameter(&"reveal", progress)
	rotation.y = _creature.visual.rotation.y
	position = Vector3(0.0, 0.07, 0.0)


## Sets the stroke's outer edge to `radius` metres.
func ring_radius(radius: float) -> void:
	if is_equal_approx(radius, _radius):
		return
	_radius = radius
	mesh = _ring(radius - WIDTH, radius)


## A flat ring with UV.x running round it and UV.y across it.
func _ring(inner: float, outer: float) -> ArrayMesh:
	var vertices := PackedVector3Array()
	var uvs := PackedVector2Array()
	for i in SEGMENTS + 1:
		var share := float(i) / SEGMENTS
		var angle := -START_ANGLE + share * TAU
		var direction := Vector3(cos(angle), 0.0, -sin(angle))
		# A hand-drawn circle is never quite round.
		var wobble := 1.0 + 0.025 * sin(share * TAU * 3.0) - 0.04 * share
		vertices.append(direction * inner * wobble)
		vertices.append(direction * outer * wobble)
		uvs.append(Vector2(share, 0.0))
		uvs.append(Vector2(share, 1.0))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	var ring := ArrayMesh.new()
	ring.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, arrays)
	ring.surface_set_material(0, _material)
	return ring
