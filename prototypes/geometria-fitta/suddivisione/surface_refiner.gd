## PROTOTYPE - NOT FOR PRODUCTION
## Bends and cuts the triangles of near meshes on the card ("software tessellation"): a compute
## pass chooses for every triangle how fine it must be, six indirect MultiMeshes (one per patch:
## 1, 4, 16 ... 1024 triangles) draw them with the material of the game, lights and fog included.
##
## Far from the eye nothing changes: the object is drawn by its own MeshInstance3D. It comes in
## care only when some edge asks for more than itself, and at that moment the refined surface IS
## the source mesh, so the swap cannot be seen.
##
## Shadows: the lists hold what the camera sees, so they cast none; the source mesh stays as a
## shadows-only caster, whole. One refiner per material (one shader and its textures).
## Not thread safe: call from the main thread; the card is reached on the render thread.
##
##     var refiner := SurfaceRefiner.new()
##     refiner.material = barrel_material # a shader that calls refine(), see refined.gdshader
##     add_child(refiner)
##     refiner.take([barrel_a, barrel_b], world_environment)
class_name SurfaceRefiner
extends Node3D

const CODE := preload("res://refine.glsl")
const LEVELS := 6
const WORKERS := 64
const COMMAND_BYTES := 20
## Two rows of four floats: triangle, object, three edge levels, inner level, two spare.
const INSTANCE_BYTES := 32
const LOOK_BYTES := 224
const PUSH_BYTES := 64
const FLOAT_WIDTH := 4096
const HALF_WIDTH := 3072
const SEAM_WIDTH := 4095

## Pixels the drawn surface may be away from the smooth one.
@export_range(0.05, 4.0, 0.05) var tolerance_px := 0.35
## With relief: wanted side of the triangles in pixels.
@export_range(2.0, 32.0, 0.5) var side_px := 8.0
## Largest absolute value of `surface_height` (m). 0 = the hook does nothing.
@export var relief_metres := 0.0
## Leaves out what the camera cannot see.
@export var cull := true
## Leaves out what is turned away. Off for materials seen from both sides.
@export var cull_back := true
## Off only to show the pops.
@export var morph := true
## All triangles at this level, -1 = as needed. For tests.
@export var force_level := -1
@export var material: ShaderMaterial

var _objects: Array[Taken] = []
var _sources: Dictionary[Mesh, Vector2i] = {}
var _reads: Dictionary[Mesh, RefineSource] = {}
var _nodes: Array[MultiMeshInstance3D] = []
var _total := 0
var _source_bytes := 0
var _floats: ImageTexture
var _halves: ImageTexture
var _seams: ImageTexture
var _rows: ImageTexture
var _row_image: Image
var _depth: FarDepth
var _environment: WorldEnvironment
var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID
var _nearest: RID
var _look: RID
var _lists: RID
var _commands: Array[RID] = []
var _command_bytes: Array[PackedByteArray] = []
var _warm := false


## A mesh of the scene in care of the refiner.
class Taken:
	extends RefCounted
	var node: MeshInstance3D
	var shadows := GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var first := 0
	var count := 0
	var worst := 0.0
	var longest := 0.0
	var near := false


## Takes these meshes in care; all their surfaces are drawn with `material`. `environment`: where
## to hang the depth of the frame before (null: nothing counts as hidden). Returns the triangles.
func take(nodes: Array[MeshInstance3D], environment: WorldEnvironment = null) -> int:
	give_back()
	if RenderingServer.get_rendering_device() == null or nodes.is_empty():
		return 0
	var floats := PackedFloat32Array()
	var halves := PackedByteArray()
	var seams := PackedFloat32Array()
	var drawn := 0
	for node in nodes:
		if not _sources.has(node.mesh):
			var read := RefineSource.of(node.mesh, LEVELS - 1)
			read.pack(floats, halves, seams.size() / RefineSource.SEAM_FLOATS)
			seams.append_array(read.seams)
			_sources[node.mesh] = Vector2i(_total, read.count)
			_reads[node.mesh] = read
			_total += read.count
		var one := Taken.new()
		one.node = node
		one.shadows = node.cast_shadow
		one.first = _sources[node.mesh].x
		one.count = _sources[node.mesh].y
		one.worst = _reads[node.mesh].worst
		one.longest = _reads[node.mesh].longest
		drawn += one.count
		_objects.append(one)
	_source_bytes = floats.size() * 4 + halves.size() + seams.size() * 4
	_floats = _texture(floats.to_byte_array(), FLOAT_WIDTH, Image.FORMAT_RGBAF)
	_halves = _texture(halves, HALF_WIDTH, Image.FORMAT_RGBAH)
	_seams = _texture(seams.to_byte_array(), SEAM_WIDTH, Image.FORMAT_RGBAF)
	_row_image = Image.create_empty(3, _objects.size(), false, Image.FORMAT_RGBAF)
	_rows = ImageTexture.create_from_image(_row_image)
	material.set_shader_parameter(&"tri_floats", _floats)
	material.set_shader_parameter(&"tri_halves", _halves)
	material.set_shader_parameter(&"seam_rows", _seams)
	material.set_shader_parameter(&"object_rows", _rows)
	for level in LEVELS:
		_nodes.append(_list_node(level, drawn))
	if environment != null:
		_environment = environment
		if environment.compositor == null:
			environment.compositor = Compositor.new()
		_depth = FarDepth.new()
		environment.compositor.compositor_effects += [_depth]
	RenderingServer.call_on_render_thread(_prepare)
	RenderingServer.frame_pre_draw.connect(_before_frame)
	return drawn


## Everything as before `take`.
func give_back() -> void:
	if RenderingServer.frame_pre_draw.is_connected(_before_frame):
		RenderingServer.frame_pre_draw.disconnect(_before_frame)
	for one in _objects:
		if is_instance_valid(one.node):
			one.node.cast_shadow = one.shadows
	if _environment != null and is_instance_valid(_environment) and _environment.compositor:
		var others := _environment.compositor.compositor_effects.duplicate()
		others.erase(_depth)
		_environment.compositor.compositor_effects = others
	_environment = null
	_depth = null
	for node in _nodes:
		node.free()
	_nodes.clear()
	if _rd != null:
		RenderingServer.call_on_render_thread(_release)
		RenderingServer.force_sync()
	_objects.clear()
	_sources.clear()
	_reads.clear()
	_total = 0
	_warm = false


func _exit_tree() -> void:
	give_back()


## What the preprocessing found in a mesh already in care.
func read_of(mesh: Mesh) -> RefineSource:
	return _reads.get(mesh)


## Instances and triangles by level of the last frame. Stops the card: for tools and tests only.
func chosen() -> Dictionary:
	var answer := {"instances": [], "triangles": 0, "source": 0, "near": 0}
	RenderingServer.call_on_render_thread(_ask.bind(answer))
	RenderingServer.force_sync()
	for one in _objects:
		if one.near:
			answer.near += 1
		else:
			answer.triangles += one.count
		answer.source += one.count
	return answer


## Bytes in video memory: what is stored per source triangle, and the lists.
func memory() -> Dictionary:
	var drawn := 0
	for one in _objects:
		drawn += one.count
	return {
		"triangles": _total,
		"source_bytes": _source_bytes,
		"list_bytes": drawn * INSTANCE_BYTES * LEVELS,
		"patch_bytes": _patch_bytes()
	}


## Patch of 4^level triangles; VERTEX holds whole coordinates and the level.
static func patch(level: int) -> ArrayMesh:
	var n := 1 << level
	var at := PackedVector3Array()
	var order := PackedInt32Array()
	var row := PackedInt32Array()
	for j in n + 1:
		row.append(at.size())
		for i in n + 1 - j:
			at.append(Vector3(i, j, level))
	for j in n:
		for i in n - j:
			var a := row[j] + i
			var c := row[j + 1] + i
			order.append_array([a, a + 1, c])
			if i + j < n - 1:
				order.append_array([a + 1, c + 1, c])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at
	arrays[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _patch_bytes() -> int:
	var sum := 0
	for level in LEVELS:
		var n := 1 << level
		sum += (n + 1) * (n + 2) / 2 * 12 + n * n * 3 * 2
	return sum


func _texture(bytes: PackedByteArray, width: int, format: Image.Format) -> ImageTexture:
	var texel := 16 if format == Image.FORMAT_RGBAF else 8
	var height := maxi(1, ceili(float(bytes.size()) / (width * texel)))
	var full := bytes.duplicate()
	full.resize(width * height * texel)
	return ImageTexture.create_from_image(
		Image.create_from_data(width, height, false, format, full)
	)


func _list_node(level: int, room: int) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	RenderingServer.multimesh_allocate_data(
		many.get_rid(), room, RenderingServer.MULTIMESH_TRANSFORM_2D, false, false, true
	)
	# After the room is made: the command is written for the mesh that comes in.
	many.mesh = patch(level)
	var node := MultiMeshInstance3D.new()
	node.name = "Patch%d" % level
	node.multimesh = many
	node.material_override = material
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	node.top_level = true
	add_child(node)
	return node


func _prepare() -> void:
	_rd = RenderingServer.get_rendering_device()
	_shader = _rd.shader_create_from_spirv(CODE.get_spirv())
	_pipeline = _rd.compute_pipeline_create(_shader)
	_nearest = _rd.sampler_create(RDSamplerState.new())
	_look = _rd.uniform_buffer_create(LOOK_BYTES)
	var set_of: Array[RDUniform] = []
	for level in LEVELS:
		var many := _nodes[level].multimesh.get_rid()
		var command := RenderingServer.multimesh_get_command_buffer_rd_rid(many)
		_commands.append(command)
		_command_bytes.append(_rd.buffer_get_data(command))
		set_of.append(_buffer(level, RenderingServer.multimesh_get_buffer_rd_rid(many)))
		set_of.append(_buffer(LEVELS + level, command))
	_lists = _rd.uniform_set_create(set_of, _shader, 0)
	_warm = true


func _buffer(binding: int, store: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	uniform.binding = binding
	uniform.add_id(store)
	return uniform


func _sampled(binding: int, texture: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	uniform.binding = binding
	uniform.add_id(_nearest)
	uniform.add_id(texture)
	return uniform


func _release() -> void:
	if _rd.uniform_set_is_valid(_lists):
		_rd.free_rid(_lists)
	# The engine forgets the commands of a MultiMesh when it goes (4.7.2).
	for rid: RID in _commands + [_shader, _nearest, _look]:
		if rid.is_valid():
			_rd.free_rid(rid)
	_commands.clear()
	_command_bytes.clear()


func _ask(answer: Dictionary) -> void:
	for command in _commands:
		var numbers := _rd.buffer_get_data(command).to_int32_array()
		answer.instances.append(numbers[1])
		answer.triangles += numbers[0] / 3 * numbers[1]


func _before_frame() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or _objects.is_empty():
		return
	var height := get_viewport().get_visible_rect().size.y
	if get_viewport() is Window:
		height = (get_viewport() as Window).size.y
	var focal := (
		height * get_viewport().scaling_3d_scale * camera.get_camera_projection().y.y * 0.5
	)
	var eye := camera.get_global_transform_interpolated().origin
	var pushes: Array[PackedByteArray] = []
	var around := AABB()
	for number in _objects.size():
		var one := _objects[number]
		var at := one.node.get_global_transform_interpolated()
		var box := (at * one.node.get_aabb()).grow(relief_metres * 2.0)
		one.near = one.node.is_visible_in_tree() and _asks(one, box, eye, focal, at)
		one.node.cast_shadow = (
			GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if one.near else one.shadows
		)
		if not one.near:
			continue
		around = box if pushes.is_empty() else around.merge(box)
		var push := PackedByteArray()
		push.resize(PUSH_BYTES)
		for row in 3:
			var values := Color(at.basis.x[row], at.basis.y[row], at.basis.z[row], at.origin[row])
			_row_image.set_pixel(row, number, values)
			for slot in 4:
				push.encode_float((row * 4 + slot) * 4, values[slot])
		push.encode_u32(48, one.first)
		push.encode_u32(52, one.count)
		push.encode_u32(56, number)
		pushes.append(push)
	_rows.update(_row_image)
	for node in _nodes:
		node.visible = not pushes.is_empty()
		# Room for the bulge of the curves, which goes out of the box of the source.
		node.custom_aabb = around.grow(around.size.length() * 0.1 + 0.01)
	material.set_shader_parameter(&"refine_eye", eye)
	material.set_shader_parameter(&"refine_focal", focal)
	material.set_shader_parameter(&"refine_side", side_px)
	material.set_shader_parameter(&"refine_morph", morph)
	RenderingServer.call_on_render_thread(_sift.bind(camera.get_frustum(), eye, focal, pushes))


## True when some edge of the object may ask for more than one piece.
func _asks(one: Taken, box: AABB, eye: Vector3, focal: float, at: Transform3D) -> bool:
	if force_level >= 0:
		return true
	var gap := maxf(eye.distance_to(eye.clamp(box.position, box.end)), 0.05)
	var scale_by := at.basis.y.length() * focal / gap
	if one.worst * scale_by > tolerance_px:
		return true
	return relief_metres * focal / gap > tolerance_px and one.longest * scale_by > side_px


func _sift(planes: Array[Plane], eye: Vector3, focal: float, pushes: Array[PackedByteArray]) -> void:
	if not _warm:
		return
	for level in LEVELS:
		_rd.buffer_update(_commands[level], 0, COMMAND_BYTES, _command_bytes[level])
	if pushes.is_empty():
		return
	var look := PackedFloat32Array()
	look.resize(LOOK_BYTES / 4)
	var hides := _depth != null and _depth.map.is_valid()
	if hides:
		for i in 16:
			look[i] = _depth.view[i / 4][i % 4]
		look[44] = _depth.size.x
		look[45] = _depth.size.y
		look[46] = _depth.levels
		look[47] = 1.0
	for i in 6:
		for axis in 3:
			look[16 + i * 4 + axis] = planes[i].normal[axis]
		look[19 + i * 4] = planes[i].d
	for axis in 3:
		look[40 + axis] = eye[axis]
	look[43] = focal
	look[48] = tolerance_px
	look[49] = side_px
	look[50] = relief_metres
	look[51] = LEVELS - 1
	look[52] = force_level
	look[53] = 1.0 if cull else 0.0
	look[54] = 1.0 if cull_back else 0.0
	look[55] = eye.distance_to(_depth.eye) if hides else 0.0
	var bytes := look.to_byte_array()
	_rd.buffer_update(_look, 0, bytes.size(), bytes)
	var buffer := RDUniform.new()
	buffer.uniform_type = RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER
	buffer.binding = 0
	buffer.add_id(_look)
	var blank := RenderingServer.get_white_texture()
	var seen := UniformSetCacheRD.get_cache(
		_shader,
		1,
		[
			buffer,
			_sampled(1, _depth.map if hides else RenderingServer.texture_get_rd_texture(blank)),
			_sampled(2, RenderingServer.texture_get_rd_texture(_floats.get_rid())),
			_sampled(3, RenderingServer.texture_get_rd_texture(_halves.get_rid()))
		]
	)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	_rd.compute_list_bind_uniform_set(list, _lists, 0)
	_rd.compute_list_bind_uniform_set(list, seen, 1)
	for push in pushes:
		_rd.compute_list_set_push_constant(list, push, PUSH_BYTES)
		_rd.compute_list_dispatch(list, ceili(push.decode_u32(52) / float(WORKERS)), 1, 1)
	_rd.compute_list_end()
