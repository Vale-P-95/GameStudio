# PROTOTYPE - NOT FOR PRODUCTION
## Draws placed copies of a [ClusterAsset], cluster by cluster, with the engine's own materials,
## lights, shadows and fog.
##
## Before every frame a compute pass picks the clusters whose simplification error stays under
## `pixel_error` on screen, drops those outside the frame, facing away or hidden a frame ago, and
## writes the rest as instances of an indirect MultiMesh. A second list, shadows only, is picked
## with a wider error and drops nothing for the camera: what stands behind the eye keeps its shadow.
##
## Not thread-safe: call it from the main thread. Copies must be scaled uniformly.
##
## [codeblock]
## var geometry := ClusterGeometry.new()
## add_child(geometry)
## geometry.watch_depth(world_environment)
## geometry.show_asset(asset, [Transform3D.IDENTITY], paint, shape_only)
## [/codeblock]
class_name ClusterGeometry
extends Node3D

const CODE := preload("res://cluster_cut.glsl")
const WORKERS := 64
const LOOK_BYTES := 352
## Words of an indirect command, and the one that says where its instances start.
const COMMAND_WORDS := 5
const FIRST_INSTANCE := 4
const TALLY: Array[StringName] = [
	&"nodes_seen", &"clusters_seen", &"out_of_frame", &"facing_away", &"hidden", &"triangles",
	&"no_room", &"clusters", &"used_slots", &"run_slots",
]
const FULL_FRAME := 0
const SHADOWS := 1

## Widest error allowed on screen, in pixels.
@export_range(0.25, 8.0, 0.05) var pixel_error := 1.0
## The same for the list of the shadows.
@export_range(0.25, 32.0, 0.25) var shadow_pixel_error := 3.0
## Farther than this from the eye nothing casts a shadow (m); 0 = everything does.
@export var shadow_distance := 0.0
## Clusters that fit in the list of the camera and in that of the shadows. 64 bytes each.
@export var room := 32768
@export var shadow_room := 16384
## Entries of every queue of the walk. 8 bytes each.
@export var node_room := 16384
@export var cluster_room := 131072
@export var skip_hidden := true
@export var skip_facing_away := true
@export var skip_out_of_frame := true

## For tests: judges the detail from here instead of from the eye (INF: from the eye). The same frame
## drawn with the detail of the one before shows a pop alone, without the motion.
var judge_from := Vector3.INF

var _asset: ClusterAsset
var _copies := PackedFloat32Array()
var _copy_count := 0
var _lists: Array[List] = []
var _depth: FarDepth
var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID
var _nearest: RID
var _blank: RID
var _copy_buffer: RID
var _tree: RID
var _warm := false


## One picking of clusters: where it lands and the queues it goes through.
class List:
	extends RefCounted
	var node: MultiMeshInstance3D
	var look: RID
	var tally: RID
	var drawn: RID
	var command: RID
	var command_start := PackedByteArray()
	## For every length of strip: slots, first place in the list, places.
	var parts: Array[Vector3i] = []
	var queues: Array[RID] = []
	var arguments: Array[RID] = []
	var steps: Array[RID] = []


## Places copies of `asset` at `at`, painted with `paint`; `shape_only` draws them in the shadow
## maps. Both materials must include cluster_fetch.gdshaderinc. Replaces what was shown before.
func show_asset(
	asset: ClusterAsset, at: Array[Transform3D], paint: ShaderMaterial, shape_only: ShaderMaterial
) -> void:
	clear()
	if asset == null or at.is_empty() or RenderingServer.get_rendering_device() == null:
		return
	if asset.roots * at.size() > node_room:
		push_error("ClusterGeometry: %d copies need a larger node_room" % at.size())
		return
	_asset = asset
	_copy_count = at.size()
	_copies = _rows_of(at)
	var box := at[0] * asset.box()
	for place in at:
		box = box.merge(place * asset.box())
	asset.dress(paint)
	asset.dress(shape_only)
	var mesh := _strips_mesh(asset.lengths)
	_lists = [_make_list(mesh, room, paint, box, false), _make_list(mesh, shadow_room, shape_only, box, true)]
	RenderingServer.call_on_render_thread(_prepare)
	RenderingServer.frame_pre_draw.connect(_before_frame)


## Takes everything away and gives the memory back.
func clear() -> void:
	if RenderingServer.frame_pre_draw.is_connected(_before_frame):
		RenderingServer.frame_pre_draw.disconnect(_before_frame)
	_warm = false
	for list in _lists:
		list.node.free()
	RenderingServer.call_on_render_thread(_release.bind(_lists))
	_lists = []
	# After the release, which still needs its buffers.
	RenderingServer.force_sync()
	_asset = null


## Asks `environment` for the depth of the frame, to leave out what the last one hid.
func watch_depth(environment: WorldEnvironment) -> void:
	if environment.compositor == null:
		environment.compositor = Compositor.new()
	_depth = FarDepth.new()
	environment.compositor.compositor_effects += [_depth]


## What the card did in the last frame, for the camera and for the shadows (see TALLY). It stops
## the card to ask: for tools and tests only.
func chosen() -> Array[Dictionary]:
	var answers: Array[Dictionary] = []
	RenderingServer.call_on_render_thread(_ask.bind(answers))
	RenderingServer.force_sync()
	return answers


## Bytes of video memory besides the asset: lists, queues and arguments.
func working_bytes() -> int:
	if _asset == null:
		return 0
	var queues := 2 * ((_asset.depth) * node_room + cluster_room) * 8
	return (room + shadow_room) * 64 + queues + _copy_count * 64


func _exit_tree() -> void:
	clear()


func _ask(answers: Array[Dictionary]) -> void:
	for list in _lists:
		var numbers := _rd.buffer_get_data(list.tally).to_int32_array()
		var row := {}
		for i in TALLY.size():
			row[TALLY[i]] = numbers[i]
		answers.append(row)


static func _rows_of(at: Array[Transform3D]) -> PackedFloat32Array:
	var rows := PackedFloat32Array()
	for place in at:
		for row in 3:
			rows.append_array([
				place.basis.x[row], place.basis.y[row], place.basis.z[row], place.origin[row]
			])
		rows.append_array([place.basis.x.length(), 0.0, 0.0, 0.0])
	return rows


## A surface for every length of strip. Its vertices only carry their number, the shader moves
## them; its indices are the same for any strip, odd triangles turned.
static func _strips_mesh(lengths: PackedInt32Array) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	for slots in lengths:
		var points := PackedVector3Array()
		points.resize(slots)
		var indices := PackedInt32Array()
		for i in slots - 2:
			# Strips wind counterclockwise, the engine clockwise.
			indices.append_array([i, i + 1, i + 2] if i % 2 == 1 else [i + 1, i, i + 2])
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = points
		arrays[Mesh.ARRAY_INDEX] = indices
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## Splits `places` between the lengths: half as the asset wants them, half evenly, since a view may
## ask for others. What overflows goes to a longer one.
static func _parts_of(asset: ClusterAsset, places: int) -> Array[Vector3i]:
	var parts: Array[Vector3i] = []
	var first := 0
	for i in asset.lengths.size():
		var share := 0.5 * asset.shares[i] / asset.cluster_count + 0.5 / asset.lengths.size()
		var some := int(places * share)
		parts.append(Vector3i(asset.lengths[i], first, some))
		first += some
	return parts


func _make_list(
	mesh: ArrayMesh, places: int, material: ShaderMaterial, box: AABB, shadows: bool
) -> List:
	var many := MultiMesh.new()
	RenderingServer.multimesh_allocate_data(
		many.get_rid(), places, RenderingServer.MULTIMESH_TRANSFORM_3D, false, true, true
	)
	# After the room is made: the command is written for the mesh that comes in.
	many.mesh = mesh
	var list := List.new()
	list.parts = _parts_of(_asset, places)
	list.node = MultiMeshInstance3D.new()
	list.node.name = "Shadows" if shadows else "Clusters"
	list.node.multimesh = many
	list.node.material_override = material
	list.node.custom_aabb = box
	list.node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	list.node.cast_shadow = (
		GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		if shadows
		else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	)
	list.node.top_level = true
	add_child(list.node)
	return list


## The counters, then one a length.
static func _tally_bytes() -> int:
	return (TALLY.size() + ClusterAsset.LENGTHS) * 4


func _prepare() -> void:
	_rd = RenderingServer.get_rendering_device()
	_shader = _rd.shader_create_from_spirv(CODE.get_spirv())
	_pipeline = _rd.compute_pipeline_create(_shader)
	_nearest = _rd.sampler_create(RDSamplerState.new())
	_blank = _rd.storage_buffer_create(32)
	var bytes := _copies.to_byte_array()
	_copy_buffer = _rd.storage_buffer_create(bytes.size(), bytes)
	_tree = _rd.uniform_set_create(
		[_buffer(0, _asset.nodes), _buffer(1, _asset.clusters), _buffer(2, _copy_buffer)], _shader, 0
	)
	# All start from the same entries: the roots of every copy.
	var start := PackedInt32Array([_asset.roots * _copy_count, 0])
	for copy in _copy_count:
		for root in _asset.roots:
			start.append_array([copy, root])
	var start_bytes := start.to_byte_array()
	start_bytes.resize(8 + node_room * 8)
	for list in _lists:
		var many := list.node.multimesh.get_rid()
		list.drawn = RenderingServer.multimesh_get_buffer_rd_rid(many)
		list.command = RenderingServer.multimesh_get_command_buffer_rd_rid(many)
		list.command_start = _rd.buffer_get_data(list.command)
		for i in list.parts.size():
			list.command_start.encode_u32((i * COMMAND_WORDS + FIRST_INSTANCE) * 4, list.parts[i].y)
		list.look = _rd.uniform_buffer_create(LOOK_BYTES)
		list.tally = _rd.storage_buffer_create(_tally_bytes())
		# Queues of the walk, one a level, then that of the clusters.
		for level in _asset.depth:
			list.queues.append(
				_rd.storage_buffer_create(
					start_bytes.size(), start_bytes if level == 0 else PackedByteArray()
				)
			)
		list.queues.append(_rd.storage_buffer_create(8 + cluster_room * 8))
		for i in list.queues.size():
			list.arguments.append(
				_rd.storage_buffer_create(
					12,
					PackedInt32Array([ceili(float(start[0]) / WORKERS), 1, 1]).to_byte_array(),
					RenderingDevice.STORAGE_BUFFER_USAGE_DISPATCH_INDIRECT
				)
			)
		var last := list.queues.size() - 1
		for i in list.queues.size():
			var walks := i < last
			var goes_on := i < last - 1
			list.steps.append(
				_rd.uniform_set_create(
					[
						_buffer(0, list.queues[i]),
						_buffer(1, list.queues[i + 1] if goes_on else _blank),
						_buffer(2, list.arguments[i + 1] if goes_on else _blank),
						_buffer(3, list.queues[last] if walks else _blank),
						_buffer(4, list.arguments[last] if walks else _blank),
					],
					_shader,
					2
				)
			)
	_warm = true


func _release(lists: Array[List]) -> void:
	if _rd == null:
		return
	var own: Array[RID] = [_tree]
	for list in lists:
		own.append_array(list.steps)
	for rid in own:
		if rid.is_valid() and _rd.uniform_set_is_valid(rid):
			_rd.free_rid(rid)
	own = [_copy_buffer, _blank, _nearest, _shader]
	for list in lists:
		own.append_array(list.queues)
		own.append_array(list.arguments)
		# The engine forgets the command of a MultiMesh when it goes (4.7.2).
		own.append_array([list.look, list.tally, list.command])
	for rid in own:
		if rid.is_valid():
			_rd.free_rid(rid)
	for name: StringName in [&"_copy_buffer", &"_blank", &"_nearest", &"_shader", &"_tree"]:
		set(name, RID())


func _before_frame() -> void:
	var view := get_viewport()
	var camera := view.get_camera_3d()
	if camera == null or _lists.is_empty():
		return
	var width := view.get_visible_rect().size.x
	if view is Window:
		width = (view as Window).size.x
	# Pixels that a metre covers at a metre.
	var reach := width * view.scaling_3d_scale * camera.get_camera_projection().x.x * 0.5
	RenderingServer.call_on_render_thread(
		_pick.bind(camera.get_frustum(), camera.get_global_transform_interpolated().origin, reach)
	)


func _pick(planes: Array[Plane], eye: Vector3, reach: float) -> void:
	if not _warm:
		return
	var hides := skip_hidden and _depth != null and _depth.map.is_valid()
	_rd.draw_command_begin_label("Clusters", Color.WHITE)
	for which in _lists.size():
		var list := _lists[which]
		var error := pixel_error if which == FULL_FRAME else shadow_pixel_error
		var look := _look_bytes(planes, eye, reach, error, hides, which == SHADOWS)
		for i in list.parts.size():
			look.encode_u32(256 + i * 16, list.parts[i].x)
			look.encode_u32(260 + i * 16, list.parts[i].y)
			look.encode_u32(264 + i * 16, list.parts[i].z)
		_rd.buffer_update(list.look, 0, LOOK_BYTES, look)
		_rd.buffer_clear(list.tally, 0, _tally_bytes())
		_rd.buffer_update(list.command, 0, list.command_start.size(), list.command_start)
		for i in range(1, list.queues.size()):
			_rd.buffer_clear(list.queues[i], 0, 8)
			_rd.buffer_clear(list.arguments[i], 0, 4)
		var seen := _look_uniforms(list, hides and which == FULL_FRAME)
		# A compute list each: every step reads the queue and the arguments the last one wrote.
		for i in list.steps.size():
			var push := PackedInt32Array([1 if i == list.steps.size() - 1 else 0, 0, 0, 0]).to_byte_array()
			var work := _rd.compute_list_begin()
			_rd.compute_list_bind_compute_pipeline(work, _pipeline)
			_rd.compute_list_bind_uniform_set(work, _tree, 0)
			_rd.compute_list_bind_uniform_set(work, seen, 1)
			_rd.compute_list_bind_uniform_set(work, list.steps[i], 2)
			_rd.compute_list_set_push_constant(work, push, push.size())
			_rd.compute_list_dispatch_indirect(work, list.arguments[i], 0)
			_rd.compute_list_end()
	_rd.draw_command_end_label()


## The uniform block of a list, in the order of the shader.
func _look_bytes(
	planes: Array[Plane], eye: Vector3, reach: float, error: float, hides: bool, shadows: bool
) -> PackedByteArray:
	var look := PackedByteArray()
	look.resize(LOOK_BYTES)
	for i in 6:
		var at := 64 + i * 16
		look.encode_float(at, planes[i].normal.x)
		look.encode_float(at + 4, planes[i].normal.y)
		look.encode_float(at + 8, planes[i].normal.z)
		look.encode_float(at + 12, planes[i].d)
	look.encode_float(160, eye.x)
	look.encode_float(164, eye.y)
	look.encode_float(168, eye.z)
	look.encode_float(172, reach / error)
	if hides and not shadows:
		for column in 4:
			for row in 4:
				look.encode_float((column * 4 + row) * 4, _depth.view[column][row])
		look.encode_float(176, _depth.size.x)
		look.encode_float(180, _depth.size.y)
		look.encode_float(184, _depth.levels)
		look.encode_float(188, 1.0)
		look.encode_float(192, eye.distance_to(_depth.eye))
		look.encode_float(200, _depth.turn.x)
		look.encode_float(204, _depth.turn.y)
	look.encode_float(196, reach)
	look.encode_float(208, shadow_distance if shadows else 0.0)
	look.encode_float(212, 1.0 if skip_out_of_frame and not shadows else 0.0)
	look.encode_float(216, 1.0 if skip_facing_away and not shadows else 0.0)
	look.encode_u32(224, node_room)
	look.encode_u32(228, cluster_room)
	var judge := judge_from if judge_from.is_finite() else eye
	look.encode_float(240, judge.x)
	look.encode_float(244, judge.y)
	look.encode_float(248, judge.z)
	return look


func _look_uniforms(list: List, hides: bool) -> RID:
	var look := RDUniform.new()
	look.uniform_type = RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER
	look.binding = 0
	look.add_id(list.look)
	var depth := RDUniform.new()
	depth.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	depth.binding = 1
	depth.add_id(_nearest)
	depth.add_id(
		(
			_depth.map
			if hides
			else RenderingServer.texture_get_rd_texture(RenderingServer.get_white_texture())
		)
	)
	return UniformSetCacheRD.get_cache(
		_shader,
		1,
		[look, depth, _buffer(2, list.drawn), _buffer(3, list.command), _buffer(4, list.tally)]
	)


func _buffer(binding: int, store: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	uniform.binding = binding
	uniform.add_id(store)
	return uniform
