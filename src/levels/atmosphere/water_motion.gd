## Moves the lake of a land: it keeps the shared water clock, swaps the flat water plane for
## a grid that follows the camera (dense near, sparse far) so the swell of the shader shows,
## and makes the moored boats ride the same waves. Add it as a child of a land scene.
class_name WaterMotion
extends Node

## Side of the depth map of the lake (texels) and the depth (m) that it calls full.
const BED_TEXELS := 256
const BED_DEEP := 1.5
## A hull rides the waves only if it lies this close to the still water (m): the boats turned into
## houses, hung under a pier or pulled up on the beach stay where they are.
const AFLOAT := 0.9
## Named after a boat but never afloat: houses, wrecks turned over on a pier, toys on a stall and
## the marked way of the punts.
const GROUNDED: Array[String] = ["house", "shop", "cabin", "offering", "lane", "upturned", "toy"]
## Hulls farther than this from the camera lie still: their rocking is under a pixel (m).
const RIDE_TO := 90.0

## Half size (m) and cells per side of the grid that follows the camera.
@export var half_size := 900.0
@export var cells := 160
## Node names containing one of these float with the waves.
@export var floating_names: PackedStringArray = ["boat", "punt"]
## How much of the wave a moored hull follows.
@export var follow := 0.9
## Height of the waves over those of the lake of Stillmere: a strait open to the sea has more.
@export var swell := 1.0

var time := 0.0
var _bed: Image
var _bed_size := 0.0
var _water: MeshInstance3D
## What rides the waves: hulls by their place, each with every drawn or solid part of it.
var _hulls: Dictionary[Vector3i, Hull] = {}
var _ready_done := false
var _wind: WindField


## Gives waves, riding hulls and rings round the feet to a land whose sea lies in the node "Water".
## `floating` are pieces of the names of what rides.
static func stir(world: Node3D, floating: PackedStringArray, height: float, half: float) -> void:
	var motion := WaterMotion.new()
	motion.name = "WaterMotion"
	motion.floating_names = floating
	motion.swell = height
	motion.half_size = half
	world.add_child(motion)
	var rings := WaterRippleField.new()
	rings.name = "WaterRipples"
	rings.material = (world.get_node("Water") as MeshInstance3D).material_override
	rings.surface = Callable(world, "lake_surface_at")
	world.add_child(rings)


func _process(delta: float) -> void:
	time += delta
	RenderingServer.global_shader_parameter_set(&"water_time", time)
	if not _ready_done:
		_setup()
		return
	if _water != null:
		var camera := get_viewport().get_camera_3d()
		if camera != null:
			# Snap to the grid step so the vertices do not swim as the camera moves.
			var step := half_size / cells * 2.0
			_water.position.x = snappedf(camera.global_position.x, step)
			_water.position.z = snappedf(camera.global_position.z, step)
	_ride_hulls()


## Wave offset (m) at a world (x, z) point now.
func height_at(point: Vector2) -> float:
	var direction := _wind.direction() if _wind != null else Vector2.RIGHT
	var strength := 1.0
	if _wind != null:
		strength = WindField.strength_at(
			_wind._time, _wind.strength, _wind.breathing, _wind.breathing_period
		)
	return WaterWaves.height(point, time, direction, strength) * swell


## How much of the swell reaches a point: none on the flat shore, all of it over deep water. The
## same curve as in storybook_water.gdshaderinc, so the hulls keep riding the drawn waves.
func calm_at(point: Vector2) -> float:
	if _bed == null:
		return 1.0
	var at := (point / _bed_size + Vector2(0.5, 0.5)) * BED_TEXELS
	var depth := _bed.get_pixel(
		clampi(int(at.x), 0, BED_TEXELS - 1), clampi(int(at.y), 0, BED_TEXELS - 1)
	)
	return smoothstep(0.04, 0.6, depth.r)


## Depth of the water over a square land `size` metres wide, centred on the origin: 0 on dry
## ground, 1 from BED_DEEP down.
static func bed_map(ground_at: Callable, level: float, size: float) -> Image:
	var image := Image.create_empty(BED_TEXELS, BED_TEXELS, false, Image.FORMAT_R8)
	for j in BED_TEXELS:
		for i in BED_TEXELS:
			var at := (Vector2(i + 0.5, j + 0.5) / BED_TEXELS - Vector2(0.5, 0.5)) * size
			var depth: float = (level - ground_at.call(at.x, at.y)) / BED_DEEP
			image.set_pixel(i, j, Color(clampf(depth, 0.0, 1.0), 0.0, 0.0))
	return image


func _setup() -> void:
	var world := get_parent()
	if world == null or world.get("layout") == null:
		return
	_ready_done = true
	for node in world.get_children():
		if node is WindField:
			_wind = node
	_water = world.get_node_or_null("Water") as MeshInstance3D
	if _water != null:
		_water.mesh = graded_grid(half_size, cells)
		var paint := _water.material_override as ShaderMaterial
		paint.set_shader_parameter("wave_height", swell)
		_bed_size = world.layout.terrain_size()
		_bed = bed_map(world.height_at, world.layout.water_level(), _bed_size)
		paint.set_shader_parameter("bed_map", ImageTexture.create_from_image(_bed))
		paint.set_shader_parameter("bed_size", _bed_size)
		# The vertices move in the shader: keep the box tall enough for culling.
		_water.custom_aabb = AABB(
			Vector3(-half_size, -2.0, -half_size), Vector3(half_size * 2.0, 4.0, half_size * 2.0)
		)
	for node: Node3D in world.find_children("*", "Node3D", true, false):
		var lower := String(node.name).to_lower()
		if GROUNDED.any(func(word: String) -> bool: return word in lower):
			continue
		for key in floating_names:
			if key in lower:
				_moor(node, world.layout.water_level())
				break


## Finds the hulls of a node: the pieces of a group drawn at once, the shapes of its body, or the
## node itself. Parts at the same place (levels of detail, shadow, body) are one hull.
func _moor(node: Node3D, level: float) -> void:
	var group := node as MultiMeshInstance3D
	if group != null and group.multimesh != null:
		for i in group.multimesh.instance_count:
			_add_part(node, i, group.multimesh.get_instance_transform(i), level)
	elif node is CollisionObject3D and node.get_child_count() > 1:
		for child in node.get_children():
			if child is Node3D:
				_add_part(child, -1, Transform3D.IDENTITY, level)
	elif not _rides_already(node):
		_add_part(node, -1, Transform3D.IDENTITY, level)


func _add_part(node: Node3D, piece: int, inside: Transform3D, level: float) -> void:
	var rest := node.global_transform * inside
	var at := rest.origin
	if absf(at.y - level) > AFLOAT or calm_at(Vector2(at.x, at.z)) <= 0.0:
		return
	var place := Vector3i((at * 10.0).round())
	if not _hulls.has(place):
		_hulls[place] = Hull.new()
		_hulls[place].at = at
	_hulls[place].parts.append([node, piece, rest])


func _rides_already(node: Node) -> bool:
	for hull: Hull in _hulls.values():
		for part: Array in hull.parts:
			if is_instance_valid(part[0]) and (part[0] as Node).is_ancestor_of(node):
				return true
	return false


func _ride_hulls() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	for hull: Hull in _hulls.values():
		if camera.global_position.distance_squared_to(hull.at) > RIDE_TO * RIDE_TO:
			continue
		var sway := sway_at(hull.at)
		for i in range(hull.parts.size() - 1, -1, -1):
			var part: Array = hull.parts[i]
			# A hull can be taken away again (the village follows the loaded save).
			if not is_instance_valid(part[0]):
				hull.parts.remove_at(i)
				continue
			var node: Node3D = part[0]
			var now: Transform3D = sway * (part[2] as Transform3D)
			if part[1] < 0:
				node.global_transform = now
			else:
				(node as MultiMeshInstance3D).multimesh.set_instance_transform(
					part[1], node.global_transform.affine_inverse() * now
				)


## How the waves move a hull that rests at `at`, about its own middle.
func sway_at(at: Vector3) -> Transform3D:
	var p := Vector2(at.x, at.z)
	var share := follow * calm_at(p)
	var lift := height_at(p) * share
	var slope_x := (height_at(p + Vector2(1.0, 0.0)) - height_at(p - Vector2(1.0, 0.0))) * 0.5
	var slope_z := (height_at(p + Vector2(0.0, 1.0)) - height_at(p - Vector2(0.0, 1.0))) * 0.5
	var tilt := (
		Basis(Vector3.BACK, atan(slope_x) * share) * Basis(Vector3.RIGHT, -atan(slope_z) * share)
	)
	return Transform3D(tilt, at + Vector3(0.0, lift, 0.0)) * Transform3D(Basis(), -at)


## A flat grid centred on the origin whose cells grow with distance from the centre.
static func graded_grid(half: float, cells_per_side: int) -> ArrayMesh:
	var coords := PackedFloat32Array()
	for i in cells_per_side + 1:
		var u := float(i) / cells_per_side * 2.0 - 1.0
		coords.append(signf(u) * pow(absf(u), 2.2) * half)
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	# Without tangents the ripples of the shader have no side to lean to: the lake looked like milk.
	var tangents := PackedFloat32Array()
	var indices := PackedInt32Array()
	for z in coords:
		for x in coords:
			verts.append(Vector3(x, 0.0, z))
			normals.append(Vector3.UP)
			tangents.append_array(PackedFloat32Array([1.0, 0.0, 0.0, 1.0]))
	var row := cells_per_side + 1
	for j in cells_per_side:
		for i in cells_per_side:
			var a := j * row + i
			indices.append_array(PackedInt32Array([a, a + 1, a + row, a + 1, a + row + 1, a + row]))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TANGENT] = tangents
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## One boat: where it rests and its parts, each as [node, index in its group or -1, rest].
class Hull:
	extends RefCounted
	var at := Vector3.ZERO
	var parts: Array = []
