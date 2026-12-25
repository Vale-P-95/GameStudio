## PROTOTYPE - NOT FOR PRODUCTION
## Sun, sky, floor and the things to look at, the same for the demo and the checks.
class_name Stage
extends Node3D

var environment := WorldEnvironment.new()
var sun := DirectionalLight3D.new()
var floor_node := MeshInstance3D.new()


func _init() -> void:
	var look := Environment.new()
	look.background_mode = Environment.BG_COLOR
	look.background_color = Color(0.62, 0.7, 0.78)
	look.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	look.ambient_light_color = Color(0.6, 0.66, 0.75)
	look.ambient_light_energy = 0.7
	look.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	environment.environment = look
	add_child(environment)
	sun.rotation_degrees = Vector3(-42, 40, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var plane := PlaneMesh.new()
	plane.size = Vector2(30, 30)
	floor_node.mesh = plane
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.42, 0.4, 0.36)
	floor_node.material_override = paint
	add_child(floor_node)


## The things: name, mesh, colour, texture, and the true shape where there is one.
static func things(files: Array) -> Array[Dictionary]:
	var list: Array[Dictionary] = [
		{
			"name": "barile", "mesh": Shapes.barrel(10, 3), "tint": Color(0.55, 0.36, 0.2),
			"truth": Shapes.barrel(320, 96)
		},
		{
			"name": "vaso", "mesh": Shapes.pot(9, 1), "tint": Color(0.72, 0.4, 0.27),
			"truth": Shapes.pot(288, 32)
		},
		{"name": "sasso", "mesh": Shapes.rock(1), "tint": Color(0.5, 0.52, 0.5)}
	]
	for path: String in files:
		var found := Shapes.from_file(path)
		if found.is_empty():
			push_warning("Not a real model on this disk: %s" % path)
			continue
		found["name"] = path.get_file().get_basename()
		list.append(found)
	return list


## A material of one of the shaders of the prototype with the colours of `thing`.
static func paint(shader: String, thing: Dictionary) -> ShaderMaterial:
	var one := ShaderMaterial.new()
	one.shader = load(shader)
	one.set_shader_parameter(&"tint", thing.tint)
	if thing.get("map") != null:
		one.set_shader_parameter(&"albedo_map", thing.map)
	return one


## Puts the source mesh of `thing` in the scene.
func put(thing: Dictionary, at: Vector3) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = thing.mesh
	node.material_override = paint("res://plain.gdshader", thing)
	node.position = at
	add_child(node)
	return node
