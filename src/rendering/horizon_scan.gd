## Walks a land a few milliseconds at a time and collects what HorizonField needs: the meshes that
## throw a shadow, at their finest level of detail, and the places they stand in. It also gathers
## the shaders worn by the land, for HorizonShadowCode. Main thread only: it asks the scene and
## reads the meshes back from the card.
class_name HorizonScan
extends RefCounted

## A surface with a shader of this name is made of leaves: light passes under it.
const LEAVES := "leaves.gdshader"
## Tells the leaves when their shader is a copy made in memory, which has no path (CanopyVolume).
const LEAVES_LINE := "uniform sampler2D leaves_tex"
## The hub KitBuilding turns: its shadow would stay printed where the sails stood.
const SAILS := &"Sails"

var jobs: Array[HorizonField.Job] = []
var shaders: Dictionary[Shader, bool] = {}
var occluders := 0

var _open: Array[Node] = []
var _skipped: Array[Node] = []
var _shown: Array[Node] = []
var _known: Dictionary[Array, int] = {}
var _sources: Array[Mesh] = []
var _masks: PackedInt32Array = []
var _read := 0


## Everything under `root` but the nodes in `skipped` (terrain, grass, the player). Nodes in
## `shown` count even while hidden: a land hides them when Wren is indoors.
func _init(root: Node, skipped: Array[Node], shown: Array[Node]) -> void:
	_open = [root]
	_skipped = skipped
	_shown = shown


## Works for `budget` microseconds. True when all is collected. A single mesh cannot be split.
func work(budget: int) -> bool:
	var until := Time.get_ticks_usec() + budget
	while Time.get_ticks_usec() < until:
		if not _open.is_empty():
			# The land can lose a node between two frames: no type until it is known to be alive.
			var node: Variant = _open.pop_back()
			if is_instance_valid(node) and not _is_left_out(node):
				if node is GeometryInstance3D:
					_visit(node as GeometryInstance3D)
				_open.append_array(node.get_children())
		elif _read < jobs.size():
			_read_mesh(_read)
			_read += 1
		else:
			return true
	return false


## True for what moves by itself: bodies, people, machines and the sails of a mill.
static func moves(node: Node) -> bool:
	return (
		node is Skeleton3D
		or node is RigidBody3D
		or node is CharacterBody3D
		or node is AnimatableBody3D
		or node is VillageLife
		or node is Machine
		or node is LittleDweller
		or node.name == SAILS
	)


## Which surfaces of `mesh`, one bit each, are made of leaves when `shape` wears it.
static func leaf_mask(shape: GeometryInstance3D, mesh: Mesh) -> int:
	var mask := 0
	for i in mini(mesh.get_surface_count(), 32):
		var paint := _paint_of(shape, mesh, i) as ShaderMaterial
		if paint == null or paint.shader == null:
			continue
		var shader := paint.shader
		if shader.resource_path.ends_with(LEAVES) or shader.code.contains(LEAVES_LINE):
			mask |= 1 << i
	return mask


static func _paint_of(shape: GeometryInstance3D, mesh: Mesh, surface: int) -> Material:
	if shape is MeshInstance3D:
		return (shape as MeshInstance3D).get_active_material(surface)
	if shape.material_override != null:
		return shape.material_override
	return mesh.surface_get_material(surface)


func _is_left_out(node: Node) -> bool:
	if node in _skipped or moves(node):
		return true
	return node is Node3D and not (node as Node3D).visible and not node in _shown


func _visit(shape: GeometryInstance3D) -> void:
	var many: MultiMesh = null
	var mesh: Mesh = null
	if shape is MeshInstance3D:
		mesh = (shape as MeshInstance3D).mesh
	elif shape is MultiMeshInstance3D:
		many = (shape as MultiMeshInstance3D).multimesh
		mesh = many.mesh if many != null else null
	if mesh == null:
		return
	for i in mesh.get_surface_count():
		var paint := _paint_of(shape, mesh, i) as ShaderMaterial
		if paint != null and paint.shader != null:
			shaders[paint.shader] = true
	if (
		shape.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		or shape.visibility_range_begin > 0.0
	):
		return
	var job := _job_of(mesh, leaf_mask(shape, mesh))
	var at := shape.global_transform
	if many == null:
		job.spots.append(at)
		occluders += 1
		return
	var shown := many.visible_instance_count
	for i in many.instance_count if shown < 0 else shown:
		job.spots.append(at * many.get_instance_transform(i))
		occluders += 1


func _job_of(mesh: Mesh, mask: int) -> HorizonField.Job:
	var key := [mesh, mask]
	if not _known.has(key):
		_known[key] = jobs.size()
		var job := HorizonField.Job.new()
		job.box = mesh.get_aabb()
		jobs.append(job)
		_sources.append(mesh)
		_masks.append(mask)
	return jobs[_known[key]]


func _read_mesh(index: int) -> void:
	var job := jobs[index]
	# Nothing of it reaches the height of an occluder: do not ask the card.
	if not job.spots.any(
		func(at: Transform3D) -> bool: return (at * job.box).size.y >= HorizonField.MIN_HEIGHT
	):
		job.spots.clear()
		return
	var mesh := _sources[index]
	var triangles := Mesh.PRIMITIVE_TRIANGLES
	for i in mesh.get_surface_count():
		if mesh is ArrayMesh and (mesh as ArrayMesh).surface_get_primitive_type(i) != triangles:
			continue
		var arrays := mesh.surface_get_arrays(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var order: Variant = arrays[Mesh.ARRAY_INDEX]
		var corners := PackedInt32Array() if order == null else order as PackedInt32Array
		job.surfaces.append([points, corners, _masks[index] & (1 << i) != 0])
