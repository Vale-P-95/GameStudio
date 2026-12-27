## PROTOTYPE - NOT FOR PRODUCTION
## Floating motes in a box: they light up only in the sun. One draw call, three corners a mote,
## all the motion in the shader; set `seconds` from the game clock.
class_name AirMotes
extends MultiMeshInstance3D

const PAINT := preload("res://vapore/granelli.gdshader")

## Clock of the motion (s).
var seconds := 0.0:
	set(value):
		seconds = value
		paint.set_shader_parameter("seconds", value)
var paint := ShaderMaterial.new()


## Fills `box` (world space) with `count` motes. Look: change the parameters of `paint`.
func fill(box: AABB, count: int, random_seed := 4) -> void:
	paint.shader = PAINT
	paint.set_shader_parameter("box_from", box.position)
	paint.set_shader_parameter("box_size", box.size)
	material_override = paint
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# The motes are placed by the shader: tell the engine where they are.
	top_level = true
	custom_aabb = box.grow(1.0)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	many.mesh = _triangle()
	many.instance_count = count
	var rng := RandomNumberGenerator.new()
	rng.seed = random_seed
	for i in count:
		many.set_instance_transform(i, Transform3D.IDENTITY)
		var data := Color(rng.randf(), rng.randf(), rng.randf(), rng.randf())
		many.set_instance_custom_data(i, data)
	multimesh = many


## The smallest triangle around the unit circle, with the place in the circle as UV.
static func _triangle() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 3:
		var angle := PI / 2.0 - i * TAU / 3.0
		var corner := Vector2(cos(angle), sin(angle)) * 2.0
		tool.set_normal(Vector3.BACK)
		tool.set_uv(corner)
		tool.add_vertex(Vector3(corner.x, corner.y, 0.0))
	return tool.commit()
