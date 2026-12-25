## Crowns with a body: the sun fades as it goes through the leaves, so the clumps toward it are
## bright and the far side and the grooves are deep and cold; the top sees more sky than the
## underside. The depth of every leaf inside its crown is worked out once for each model
## (CanopyDepth) and kept in eight bytes of the vertex, for all its levels of detail: a tree on
## the horizon is shaded like the one beside the camera, and nothing changes on the way.
##
## The shadow on the ground is not touched. Off unless asked: until then nothing is made or
## changed. It dresses the trees that stand when it is switched on.
class_name CanopyVolume
extends Node

const ARGUMENT := "--canopy-volume"
const LEAVES := preload("res://assets/art/shaders/storybook_leaves.gdshader")
## A move of the sun (radians) that is worth telling the leaves.
const SUN_STEP := 0.002

## Thickness of the crowns for the sun: 1 = the leaf area of the models, which lets no light
## into the heart; less keeps the crown as bright as before.
@export_range(0.1, 3.0) var density := 0.5:
	set(value):
		density = value
		_tell(&"cv_density", value)

## The land whose trees are dressed and its sun: the parent's, when it is a land.
var land: Node3D
var sun: DirectionalLight3D

## For the measures: trees dressed, vertices given depth, milliseconds of the first switch.
var trees_shown := 0
var vertices := 0
var build_ms := 0

var _start_on := false
var _on := false
var _shader: Shader
var _sun := Vector3.ZERO
var _plain_of: Dictionary[MeshInstance3D, Mesh] = {}
## Kept while off too, so that a second switch is free.
var _dressed_of: Dictionary[Mesh, ArrayMesh] = {}
var _paint_of: Dictionary[ShaderMaterial, ShaderMaterial] = {}


func _init(on := false) -> void:
	name = "CanopyVolume"
	_start_on = on
	set_process(false)


func _ready() -> void:
	set_process(false)  # Godot turns it on at ready
	if _start_on or ARGUMENT in OS.get_cmdline_user_args():
		if not get_parent().is_node_ready():
			await get_parent().ready
		set_enabled(true)


func _exit_tree() -> void:
	set_enabled(false)


## True while the technique is in use.
func is_enabled() -> bool:
	return _on


## Switches the technique on or off at run time. Returns false, leaving the land as it was, when
## the shader of the leaves is not the one it knows.
func set_enabled(on: bool) -> bool:
	if on == _on:
		return true
	if not on:
		_on = false
		set_process(false)
		for tree: Variant in _plain_of:
			if is_instance_valid(tree):
				(tree as MeshInstance3D).mesh = _plain_of[tree]
		if land != null and is_instance_valid(land):
			HorizonShadows.adopt(land, LEAVES)
		_plain_of.clear()
		trees_shown = 0
		return true
	if _shader == null:
		var code := CanopyVolumeCode.patched(HorizonShadowCode.unpatched(LEAVES.code))
		if code == "":
			push_warning("CanopyVolume: the shader of the leaves changed, crowns stay flat")
			return false
		_shader = Shader.new()
		_shader.code = code
	var world := get_parent() as StillmereWorld
	if world != null:
		land = world
		sun = world.sun
	var started := Time.get_ticks_msec()
	_on = true
	_dress()
	HorizonShadows.adopt(land, _shader)
	_sun = Vector3.ZERO
	set_process(true)
	build_ms = Time.get_ticks_msec() - started
	return true


func _process(_delta: float) -> void:
	var toward := sun.global_basis.z.normalized()
	if toward.angle_to(_sun) >= SUN_STEP or _sun == Vector3.ZERO:
		_sun = toward
		_tell(&"cv_sun", toward)


func _tell(value: StringName, to: Variant) -> void:
	for plain in _paint_of:
		_paint_of[plain].set_shader_parameter(value, to)


func _dress() -> void:
	var fresh: Array[Mesh] = []
	for node: Node in land.find_children("*", "MeshInstance3D", true, false):
		var tree := node as MeshInstance3D
		if (
			tree.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			or not tree.mesh is ArrayMesh
			or crown_surface(tree.mesh) < 0
		):
			continue
		_plain_of[tree] = tree.mesh
		if not _dressed_of.has(tree.mesh) and not fresh.has(tree.mesh):
			fresh.append(tree.mesh)
	# Reading and making meshes needs this thread; the sums are shared among the others.
	var crowns: Array[Array] = []
	var packed: Array[Array] = []
	for mesh in fresh:
		crowns.append(mesh.surface_get_arrays(crown_surface(mesh)))
	packed.resize(fresh.size())
	if not fresh.is_empty():
		var work := func(i: int) -> void: packed[i] = _depths(crowns[i])
		var group := WorkerThreadPool.add_group_task(work, fresh.size())
		WorkerThreadPool.wait_for_group_task_completion(group)
	for i in fresh.size():
		_dressed_of[fresh[i]] = _with_depths(fresh[i], packed[i])
	for tree in _plain_of:
		tree.mesh = _dressed_of[_plain_of[tree]]
	trees_shown = _plain_of.size()


## The surface that holds the sprays of a crown, -1 when there is none. Small plants of flat
## leaves wear the same shader but are not crowns: their sprays do not dissolve edge-on.
static func crown_surface(mesh: Mesh) -> int:
	for i in mesh.get_surface_count():
		var paint := mesh.surface_get_material(i) as ShaderMaterial
		if paint != null and paint.shader == LEAVES:
			var dissolve: Variant = paint.get_shader_parameter("edge_dissolve")
			return i if dissolve == null or float(dissolve) > 0.0 else -1
	return -1


static func _depths(arrays: Array) -> Array[PackedByteArray]:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	return CanopyDepth.of(points, arrays[Mesh.ARRAY_INDEX]).pack(points)


## A copy of the mesh, levels of detail included, whose crown carries the numbers and the paint
## that reads them.
func _with_depths(mesh: Mesh, numbers: Array[PackedByteArray]) -> ArrayMesh:
	var crown := crown_surface(mesh)
	var made := ArrayMesh.new()
	for i in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(i)
		# What the change between levels reads (GradualLevels) stays with the crown.
		var format: int = (mesh as ArrayMesh).surface_get_format(i) & LevelMeshes.KEPT_FORMAT
		var paint := mesh.surface_get_material(i)
		if i == crown:
			arrays[Mesh.ARRAY_CUSTOM0] = numbers[0]
			arrays[Mesh.ARRAY_CUSTOM1] = numbers[1]
			format |= (
				(Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
				| (Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
			)
			vertices += numbers[0].size() / 4
			paint = _paint(paint as ShaderMaterial)
		made.add_surface_from_arrays(
			Mesh.PRIMITIVE_TRIANGLES, arrays, [], _levels_of(mesh, i), format
		)
		made.surface_set_material(i, paint)
	return made


func _paint(plain: ShaderMaterial) -> ShaderMaterial:
	if not _paint_of.has(plain):
		var paint := plain.duplicate() as ShaderMaterial
		paint.shader = _shader
		paint.set_shader_parameter(&"cv_density", density)
		_paint_of[plain] = paint
	return _paint_of[plain]


## The lighter index lists of a surface by distance, as add_surface_from_arrays wants them.
static func _levels_of(mesh: Mesh, i: int) -> Dictionary:
	var surface := RenderingServer.mesh_get_surface(mesh.get_rid(), i)
	var wide := int(surface["vertex_count"]) > 65536
	var levels := {}
	for level: Dictionary in surface.get("lods", []):
		var data: PackedByteArray = level["index_data"]
		var index := data.to_int32_array() if wide else PackedInt32Array()
		if not wide:
			index.resize(data.size() / 2)
			for k in index.size():
				index[k] = data.decode_u16(k * 2)
		levels[float(level["edge_length"])] = index
	return levels
