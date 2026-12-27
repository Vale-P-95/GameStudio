## The sculpted rock walls of a land: one mesh every 24 m, already in level coordinates
## (design/levels/rock_sculpt.py and the gen_*rock.py of each land), with the rock and moss shader
## and its collision. The boulders of the streams and of the rims share the same rock.
class_name GorgeWalls
extends Node3D

const DIR := "res://assets/art/3d/environments/cedar_deep/cedar_rock_walls/"
const SHADER := preload("res://assets/art/shaders/gorge_rock.gdshader")
const MATERIALS := "res://assets/art/environments/materials/gorge/"
## Rocks of the 3D library (assets/art/environments/library3d/): height and depth of their own.
const LIBRARY := "res://assets/art/environments/library3d/%s"
## A boulder is smaller than one drawing of the wall: it wears a finer and shallower one.
const BOULDER_LOOK := {"rock_metres": 3.0, "rock_depth": 0.14}
const BOULDERS := "res://src/levels/cedar_deep/data/cedar_deep_boulders.json"
## A stone smaller than this does not stop the player (radius, m).
const STEP_OVER := 0.5
const BOULDER_VISIBLE_TO := 160.0
## Side of the cells the boulders are grouped in (m).
const BOULDER_CELL := 32.0
const LAYER_WORLD := 1
## Pieces of each place of Cedar Deep.
const TILES: Dictionary[String, int] = {"gorge": 6, "yard": 2, "hollow": 2}
## Detail of the mesh that casts the shadow of a wall, against the one on screen.
const SHADOW_DETAIL := 0.12
const VISIBLE_TO := 420.0
## The crag of the village (plate 02): cool dark grey under golden moss, split by upright cracks.
## The rock of the gorge, drawn finer because the player stands against it.
const YARD := "yard"
const YARD_LOOK := {
	"rock": "narrows_gorge_cliff",
	"rock_metres": 3.0,
	"rock_depth": 0.20,
	"rock_hue": 0.30,
	"crease_light": 0.50,
	"shade_break": 1.0,
	"relief": 1.7,
	"rock_tint": Vector3(0.43, 0.50, 0.72),
	"shadow_tint": Color(0.66, 0.62, 0.62),
	"fold_shape": Vector2(0.45, 5.0),
	"ink_color": Color(0.16, 0.15, 0.21),
	"moss_light": Color(0.62, 0.60, 0.20),
	"moss_deep": Color(0.24, 0.29, 0.10),
	"cushion_tint": Vector3(1.45, 1.3, 0.8),
	"moss_gain": 0.08,
}

var _dir := DIR
var _boulders := BOULDERS
var _tiles: Dictionary = TILES


## Walls of another land: folder of the pieces, how many each place has, file of the boulders.
func use(dir: String, tiles: Dictionary, boulders: String) -> void:
	_dir = dir
	_tiles = tiles
	_boulders = boulders


## Adds the walls. `patches` are the colours of the land (see GroundPatches), `look` replaces
## uniforms of the rock shader; its "rock" names the rock of the library that the land wears.
func build(patches: Dictionary, look := {}) -> void:
	var rock := ShaderMaterial.new()
	rock.shader = SHADER
	if not look.has("rock"):
		_paint(rock, MATERIALS + "gorge_rock")
	rock.set_shader_parameter("moss_albedo", load(MATERIALS + "cedar_moss_albedo_height.webp"))
	_dress(rock, look)
	GroundPatches.apply(rock, patches)
	var crag := rock
	if YARD in _tiles:
		crag = rock.duplicate() as ShaderMaterial
		_dress(crag, YARD_LOOK)
	for place: String in _tiles:
		for tile in int(_tiles[place]):
			var path := _dir + "walls_%s_%d.glb" % [place, tile]
			if ResourceLoader.exists(path):
				_add_tile(path, crag if place == YARD else rock)
	if look.has("rock"):
		rock = rock.duplicate() as ShaderMaterial
		_dress(rock, BOULDER_LOOK)
	_add_boulders(rock)


## Colour with height and normal with roughness of a rock, from the start of their file names.
func _paint(rock: ShaderMaterial, drawing: String) -> void:
	rock.set_shader_parameter("rock_albedo", load(drawing + "_albedo_height.webp"))
	rock.set_shader_parameter("rock_normal", load(drawing + "_normal_rough.webp"))


## Lays the uniforms of a look on the rock; "rock" is a rock of the library.
func _dress(rock: ShaderMaterial, look: Dictionary) -> void:
	for key: String in look:
		if key == "rock":
			_paint(rock, LIBRARY % look[key])
		else:
			rock.set_shader_parameter(key, look[key])


func _add_tile(path: String, rock: ShaderMaterial) -> void:
	var part := MeshInstance3D.new()
	part.name = path.get_file().get_basename()
	part.mesh = _mesh_in(path)
	part.material_override = rock
	part.visibility_range_end = VISIBLE_TO
	add_child(part)
	_add_shadow(part)
	var body := StaticBody3D.new()
	body.name = part.name + "_body"
	body.collision_layer = LAYER_WORLD
	var shape := CollisionShape3D.new()
	shape.shape = part.mesh.create_trimesh_shape()
	body.add_child(shape)
	add_child(body)


## The shadow of a wall comes from a lighter level of detail: the sun draws it in every cascade.
func _add_shadow(part: MeshInstance3D) -> void:
	var caster := MeshInstance3D.new()
	caster.name = "Shadow"
	caster.mesh = part.mesh
	caster.material_override = part.material_override
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	caster.lod_bias = SHADOW_DETAIL
	caster.visibility_range_end = VISIBLE_TO
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	part.add_child(caster)


func _add_boulders(rock: ShaderMaterial) -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_boulders))
	var body := StaticBody3D.new()
	body.name = "Boulders_body"
	body.collision_layer = LAYER_WORLD
	add_child(body)
	# The engine picks one level of detail for a whole group: small groups let the far ones go light.
	var groups: Dictionary[Vector3i, Array] = {}
	for spot: Array in data["boulders"]:
		var key := Vector3i(
			floori(float(spot[1]) / BOULDER_CELL),
			int(spot[0]),
			floori(float(spot[3]) / BOULDER_CELL)
		)
		if not groups.has(key):
			groups[key] = []
		var turn := Basis(Vector3.UP, deg_to_rad(float(spot[4])))
		var at := Vector3(spot[1], spot[2], spot[3])
		groups[key].append(Transform3D(turn.scaled(Vector3.ONE * float(spot[5])), at))
	var meshes: Dictionary[int, Mesh] = {}
	var lights: Dictionary[int, Mesh] = {}
	var hulls: Dictionary[int, PackedVector3Array] = {}
	for key in groups:
		if not meshes.has(key.y):
			meshes[key.y] = _mesh_in(_dir + "boulder_%d.glb" % key.y)
			lights[key.y] = light_stone(meshes[key.y])
			hulls[key.y] = meshes[key.y].create_convex_shape().points
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = meshes[key.y]
		many.instance_count = groups[key].size()
		for i in many.instance_count:
			var at: Transform3D = groups[key][i]
			many.set_instance_transform(i, at)
			if at.basis.y.length() > STEP_OVER:
				_add_hull(body, hulls[key.y], at)
		var part := MultiMeshInstance3D.new()
		part.name = "Boulders_%d_%d_%d" % [key.y, key.x, key.z]
		part.multimesh = many
		part.material_override = rock
		part.visibility_range_end = BOULDER_VISIBLE_TO
		add_child(part)
		_add_boulder_shadow(part, lights[key.y])


## The same for a group of boulders. The group is as wide as its cell, so near the player the engine
## would always take the finest level: the caster has a mesh that starts lighter.
func _add_boulder_shadow(part: MultiMeshInstance3D, light: Mesh) -> void:
	var many := part.multimesh.duplicate() as MultiMesh
	many.mesh = light
	var caster := MultiMeshInstance3D.new()
	caster.name = "Shadow"
	caster.multimesh = many
	caster.material_override = part.material_override
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	caster.visibility_range_end = part.visibility_range_end
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	part.add_child(caster)


## A copy of a stone with a few hundred triangles, and its own lighter levels for the distance.
static func light_stone(mesh: Mesh) -> Mesh:
	var levels := LevelMeshes.of(mesh)
	if levels == null or levels.meshes.is_empty():
		return mesh
	var tool := ImporterMesh.new()
	var arrays := levels.meshes[-1].surface_get_arrays(0)
	tool.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	tool.generate_lods(60.0, 25.0, [])
	return tool.get_mesh()


## A physics shape takes no scale: the points of the hull are scaled instead.
func _add_hull(body: StaticBody3D, hull: PackedVector3Array, at: Transform3D) -> void:
	var shape := ConvexPolygonShape3D.new()
	shape.points = Transform3D(at.basis, Vector3.ZERO) * hull
	var part := CollisionShape3D.new()
	part.shape = shape
	part.position = at.origin
	body.add_child(part)


func _mesh_in(path: String) -> Mesh:
	var scene: Node = (load(path) as PackedScene).instantiate()
	var found: MeshInstance3D = scene.find_children("*", "MeshInstance3D", true, false)[0]
	var mesh := found.mesh
	scene.free()
	return mesh
