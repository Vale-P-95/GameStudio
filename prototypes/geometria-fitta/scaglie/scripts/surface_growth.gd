# PROTOTYPE - NOT FOR PRODUCTION
## Grows real elements (scales, shingles, feathers) out of the surface of meshes near the camera,
## skinned ones too. One node for each kind of element and host texture; any number of hosts.
##
## [codeblock]
## var growth := SurfaceGrowth.new()
## add_child(growth)
## growth.setup(ElementSpec.scale(), skin_texture)
## growth.add_host(body_mesh_instance, guide, sizes)  # see AnchorSeeder.sow
## growth.start(world_environment)
## [/codeblock]
##
## Every frame, on the card: the vertices of the hosts follow their bones, each root is judged, and
## the elements to draw go in three indirect MultiMeshes. A host that is hidden draws none, one that is
## freed is forgotten; hosts may come and go after `start`. Main thread only; needs Forward+.
class_name SurfaceGrowth
extends Node3D

## NORMAL = the technique. ALL = every element whole with the finest mesh (reference). SNAP = the
## same choice without growth and without morphing (what a plain switch would show).
enum Mode { NORMAL, ALL, SNAP }
## Who casts the shadows. SEEN = the elements the camera sees, with their mesh. APART = a list of its
## own with one coarse mesh, that keeps what is out of view.
enum Shadows { NONE, SEEN, APART }

const SKIN := preload("res://shaders/skin.glsl")
const SELECT := preload("res://shaders/select.glsl")
const ELEMENT := preload("res://shaders/element.gdshader")
const CELL := preload("res://shaders/element_cell.gdshader")
const HOST := preload("res://shaders/host.gdshader")
const FLAT := preload("res://shaders/flat.gdshader")
const BARE := preload("res://shaders/bare.gdshader")
const WORKERS := 64
const COMMAND := 5
const INSTANCE_BYTES := 80
const VIEW_BYTES := 288
const MAP_FORMAT := Image.FORMAT_RGBA8

## Pixels covered by the length of an element where it starts to grow and where it is whole.
@export var grow_from := 7.0
@export var grown_at := 20.0
## Pixels where the middle and the finest mesh take over.
@export var middle_at := 28.0
@export var finest_at := 64.0
## Each mesh becomes itself within this many times its own start.
@export var morph_width := 1.5
## Size felt by an element seen face on, over one on the outline (there relief shows most).
@export_range(0.1, 1.0) var inner_share := 0.65
## Most instances in the lists, finest first; a list never has more room than the hosts have elements.
## What does not fit falls to the next list.
@export var room := Vector3i(6000, 24000, 120000)
## Side of the map drawn for the host.
@export var map_side := Vector2i(1024, 2048)
## NONE by default: on bodies and roofs the shadow of the host already hides that of its elements.
@export var shadows := Shadows.NONE
## Mesh of the shadow list (0 finest) and instances that fit in it.
@export_range(0, 2) var shadow_level := 2
@export var shadow_room := 24000

var mode := Mode.NORMAL
## Shapes, seeds and maps, for tests and tools.
var spec: ElementSpec
var shape: ElementShape
var hosts: Array[Host] = []

var _colour: Texture2D
var _skin: Dictionary[StringName, Variant] = {}
var _environment: WorldEnvironment
var _depth: FarDepth
var _nodes: Array[MultiMeshInstance3D] = []
var _rooms := PackedInt32Array() # instances each list can hold
var _rd: RenderingDevice
var _skin_shader: RID
var _skin_pipeline: RID
var _select_shader: RID
var _select_pipeline: RID
var _nearest: RID
var _view: RID
var _commands: Array[RID] = []
var _command_start: Array[PackedByteArray] = []
var _ready_on_card := false
var _started := false
var _stale := false # hosts came or went: the lists are to be made again


## A mesh that grows elements, and its data on the card.
class Host:
	extends RefCounted
	var node: MeshInstance3D
	var seeds: AnchorSeeder
	var relief: ImageTexture
	var plain_mesh: Mesh
	var plain_material: Material
	var place := Transform3D() # where it was drawn last
	var bones := 0
	## A closed body hides its own far side; a lone sheet (a roof seen from under the eaves) does not.
	var closed := false
	var skinned_once := false
	var last_bones := PackedFloat32Array()
	var stores: Array[RID] = [] # vertices, skinned, indices, anchors, frame
	var skin_set: RID
	var select_set: RID


## Chooses the element and the texture that colours both skin and elements. Call it first.
## `skin` holds more parameters of element_cell.gdshader (normal, roughness, patches).
func setup(
	what: ElementSpec, colour: Texture2D, skin: Dictionary[StringName, Variant] = {}
) -> void:
	spec = what
	_colour = colour
	_skin = skin
	shape = ElementShape.of(what)
	for list in _lists():
		var node := MultiMeshInstance3D.new()
		node.material_override = _element_paint()
		node.custom_aabb = AABB(Vector3.ONE * -1e4, Vector3.ONE * 2e4)
		if list == ElementShape.LEVELS:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		elif shadows == Shadows.SEEN:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		else:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(node)
		_nodes.append(node)


## New lists, as long as the elements of the hosts ask.
func _make_lists() -> void:
	_rooms.clear()
	for list in _lists():
		_rooms.append(_room_of(list))
		var many := MultiMesh.new()
		RenderingServer.multimesh_allocate_data(
			many.get_rid(), _rooms[list], RenderingServer.MULTIMESH_TRANSFORM_3D, true, true, true
		)
		many.mesh = shape.meshes[list if list < ElementShape.LEVELS else shadow_level]
		_nodes[list].multimesh = many


## The three meshes, then the shadows.
func _lists() -> int:
	return ElementShape.LEVELS + 1


func _room_of(list: int) -> int:
	var most := 0
	for host in hosts:
		most += host.seeds.count
	if list == ElementShape.LEVELS:
		return clampi(shadow_room, 1, maxi(most, 1)) if shadows == Shadows.APART else 1
	return clampi(room[list], 1, maxi(most, 1))


func _element_paint() -> ShaderMaterial:
	if spec.kind == ElementSpec.Kind.CELL:
		var skin := ShaderMaterial.new()
		skin.shader = CELL
		skin.set_shader_parameter(&"host_colour", _colour)
		skin.set_shader_parameter(&"base_roughness", spec.roughness)
		skin.set_shader_parameter(&"rise", spec.rise)
		skin.set_shader_parameter(&"edge_from", spec.edge_from)
		skin.set_shader_parameter(&"rings", spec.rings)
		skin.set_shader_parameter(&"sink", spec.sink)
		skin.set_shader_parameter(&"flex", spec.flex)
		skin.set_shader_parameter(&"cover", spec.cover)
		skin.set_shader_parameter(&"keel", Vector2(spec.keel, spec.keel_width))
		skin.set_shader_parameter(&"grain", spec.detail)
		skin.set_shader_parameter(&"gap_shade", spec.gap_shade)
		skin.set_shader_parameter(&"tone", spec.tone)
		for key in _skin:
			skin.set_shader_parameter(key, _skin[key])
		return skin
	var paint := _paint(ELEMENT)
	paint.set_shader_parameter(&"shape_map", shape.map)
	paint.set_shader_parameter(&"own_colour", spec.own_colour)
	paint.set_shader_parameter(&"rest_tilt", spec.rest_tilt())
	paint.set_shader_parameter(&"flex", spec.flex)
	return paint


## A host whose elements were sown offline in the cells painted on it: mesh and material stay as they
## are. One such host for each SurfaceGrowth (copies of it can share it with `like`).
func add_painted_host(node: MeshInstance3D, cells: CellSeeds, closed := false, like: Host = null) -> Host:
	var host := Host.new()
	host.node = node
	host.plain_mesh = node.mesh
	host.closed = closed
	host.seeds = cells if like == null else like.seeds
	host.bones = node.skin.get_bind_count() if node.skin != null else 0
	hosts.append(host)
	_stale = _started
	for one in _nodes:
		var paint := one.material_override as ShaderMaterial
		paint.set_shader_parameter(&"still", cells.still)
		paint.set_shader_parameter(&"outline", cells.outline)
	return host


## Sows a host, or shares the seeds of `like` when it has the same mesh. The mesh and the material
## of the node are replaced by ones with the relief of the elements. `wraps`: the
## uv closes on itself across (a limb, a neck). `closed`: a body with no open edge in view, whose
## elements on the far side can be left out.
func add_host(
	node: MeshInstance3D, guide: Callable, sizes: Callable, wraps := false, closed := false,
	like: Host = null
) -> Host:
	var host := Host.new()
	host.node = node
	host.plain_mesh = node.mesh
	host.plain_material = node.material_override
	host.closed = closed
	if like != null:
		host.seeds = like.seeds
		host.relief = like.relief
		node.mesh = like.node.mesh
		node.material_override = like.node.material_override
	else:
		host.seeds = AnchorSeeder.sow(node.mesh, spec, guide, sizes)
		node.mesh = host.seeds.host_mesh(node.mesh)
		host.relief = await _draw_flat(host.seeds, wraps)
		var paint := _paint(HOST)
		paint.set_shader_parameter(&"relief", host.relief)
		node.material_override = paint
	host.bones = node.skin.get_bind_count() if node.skin != null else 0
	hosts.append(host)
	_stale = _started
	return host


## Takes the elements off a host, gives its mesh and material back and frees its data on the card.
## A host whose node is freed leaves by itself.
func remove_host(host: Host) -> void:
	if host not in hosts:
		return
	hosts.erase(host)
	_stale = _started
	if is_instance_valid(host.node) and host.relief != null:
		host.node.mesh = host.plain_mesh
		host.node.material_override = host.plain_material
	RenderingServer.call_on_render_thread(_release.bind(_rd, host.stores.duplicate()))
	host.stores.clear()


## Builds everything on the card and starts working. `environment` keeps the depth of the frame
## (null: nothing counts as hidden).
func start(environment: WorldEnvironment = null) -> void:
	if environment != null:
		_environment = environment
		_depth = FarDepth.share(environment)
	_started = true
	_make_lists()
	RenderingServer.call_on_render_thread(_build)
	RenderingServer.frame_pre_draw.connect(_before_frame)


## Instances and triangles drawn by each level in the last frame. It stops the card: tests only.
func chosen() -> Dictionary:
	var row := {"instances": [], "triangles": 0, "shadow_instances": 0, "shadow_triangles": 0}
	RenderingServer.call_on_render_thread(_ask.bind(row))
	RenderingServer.force_sync()
	return row


## Bytes on the card, by use.
func bytes() -> Dictionary:
	var sum := {"lists": 0, "anchors": 0, "vertices": 0, "indices": 0, "maps": 0}
	for list in _lists():
		sum.lists += _room_of(list) * INSTANCE_BYTES
	var seen: Array[AnchorSeeder] = []
	for host in hosts:
		sum.vertices += host.seeds.vertex_count * 32
		if host.seeds in seen:
			continue
		seen.append(host.seeds)
		sum.anchors += host.seeds.anchors.size()
		sum.vertices += host.seeds.vertices.size()
		sum.indices += host.seeds.indices.size()
		if host.relief != null:
			sum.maps += host.relief.get_image().get_data_size()
		if host.seeds is CellSeeds:
			sum.maps += (host.seeds as CellSeeds).texture_bytes
	return sum


## The places of the skinned vertices of a host as the card has them (tests only).
func skinned_places(host: Host) -> PackedVector3Array:
	var got: Array[PackedByteArray] = []
	RenderingServer.call_on_render_thread(
		func() -> void: got.append(_rd.buffer_get_data(host.stores[1]))
	)
	RenderingServer.force_sync()
	var numbers := got[0].to_float32_array()
	var places := PackedVector3Array()
	for i in host.seeds.vertex_count:
		places.append(Vector3(numbers[i * 8], numbers[i * 8 + 1], numbers[i * 8 + 2]))
	return places


## Paints each mesh with its own colour (tools only).
func show_levels(on: bool) -> void:
	var tints: Array[Color] = [Color(0.8, 0.1, 0.05), Color(0.85, 0.6, 0.05), Color(0.05, 0.3, 0.8)]
	for level in ElementShape.LEVELS:
		tints[level].a = 0.65 if on else 0.0
		(_nodes[level].material_override as ShaderMaterial).set_shader_parameter(
			&"level_tint", tints[level]
		)


func _exit_tree() -> void:
	if RenderingServer.frame_pre_draw.is_connected(_before_frame):
		RenderingServer.frame_pre_draw.disconnect(_before_frame)
	if _depth != null and is_instance_valid(_environment):
		_depth.leave(_environment)
	var rids: Array[RID] = []
	for host in hosts:
		# The sets leave with the buffers they hold.
		rids.append_array(host.stores)
	# The engine does not free the command buffer of a MultiMesh (4.7.2).
	rids.append_array(_commands)
	rids.append_array([_view, _nearest, _skin_shader, _select_shader])
	for node in _nodes:
		node.multimesh = null
	RenderingServer.call_on_render_thread(_release.bind(_rd, rids))


static func _release(device: RenderingDevice, rids: Array[RID]) -> void:
	for rid in rids:
		if device != null and rid.is_valid():
			device.free_rid(rid)


func _paint(code: Shader) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = code
	paint.set_shader_parameter(&"host_colour", _colour)
	paint.set_shader_parameter(&"base_roughness", spec.roughness)
	paint.set_shader_parameter(&"cavity", spec.cavity)
	return paint


## Draws the elements at rest in the uv of the host, the lower rows first covered by the upper.
func _draw_flat(seeds: AnchorSeeder, wraps: bool) -> ImageTexture:
	var view := SubViewport.new()
	view.size = map_side
	view.disable_3d = true
	view.transparent_bg = true
	view.render_target_update_mode = SubViewport.UPDATE_ONCE
	var back := ColorRect.new()
	back.color = Color(0.5, 1.0, 0.5, 0.6)
	back.size = map_side
	var plain := ShaderMaterial.new()
	plain.shader = BARE
	back.material = plain
	view.add_child(back)
	var sheet := ArrayMesh.new()
	var arrays := shape.meshes[0].surface_get_arrays(0)
	var corners := PackedVector2Array()
	for p: Vector3 in arrays[Mesh.ARRAY_VERTEX]:
		corners.append(Vector2(p.x, p.z))
	var flat := []
	flat.resize(Mesh.ARRAY_MAX)
	flat[Mesh.ARRAY_VERTEX] = corners
	flat[Mesh.ARRAY_INDEX] = arrays[Mesh.ARRAY_INDEX]
	sheet.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, flat)
	var paint := ShaderMaterial.new()
	paint.shader = FLAT
	paint.set_shader_parameter(&"shape_map", shape.map)
	paint.set_shader_parameter(&"rest_tilt", spec.rest_tilt())
	var side := Vector2(map_side)
	for turn: int in [-1, 0, 1] if wraps else [0]:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_2D
		many.use_custom_data = true
		many.mesh = sheet
		many.instance_count = seeds.count
		for i in seeds.count:
			# Rows were sown from the first to the last: each covers the next.
			var from := (seeds.count - 1 - i) * 3
			many.set_instance_transform_2d(
				i,
				Transform2D(
					seeds.flat[from + 2] * side,
					seeds.flat[from + 1] * side,
					(seeds.flat[from] + Vector2(turn, 0)) * side
				)
			)
			var form := seeds.forms[seeds.count - 1 - i]
			many.set_instance_custom_data(i, Color(form.x, form.y, 0, 0))
		var node := MultiMeshInstance2D.new()
		node.multimesh = many
		node.material = paint
		view.add_child(node)
	add_child(view)
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var image := view.get_texture().get_image()
	view.queue_free()
	image.convert(MAP_FORMAT)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


func _build() -> void:
	_rd = RenderingServer.get_rendering_device()
	_skin_shader = _rd.shader_create_from_spirv(SKIN.get_spirv())
	_skin_pipeline = _rd.compute_pipeline_create(_skin_shader)
	_select_shader = _rd.shader_create_from_spirv(SELECT.get_spirv())
	_select_pipeline = _rd.compute_pipeline_create(_select_shader)
	_nearest = _rd.sampler_create(RDSamplerState.new())
	_view = _rd.uniform_buffer_create(VIEW_BYTES)
	_link()


## The lists of now, the data of the hosts that are new, and what ties them together.
func _link() -> void:
	# The engine does not free the command buffer of a MultiMesh (4.7.2). With it go the old sets.
	_release(_rd, _commands)
	_commands.clear()
	_command_start.clear()
	var lists: Array[RID] = []
	for node in _nodes:
		var many := node.multimesh.get_rid()
		lists.append(RenderingServer.multimesh_get_buffer_rd_rid(many))
		_commands.append(RenderingServer.multimesh_get_command_buffer_rd_rid(many))
		_command_start.append(_rd.buffer_get_data(_commands[-1]))
	for host in hosts:
		if host.stores.is_empty():
			_store(host)
		var all: Array[RDUniform] = []
		for i in 5:
			all.append(_buffer(i, host.stores[i]))
		for level in ElementShape.LEVELS:
			all.append(_buffer(5 + level, lists[level]))
			all.append(_buffer(8 + level, _commands[level]))
		all.append(_buffer(11, lists[ElementShape.LEVELS]))
		all.append(_buffer(12, _commands[ElementShape.LEVELS]))
		host.select_set = _rd.uniform_set_create(all, _select_shader, 0)
	_ready_on_card = true


func _store(host: Host) -> void:
	var seeds := host.seeds
	host.stores = [
		_rd.storage_buffer_create(seeds.vertices.size(), seeds.vertices),
		_rd.storage_buffer_create(seeds.vertex_count * 32),
		_rd.storage_buffer_create(seeds.indices.size(), seeds.indices),
		_rd.storage_buffer_create(seeds.anchors.size(), seeds.anchors),
		_rd.storage_buffer_create((3 + host.bones * 3) * 16),
	]
	host.skin_set = _rd.uniform_set_create(
		[_buffer(0, host.stores[0]), _buffer(1, host.stores[1]), _buffer(2, host.stores[4])],
		_skin_shader, 0
	)


func _buffer(binding: int, store: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	uniform.binding = binding
	uniform.add_id(store)
	return uniform


func _before_frame() -> void:
	for i in range(hosts.size() - 1, -1, -1):
		if not is_instance_valid(hosts[i].node):
			remove_host(hosts[i])
	if _stale:
		_stale = false
		_make_lists()
		RenderingServer.call_on_render_thread(_link)
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var size := get_viewport().get_visible_rect().size
	if get_viewport() is Window:
		size = (get_viewport() as Window).size
	var reach := (
		size.y * get_viewport().scaling_3d_scale * absf(camera.get_camera_projection().y.y) * 0.5
	)
	var seen: Array[Host] = []
	var frames: Array[PackedFloat32Array] = []
	var drifts := PackedFloat32Array()
	for host in hosts:
		if not host.node.is_visible_in_tree():
			host.last_bones.clear() # when it comes back nothing is known of the frame before
			continue
		var frame := PackedFloat32Array()
		# Where the engine draws it: between two steps of the physics, if it is interpolated.
		host.place = host.node.get_global_transform_interpolated()
		_append_rows(frame, host.place)
		if host.bones > 0:
			# The very matrices the engine will draw the host with.
			var bones := host.node.get_skin_reference().get_skeleton()
			for b in host.bones:
				_append_rows(frame, RenderingServer.skeleton_bone_get_transform(bones, b))
		drifts.append(_drift(host, frame))
		host.last_bones = frame
		frames.append(frame)
		seen.append(host)
	RenderingServer.call_on_render_thread(
		_choose.bind(
			seen, camera.get_frustum(), camera.get_camera_transform().origin, reach, frames, drifts,
			int(mode)
		)
	)


## How far a point of the host may have moved since the frame before (m), for the hidden test.
func _drift(host: Host, now: PackedFloat32Array) -> float:
	if host.last_bones.size() != now.size():
		return 1e3
	if host.last_bones == now:
		return 0.0
	# The way of the bones, plus that of the whole host.
	var most := 0.0
	for b in range(12, now.size(), 12):
		most = maxf(most, _way(host, now, b))
	return most * host.place.basis.get_scale().x + _way(host, now, 0)


## The longest way made by a corner of the box of the host with the matrix that starts at `b`.
static func _way(host: Host, now: PackedFloat32Array, b: int) -> float:
	var box := host.plain_mesh.get_aabb()
	var most := 0.0
	for c in 8:
		var p := box.get_endpoint(c)
		var off := Vector3.ZERO
		for r in 3:
			var k := b + r * 4
			off[r] = (
				(now[k] - host.last_bones[k]) * p.x
				+ (now[k + 1] - host.last_bones[k + 1]) * p.y
				+ (now[k + 2] - host.last_bones[k + 2]) * p.z
				+ now[k + 3] - host.last_bones[k + 3]
			)
		most = maxf(most, off.length())
	return most


static func _append_rows(to: PackedFloat32Array, place: Transform3D) -> void:
	var b := place.basis
	for r in 3:
		to.append_array([b.x[r], b.y[r], b.z[r], place.origin[r]])


func _choose(
	seen: Array[Host], planes: Array[Plane], eye: Vector3, reach: float, frames: Array[PackedFloat32Array],
	drifts: PackedFloat32Array, how: int
) -> void:
	if not _ready_on_card:
		return
	var hides := _depth != null and _depth.map.is_valid()
	_rd.buffer_update(_view, 0, VIEW_BYTES, _view_bytes(planes, eye, reach, how, hides))
	for level in _commands.size():
		_rd.buffer_update(_commands[level], 0, _command_start[level].size(), _command_start[level])
	for i in seen.size():
		var data := frames[i].to_byte_array()
		_rd.buffer_update(seen[i].stores[4], 0, data.size(), data)
	if seen.is_empty():
		return
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _skin_pipeline)
	for host in seen:
		if host.bones == 0 and host.skinned_once:
			continue
		host.skinned_once = true
		var push := PackedInt32Array(
			[host.seeds.vertex_count, 3, 1 if host.bones == 0 else 0, 0]
		).to_byte_array()
		_rd.compute_list_bind_uniform_set(list, host.skin_set, 0)
		_rd.compute_list_set_push_constant(list, push, push.size())
		_rd.compute_list_dispatch(list, ceili(float(host.seeds.vertex_count) / WORKERS), 1, 1)
	_rd.compute_list_end()
	var looks := _look_uniforms(hides)
	list = _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _select_pipeline)
	_rd.compute_list_bind_uniform_set(list, looks, 1)
	for i in seen.size():
		var seeds := seen[i].seeds
		_rd.compute_list_bind_uniform_set(list, seen[i].select_set, 0)
		_push(list, seen[i], 0, drifts[i])
		_rd.compute_list_dispatch(list, ceili(float(seeds.count) / WORKERS), 1, 1)
	_rd.compute_list_end()
	# On its own: it reads the counts the others wrote.
	list = _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _select_pipeline)
	_rd.compute_list_bind_uniform_set(list, looks, 1)
	_rd.compute_list_bind_uniform_set(list, seen[0].select_set, 0)
	_push(list, seen[0], 1, 0.0)
	_rd.compute_list_dispatch(list, 1, 1, 1)
	_rd.compute_list_end()


func _push(list: int, host: Host, close: int, drift: float) -> void:
	var seeds := host.seeds
	var push := PackedInt32Array([seeds.count, close]).to_byte_array()
	push.append_array(
		PackedFloat32Array(
			[
				seeds.uv_low.x, seeds.uv_low.y, seeds.uv_size.x, seeds.uv_size.y, drift,
				1.0 if host.closed else 0.0,
				0.0 if seeds is CellSeeds else -1.0, 1.0 if shadows == Shadows.APART else 0.0,
				(seeds as CellSeeds).reach if seeds is CellSeeds else 0.0, 0.0
			]
		).to_byte_array()
	)
	_rd.compute_list_set_push_constant(list, push, push.size())


func _view_bytes(
	planes: Array[Plane], eye: Vector3, reach: float, how: int, hides: bool
) -> PackedByteArray:
	var numbers := PackedFloat32Array()
	_append_rows(numbers, _depth.view if hides else Transform3D())
	var lens := _depth.lens if hides else Vector4.ZERO
	numbers.append_array([lens.x, lens.y, lens.z, lens.w])
	for plane in planes:
		numbers.append_array([plane.normal.x, plane.normal.y, plane.normal.z, plane.d])
	numbers.append_array([eye.x, eye.y, eye.z, reach])
	if hides:
		numbers.append_array([_depth.size.x, _depth.size.y, _depth.levels, 1.0])
	else:
		numbers.append_array([1.0, 1.0, 1.0, 0.0])
	numbers.append_array([grow_from, grown_at, finest_at, middle_at])
	numbers.append_array([eye.distance_to(_depth.eye) if hides else 0.0, inner_share, 0.0, how])
	var highest := spec.crown + spec.keel + spec.clearance + spec.rest_tilt()
	if spec.kind == ElementSpec.Kind.CELL:
		highest = maxf(spec.rise.x, spec.rise.y) + spec.rise.z + spec.keel
	numbers.append_array([spec.clearance, spec.overlap, spec.flex, highest])
	numbers.append_array([spec.stretch_limits.x, spec.stretch_limits.y, morph_width, spec.jitter.x])
	numbers.append_array([_depth.turn.x if hides else 0.0, _depth.turn.y if hides else 1.0, 0.0, 0.0])
	var data := numbers.to_byte_array()
	var rooms := PackedInt32Array()
	for list in _lists():
		rooms.append(_rooms[list])
	data.append_array(rooms.to_byte_array())
	return data


func _look_uniforms(hides: bool) -> RID:
	var look := RDUniform.new()
	look.uniform_type = RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER
	look.binding = 0
	look.add_id(_view)
	var depth := RDUniform.new()
	depth.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	depth.binding = 1
	depth.add_id(_nearest)
	var blank := RenderingServer.texture_get_rd_texture(RenderingServer.get_white_texture())
	depth.add_id(_depth.map if hides else blank)
	return UniformSetCacheRD.get_cache(_select_shader, 1, [look, depth])


func _ask(row: Dictionary) -> void:
	for level in _commands.size():
		var numbers := _rd.buffer_get_data(_commands[level]).to_int32_array()
		if level == ElementShape.LEVELS:
			row.shadow_instances = numbers[1]
			row.shadow_triangles = numbers[0] / 3 * numbers[1]
			continue
		row.instances.append(numbers[1])
		row.triangles += numbers[0] / 3 * numbers[1]
