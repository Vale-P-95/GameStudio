## The keep of Wyrmcrest (F01) on its crag over the lake: the same castle, gatehouse and rock as the
## outside of the Sentina, joined by tools/blender/stillmere_keep.py. The keep road ends at its shut
## gate, so the walls are solid; from the village it is the far mark of plate 04.
class_name WyrmcrestKeep
extends RefCounted

const MODEL := "res://assets/art/3d/environments/stillmere/wyrmcrest_keep/wyrmcrest_keep_%s.glb"
## Middle of the castle: the gate, 19 m to the south, meets the end of the keep road.
const AT := Vector2(428.0, -440.0)
const GATE := Vector2(428.0, -421.0)
## Sill of the gate over the origin of the model (m).
const GATE_SILL := 8.9
## Where the second and the third model take over (m).
const LEVELS: Array[float] = [0.0, 75.0, 230.0]
## Metres around the middle where no tree grows: the walls are seen whole from the road.
const CLEAR := 62.0
const PAINT := "res://assets/art/3d/environments/sentina/textures/sentina_%s.jpg"
const ROCK := "res://assets/art/environments/library3d/stillmere_grey_erratic_%s.webp"
const IVY := "res://assets/art/3d/environments/sentina/textures/sentina_ivy.png"
## Metres covered by one tile of the stone of the far walls and of the crag, taller than wide.
const FAR_STONE_TILE := Vector3(4.0, 4.0, 4.0)
const FAR_THATCH_TILE := Vector3(2.5, 2.5, 2.5)
const ROCK_TILE := Vector3(6.0, 11.0, 6.0)
const GLOW := Color(1.0, 0.56, 0.2)
const GLOW_ENERGY := 1.4


## Disc [x, z, radius] that the dressing keeps free.
static func footprints() -> Array:
	return [[AT.x, AT.y, CLEAR]]


## `ground` is a Callable(x, z) -> height.
static func create(ground: Callable) -> Node3D:
	var root := Node3D.new()
	root.name = "WyrmcrestKeep"
	root.position = Vector3(AT.x, float(ground.call(GATE.x, GATE.y)) - GATE_SILL, AT.y)
	var paints := {}
	var box := AABB()
	for level in LEVELS.size():
		var mesh := _mesh(level, paints)
		if level == 0:
			box = mesh.get_aabb()
		var part := MeshInstance3D.new()
		part.name = "Level%d" % level
		part.mesh = mesh
		# The same box for all: the levels are measured from one point, or a gap opens between two.
		part.custom_aabb = box
		part.visibility_range_begin = LEVELS[level]
		if level + 1 < LEVELS.size():
			part.visibility_range_end = LEVELS[level + 1]
		root.add_child(part)
	root.add_child(_solid())
	return root


## The parts of one level as a single mesh, each with its paint.
static func _mesh(level: int, paints: Dictionary) -> ArrayMesh:
	var scene := (load(MODEL % ("LOD%d" % level)) as PackedScene).instantiate()
	var joined := ArrayMesh.new()
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var look := part.mesh.surface_get_material(i).resource_name.trim_prefix("keep_")
			if not paints.has(look):
				paints[look] = _paint(look)
			joined.add_surface_from_arrays(
				Mesh.PRIMITIVE_TRIANGLES, part.mesh.surface_get_arrays(i)
			)
			joined.surface_set_material(joined.get_surface_count() - 1, paints[look])
	scene.free()
	return joined


## The tint of every part is in the colour of the vertices: nine paints dress the whole castle.
static func _paint(look: String) -> StandardMaterial3D:
	var paint := StandardMaterial3D.new()
	paint.resource_name = "keep_" + look
	paint.vertex_color_use_as_albedo = true
	paint.roughness = 0.95
	paint.metallic_specular = 0.2
	match look:
		"stone":
			_dress(paint, PAINT % "ashlar", PAINT % "ashlar_normal")
		"stone_far":
			_dress(paint, PAINT % "ashlar", PAINT % "ashlar_normal", FAR_STONE_TILE)
		"rock":
			_dress(paint, ROCK % "albedo_height", ROCK % "normal_rough", ROCK_TILE)
		"thatch":
			_dress(paint, PAINT % "thatch", PAINT % "thatch_normal")
			paint.cull_mode = BaseMaterial3D.CULL_DISABLED
		"thatch_far":
			_dress(paint, PAINT % "thatch", PAINT % "thatch_normal", FAR_THATCH_TILE)
		"wood":
			_dress(paint, PAINT % "wood_dark", "")
		"plain", "small":
			paint.cull_mode = BaseMaterial3D.CULL_DISABLED
		"glow":
			paint.albedo_color = GLOW
			paint.emission_enabled = true
			paint.emission = GLOW
			paint.emission_energy_multiplier = GLOW_ENERGY
		"ivy":
			_dress(paint, IVY, "")
			paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			paint.alpha_scissor_threshold = 0.45
			paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	return paint


## With a `tile` the picture is laid from three sides in metres of the world, without UV.
static func _dress(
	paint: StandardMaterial3D, picture: String, bumps: String, tile := Vector3.ZERO
) -> void:
	paint.albedo_texture = load(picture)
	if bumps != "":
		paint.normal_enabled = true
		paint.normal_texture = load(bumps)
	if tile != Vector3.ZERO:
		paint.uv1_triplanar = true
		paint.uv1_world_triplanar = true
		paint.uv1_scale = Vector3.ONE / tile


static func _solid() -> StaticBody3D:
	var solid := StaticBody3D.new()
	solid.name = "Solid"
	solid.collision_layer = StillmereWorld.LAYER_WORLD
	var scene := (load(MODEL % "collision") as PackedScene).instantiate()
	for part: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var stop := CollisionShape3D.new()
		stop.shape = part.mesh.create_trimesh_shape()
		solid.add_child(stop)
	scene.free()
	return solid
