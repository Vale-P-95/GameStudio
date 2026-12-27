## Modelled props of the Stillmere arenas, from the Blender kit (tools/blender/village_kit/sink.py):
## reed islets, wrecks and mooring posts of the Sink, yellow fever reeds, the lever of the log
## trap, the gravel bar of the ford and the springs of living ink. Positions come from the
## layout; the pieces bring their own collision, so banks slope and Wren walks up on them.
class_name SinkProps
extends RefCounted

const DIR := "res://assets/art/3d/environments/stillmere/"
const INK_SHADER := "res://assets/art/shaders/living_ink.gdshader"
const FEVER_FOG := "res://src/vfx/drifting_fog.tscn"
const LAYER_WORLD := 1
const LODS: Array[String] = ["", "_LOD1", "_LOD2"]
## Distance (m) where each level of detail ends, for single pieces and for reeds.
const LOD_ENDS: Array[float] = [38.0, 95.0, 420.0]
const REED_ENDS: Array[float] = [22.0, 60.0, 320.0]
## Side of a group of reeds (m): each group picks its own level of detail.
const REED_CELL := 8.0
## Square metres of water for each clump of fever reeds.
const REED_AREA := 10.0
const REEDS: Array[String] = ["marsh_fever_reeds_a", "marsh_fever_reeds_b"]
const ISLETS: Array[String] = ["marsh_islet_a", "marsh_islet_b"]
const ALDERS: Array[String] = ["marsh_alder_a", "marsh_alder_b"]
const ISLET_RADIUS := 9.0
const WRECKS: Array[String] = ["marsh_wreck_a", "marsh_wreck_b"]
const INK_RIM_RADIUS := 3.5
const FEVER_TINT := Color(0.80, 0.74, 0.36)

static var _meshes: Dictionary[String, Mesh] = {}


## Lets go of what the land just left has loaded (LandMemory).
static func forget() -> void:
	_meshes.clear()


## A solid piece at `at` (its origin is on the ground or on the water line), turned by `yaw`
## degrees. Without a collision file, or with `solid` off, it is only seen.
static func add_piece(
	parent: Node3D,
	node_name: String,
	piece: String,
	at: Vector3,
	yaw := 0.0,
	size := 1.0,
	solid := true
) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = node_name
	body.collision_layer = LAYER_WORLD
	body.position = at
	body.rotation_degrees.y = yaw
	var parts: Array = []
	for level in LODS.size():
		var part := MeshInstance3D.new()
		part.name = "LOD%d" % level
		part.mesh = _mesh(piece, level)
		part.scale = Vector3.ONE * size
		_set_range(part, LOD_ENDS, level)
		body.add_child(part)
		parts.append(part)
	LodBounds.share(body, parts)
	if solid:
		for shape in _shapes(piece, size):
			body.add_child(shape)
	parent.add_child(body)
	return body


## The islets of reeds: { id, x, z, r } each, with their banks in the water at `water_y`.
static func add_islets(parent: Node3D, islets: Array, water_y: float) -> void:
	for i in islets.size():
		var islet: Dictionary = islets[i]
		var at := Vector3(float(islet["x"]), water_y, float(islet["z"]))
		var size := float(islet["r"]) / ISLET_RADIUS
		var bank := add_piece(parent, islet["id"], ISLETS[i % ISLETS.size()], at, _turn(i), size)
		if i % 2 == 0:
			# A lone alder makes every other islet a landmark over the fog.
			var root_at := Vector3(ISLET_RADIUS * 0.28, 0.62, -ISLET_RADIUS * 0.2) * size
			add_piece(bank, "Alder", ALDERS[(i / 2) % ALDERS.size()], root_at, _turn(i + 3))


## The wrecks, full covers of the fight: { id, x, z, yaw } each.
static func add_wrecks(parent: Node3D, wrecks: Array, water_y: float) -> void:
	for i in wrecks.size():
		var wreck: Dictionary = wrecks[i]
		var at := Vector3(float(wreck["x"]), water_y, float(wreck["z"]))
		add_piece(parent, wreck["id"], WRECKS[i % WRECKS.size()], at, float(wreck["yaw"]))


static func add_mooring_posts(parent: Node3D, posts: Array, water_y: float) -> void:
	for i in posts.size():
		var post: Dictionary = posts[i]
		var at := Vector3(float(post["x"]), water_y, float(post["z"]))
		add_piece(parent, post["id"], "marsh_mooring_post", at, _turn(i))


## Fills a disc of `radius` around `parent` with fever reeds, at the height `water_y` in the
## space of `parent`, and lays a low yellow mist over it. `seed_value` fixes the arrangement.
static func add_fever_reeds(parent: Node3D, radius: float, water_y: float, seed_value: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var cells: Dictionary[Vector3i, Array] = {}
	var count := roundi(PI * radius * radius / REED_AREA)
	for i in count:
		# A sunflower spiral spreads the clumps evenly; the jitter breaks its pattern.
		var angle := 2.39996 * i + rng.randf_range(-0.25, 0.25)
		var away := radius * sqrt((i + 0.5) / count) * rng.randf_range(0.92, 1.04)
		var at := Vector3(cos(angle) * away, water_y, sin(angle) * away)
		var turn := Basis(Vector3.UP, rng.randf() * TAU).scaled(
			Vector3.ONE * rng.randf_range(0.85, 1.2)
		)
		var kind := rng.randi() % REEDS.size()
		var cell := Vector3i(floori(at.x / REED_CELL), kind, floori(at.z / REED_CELL))
		if not cells.has(cell):
			cells[cell] = []
		cells[cell].append(Transform3D(turn, at))
	for cell in cells:
		_add_reed_group(parent, REEDS[cell.y], cells[cell])
	_add_fever_mist(parent, radius, water_y)


## A spring of living ink: the liquid, and the muddy rim when it opens on dry ground. Returns
## the material of the liquid; its `alive` parameter puts the spring to rest.
static func add_ink_spring(
	parent: Node3D, radius: float, height: float, with_rim: bool
) -> ShaderMaterial:
	# Under a rim the liquid runs on below the mud, so no gap shows at the uneven shore.
	var spread := radius * (1.22 if with_rim else 1.0)
	var material := ShaderMaterial.new()
	material.shader = load(INK_SHADER)
	material.set_shader_parameter("radius", spread)
	material.set_shader_parameter("ragged", 0.0 if with_rim else 1.6)
	var disc := PlaneMesh.new()
	disc.size = Vector2.ONE * spread * 2.0
	disc.material = material
	var liquid := MeshInstance3D.new()
	liquid.name = "InkPool"
	liquid.mesh = disc
	liquid.position.y = height
	liquid.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(liquid)
	if with_rim:
		var size := radius / INK_RIM_RADIUS
		var at := Vector3(0.0, height - 0.05, 0.0)
		add_piece(parent, "InkRim", "marsh_ink_rim", at, 0.0, size, false)
	return material


static func _add_reed_group(parent: Node3D, piece: String, spots: Array) -> void:
	var origin: Vector3 = spots[0].origin
	var groups: Array = []
	for level in LODS.size():
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.mesh = _mesh(piece, level)
		multi.instance_count = spots.size()
		for i in spots.size():
			var spot: Transform3D = spots[i]
			spot.origin -= origin
			multi.set_instance_transform(i, spot)
		var group := MultiMeshInstance3D.new()
		group.name = "Reeds"
		group.multimesh = multi
		group.position = origin
		_set_range(group, REED_ENDS, level)
		if level > 0:
			group.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(group, true)
		groups.append(group)
	LodBounds.share(parent, groups)


static func _add_fever_mist(parent: Node3D, radius: float, water_y: float) -> void:
	var mist := (load(FEVER_FOG) as PackedScene).instantiate() as GPUParticles3D
	mist.name = "FeverMist"
	mist.position.y = water_y + 0.7
	mist.amount = roundi(radius * 1.6)
	mist.visibility_aabb = AABB(
		Vector3(-radius - 6.0, -2.0, -radius - 6.0), Vector3(radius + 6.0, 3.0, radius + 6.0) * 2.0
	)
	mist.visibility_range_end = 160.0
	var spread := mist.process_material.duplicate() as ParticleProcessMaterial
	spread.emission_box_extents = Vector3(radius * 0.75, 0.3, radius * 0.75)
	mist.process_material = spread
	var card := mist.draw_pass_1.duplicate() as QuadMesh
	var haze := card.material.duplicate() as ShaderMaterial
	haze.set_shader_parameter("fog_color", FEVER_TINT)
	haze.set_shader_parameter("opacity", 0.30)
	card.material = haze
	card.size = Vector2(7.0, 2.2)
	mist.draw_pass_1 = card
	parent.add_child(mist)


static func _set_range(node: GeometryInstance3D, ends: Array[float], level: int) -> void:
	node.visibility_range_begin = 0.0 if level == 0 else ends[level - 1]
	node.visibility_range_end = ends[level]


static func _turn(index: int) -> float:
	return fmod(index * 137.5, 360.0)


static func _mesh(piece: String, level: int) -> Mesh:
	var key := piece + LODS[level]
	if not _meshes.has(key):
		_meshes[key] = LandDressing.mesh_from_scene("%s%s/%s.glb" % [DIR, piece, key])
	return _meshes[key]


static func _shapes(piece: String, size: float) -> Array[CollisionShape3D]:
	var found: Array[CollisionShape3D] = []
	var path := "%s%s/%s_collision.glb" % [DIR, piece, piece]
	if not ResourceLoader.exists(path):
		return found
	var scene := (load(path) as PackedScene).instantiate()
	for node in scene.find_children("*", "CollisionShape3D", true, false):
		var source := node as CollisionShape3D
		var at := source.transform
		var parent := source.get_parent()
		while parent is Node3D and parent != scene:
			at = (parent as Node3D).transform * at
			parent = parent.get_parent()
		var shape := CollisionShape3D.new()
		shape.shape = source.shape
		shape.transform = Transform3D(Basis.from_scale(Vector3.ONE * size), Vector3.ZERO) * at
		found.append(shape)
	scene.free()
	return found
