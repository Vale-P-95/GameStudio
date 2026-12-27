## Moves the lake of a land: it keeps the shared water clock, swaps the flat water plane for
## a grid that follows the camera (dense near, sparse far) so the swell of the shader shows,
## and makes the moored boats ride the same waves. Add it as a child of a land scene.
class_name WaterMotion
extends Node

## Side of the depth map of the lake (texels) and the depth (m) that it calls full.
const BED_TEXELS := 256
const BED_DEEP := 1.5

## Half size (m) and cells per side of the grid that follows the camera.
@export var half_size := 900.0
@export var cells := 160
## Node names containing one of these float with the waves.
@export var floating_names: PackedStringArray = ["boat", "punt"]
## How much of the wave a moored hull follows.
@export var follow := 0.9

var time := 0.0
var _bed: Image
var _bed_size := 0.0
var _water: MeshInstance3D
var _floaters: Array[Node3D] = []
var _rest: Dictionary = {}
var _ready_done := false
var _wind: WindField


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
	for i in range(_floaters.size() - 1, -1, -1):
		# A hull can be taken away again (the village follows the loaded save).
		if is_instance_valid(_floaters[i]):
			_ride(_floaters[i])
		else:
			_floaters.remove_at(i)


## Wave offset (m) at a world (x, z) point now.
func height_at(point: Vector2) -> float:
	var direction := _wind.direction() if _wind != null else Vector2.RIGHT
	var strength := 1.0
	if _wind != null:
		strength = WindField.strength_at(
			_wind._time, _wind.strength, _wind.breathing, _wind.breathing_period
		)
	return WaterWaves.height(point, time, direction, strength)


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
		paint.set_shader_parameter("wave_height", 1.0)
		_bed_size = world.layout.terrain_size()
		_bed = bed_map(world.height_at, world.layout.water_level(), _bed_size)
		paint.set_shader_parameter("bed_map", ImageTexture.create_from_image(_bed))
		paint.set_shader_parameter("bed_size", _bed_size)
		# The vertices move in the shader: keep the box tall enough for culling.
		_water.custom_aabb = AABB(
			Vector3(-half_size, -2.0, -half_size), Vector3(half_size * 2.0, 4.0, half_size * 2.0)
		)
	for node in world.find_children("*", "Node3D", true, false):
		var lower := String(node.name).to_lower()
		for key in floating_names:
			if key in lower and node is Node3D and not _inside_floater(node):
				_floaters.append(node as Node3D)
				_rest[node] = (node as Node3D).transform
				break


func _inside_floater(node: Node) -> bool:
	for other in _floaters:
		if other.is_ancestor_of(node):
			return true
	return false


func _ride(node: Node3D) -> void:
	var rest: Transform3D = _rest[node]
	var parent := node.get_parent() as Node3D
	var origin := parent.global_transform * rest.origin if parent != null else rest.origin
	var p := Vector2(origin.x, origin.z)
	var share := follow * calm_at(p)
	var lift := height_at(p) * share
	var slope_x := (height_at(p + Vector2(1.0, 0.0)) - height_at(p - Vector2(1.0, 0.0))) * 0.5
	var slope_z := (height_at(p + Vector2(0.0, 1.0)) - height_at(p - Vector2(0.0, 1.0))) * 0.5
	var tilt := (
		Basis(Vector3.BACK, atan(slope_x) * share) * Basis(Vector3.RIGHT, -atan(slope_z) * share)
	)
	node.transform = Transform3D(tilt * rest.basis, rest.origin + Vector3(0.0, lift, 0.0))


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
