## PROTOTYPE - NOT FOR PRODUCTION
## Sun, sky, floor and the things to look at, the same for the demo and the checks.
class_name Stage
extends Node3D

## Models of the game put here by prendi_modelli.py; without them only the made-up things show.
const FOLDER := "/home/user/tools/data/suddivisione/models/"
const MODELS := {
	"secchio": "environments/hollow_plains/interiors/furniture/bucket.glb",
	"sassi": "environments/hollow_plains/field_rocks/field_rocks_LOD1.glb",
	"giara": "environments/hollow_plains/jar_rope/jar_rope.glb",
	"giara_LOD1": "environments/hollow_plains/jar_rope/jar_rope_LOD1.glb",
	"tronco": "environments/hollow_plains/fallen_trunk/fallen_trunk.glb",
	"tronco_LOD1": "environments/hollow_plains/fallen_trunk/fallen_trunk_LOD1.glb",
	"ruota": "environments/scrivenhold/hold_mill_wheel/hold_mill_wheel.glb",
	"carretto": "environments/scrivenhold/hold_handcart/hold_handcart.glb",
	"roccia": "environments/cedar_deep/forest_boundary_rock/forest_boundary_rock.glb",
	"casa": "environments/scrivenhold/hold_mill_cottage_a/hold_mill_cottage_a.glb",
	"wren": "characters/wren/char_wren_v01.glb"
}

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


## The things: name, mesh, colour, and the true shape where there is one.
## `models`: names in MODELS to add.
static func things(models: Array) -> Array[Dictionary]:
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
	for name: String in models:
		var found := Shapes.from_file(FOLDER + MODELS[name])
		if found.is_empty():
			push_warning("Not on this disk: %s" % MODELS[name])
			continue
		found["name"] = name
		list.append(found)
	return list


## Puts `thing` in the scene as the game would: a node, a mesh, its own materials.
func put(thing: Dictionary, at := Vector3.ZERO) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = thing.name
	node.mesh = thing.mesh
	node.position = at
	if thing.has("tint"):
		var paint := StandardMaterial3D.new()
		paint.albedo_color = thing.tint
		paint.roughness = 0.75
		node.material_override = paint
	add_child(node)
	return node
