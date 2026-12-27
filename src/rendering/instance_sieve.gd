## Lets the graphics card choose, instance by instance, what is drawn of the scattered things of
## a land and with how much detail (GPU-driven rendering, as in Horizon Zero Dawn, Assassin's
## Creed Unity and Unreal; Godot only chooses for a whole MultiMesh).
##
## The dressing is split in cells tens of metres wide. The engine draws a cell whole as soon as a
## corner of it is in the frame, and gives all its trees the detail that the nearest one asks.
## Here every tree is judged on its own, in a compute pass before the frame: outside the frame,
## behind a house or past its distance it is not drawn. Grass and stones take the level that their
## own distance asks; trees and bushes, where a coarser level shows, keep the one the engine gives
## to their cell. All the cells of a kind become a handful of draw calls.
##
## The cells stay in the tree with their shadows and their colliders; they only leave the camera.
## `give_back` puts everything as it was. Needs Forward+ or Mobile (a RenderingDevice).
class_name InstanceSieve
extends Node

const CODE := preload("res://src/rendering/instance_sieve.glsl")
const WORKERS := 64
const LEVELS := LevelMeshes.MOST
## Floats of an instance as the shader reads it: transform, colour, custom data, its cell.
const THING := 24
## Numbers of an indirect drawing command.
const COMMAND := 5
const LOOK_BYTES := 208
const PILE_BYTES := 80
## Fewer instances than this are not worth a pass of their own.
const SMALLEST := 24
## Farther than anything is from the eye (m).
const EARLY := 5000.0
## Metres within which one level ends where the next begins.
const SAME_DISTANCE := 1.0
## The level of grass and stones changes this much farther than the engine would for a lone one.
@export_range(0.5, 2.0, 0.05) var detail := 1.0
## Looks at the depth of the frame before to leave out what is hidden.
@export var skip_hidden := true

var _piles: Array[Pile] = []
var _hushed: Dictionary[GeometryInstance3D, int] = {}
var _depth: FarDepth
var _environment: WorldEnvironment
var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID
var _nearest: RID
var _blank: RID
var _look: RID
var _seen_from := Vector3.ZERO
var _warm := false


## All the instances of one kind: what the shader reads and the lists it fills.
class Pile:
	extends RefCounted
	var label := ""
	var count := 0
	var things := PackedFloat32Array()
	var levels: LevelMeshes
	## Levels of the cell itself, when the choice is made for the whole cell; 0 = one by one.
	var by_cell := 0
	var nodes: Array[MultiMeshInstance3D] = []
	var constants := PackedByteArray()
	var commands: Array[PackedByteArray] = []
	var command_rids: Array[RID] = []
	var store: RID
	var uniforms: RID


## Takes the scattered things of `land` that can be sieved; returns how many instances. `eye` is
## the node whose compositor keeps the depth (null: nothing counts as hidden).
func take(land: Node, environment: WorldEnvironment = null) -> int:
	give_back()
	if RenderingServer.get_rendering_device() == null:
		return 0
	var heads: Dictionary[MultiMeshInstance3D, MultiMeshInstance3D] = {}
	var groups: Dictionary[String, Array] = {}
	var all := land.find_children("*", "MultiMeshInstance3D", true, false)
	var late := late_ones(all)
	for node: MultiMeshInstance3D in all:
		if not _fits(node) or gives_way(node, late):
			continue
		var far: MultiMeshInstance3D = null
		if not node.visibility_parent.is_empty():
			far = node.get_node(node.visibility_parent)
			heads[far] = node
		var key := _key_of(node, far)
		if not groups.has(key):
			groups[key] = []
		groups[key].append(node)
	var total := 0
	for key in groups:
		var cells: Array = groups[key].filter(
			func(one: MultiMeshInstance3D) -> bool: return not heads.has(one)
		)
		total += _pile_up(cells)
	for far in heads:
		_hush(far)
	if skip_hidden and environment != null:
		_watch_depth(environment)
	RenderingServer.call_on_render_thread(_prepare)
	if not RenderingServer.frame_pre_draw.is_connected(_before_frame):
		RenderingServer.frame_pre_draw.connect(_before_frame)
	return total


## Everything as before `take`.
func give_back() -> void:
	if RenderingServer.frame_pre_draw.is_connected(_before_frame):
		RenderingServer.frame_pre_draw.disconnect(_before_frame)
	for node in _hushed:
		if is_instance_valid(node):
			node.layers = _hushed[node]
	_hushed.clear()
	if _environment != null and is_instance_valid(_environment) and _environment.compositor:
		var others := _environment.compositor.compositor_effects.duplicate()
		others.erase(_depth)
		_environment.compositor.compositor_effects = others
	_environment = null
	_depth = null
	_warm = false
	for pile in _piles:
		for node in pile.nodes:
			node.free()
	RenderingServer.call_on_render_thread(_release.bind(_piles))
	_piles = []


func _exit_tree() -> void:
	give_back()


## Kinds, instances and draw calls in its care.
func summary() -> Dictionary:
	var draws := 0
	var instances := 0
	for pile in _piles:
		instances += pile.count
		for level in pile.levels.meshes:
			draws += level.get_surface_count()
	return {"kinds": _piles.size(), "instances": instances, "draws": draws}


## What the card chose in the last frame: for every kind, instances and triangles by level. It
## stops the card to ask: for tools and tests only.
func chosen() -> Array[Dictionary]:
	var list: Array[Dictionary] = []
	RenderingServer.call_on_render_thread(_ask.bind(list))
	RenderingServer.force_sync()
	return list


func _ask(list: Array[Dictionary]) -> void:
	for pile in _piles:
		var row := {"label": pile.label, "of": pile.count, "instances": [], "triangles": 0}
		for level in pile.command_rids.size():
			var numbers := _rd.buffer_get_data(pile.command_rids[level]).to_int32_array()
			row.instances.append(numbers[1])
			for i in range(0, numbers.size(), COMMAND):
				row.triangles += numbers[i] / 3 * numbers[i + 1]
		list.append(row)


## Things that move or are filled again while playing (the grass around the player) stay out.
func _fits(node: MultiMeshInstance3D) -> bool:
	var many := node.multimesh
	return (
		many != null
		and many.mesh != null
		and many.instance_count > 0
		and many.visible_instance_count < 0
		and many.transform_format == MultiMesh.TRANSFORM_3D
		and node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		and node.visibility_range_begin <= 0.0
		and node.is_visible_in_tree()
		and not node.get_parent().get_parent() is GrassRing
	)


## The nodes that come into view only from some distance on, by parent.
static func late_ones(nodes: Array) -> Dictionary[Node, Array]:
	var late: Dictionary[Node, Array] = {}
	for node: GeometryInstance3D in nodes:
		if node.visibility_range_begin <= 0.0:
			continue
		if not late.has(node.get_parent()):
			late[node.get_parent()] = []
		late[node.get_parent()].append(node)
	return late


## True when another node takes over where this one ends, in the same place (the pieces of a kit
## have one node per level). The engine swaps them by the middle of the group: judged one by one,
## an instance could be left without either.
static func gives_way(node: GeometryInstance3D, late: Dictionary[Node, Array]) -> bool:
	var end := node.visibility_range_end
	if end <= 0.0 or not node.visibility_parent.is_empty() or not late.has(node.get_parent()):
		return false
	for next: GeometryInstance3D in late[node.get_parent()]:
		if (
			absf(next.visibility_range_begin - end) < SAME_DISTANCE
			and next.position.is_equal_approx(node.position)
		):
			return true
	return false


func _key_of(node: MultiMeshInstance3D, far: MultiMeshInstance3D) -> String:
	var paint := node.material_override
	return (
		"%d|%d|%s|%s|%s|%s|%s"
		% [
			node.multimesh.mesh.get_instance_id(),
			paint.get_instance_id() if paint != null else 0,
			node.multimesh.use_colors,
			node.multimesh.use_custom_data,
			node.get_instance_shader_parameter(&"leaf_tint") != null,
			node.get_instance_shader_parameter(&"own_shape"),
			far.multimesh.mesh.get_instance_id() if far != null else 0
		]
	)


func _pile_up(cells: Array) -> int:
	if cells.is_empty():
		return 0
	var first: MultiMeshInstance3D = cells[0]
	var pile := Pile.new()
	for cell: MultiMeshInstance3D in cells:
		pile.count += cell.multimesh.instance_count
	if pile.count < SMALLEST:
		return 0
	pile.levels = LevelMeshes.of(first.multimesh.mesh)
	if pile.levels == null:
		return 0
	# Trees and bushes (`model`, see LandDressing) lose branches from a level to the next.
	pile.by_cell = pile.levels.meshes.size() if first.has_meta(&"model") else 0
	var vanish := Vector2.ZERO
	var far: MultiMeshInstance3D = null
	if not first.visibility_parent.is_empty():
		far = first.get_node(first.visibility_parent)
		var farther := LevelMeshes.of(far.multimesh.mesh)
		if farther != null:
			pile.levels.extend(farther)
	for source: MultiMeshInstance3D in [first, far]:
		var own: Variant = null
		if source != null:
			own = source.get_instance_shader_parameter(&"vanish")
		if own is Vector2 and own.y > vanish.y:
			vanish = own
	pile.label = String(first.get_meta(&"rule_id", first.name))
	pile.things = things_of(cells)
	for cell: MultiMeshInstance3D in cells:
		pile.things.append_array(_boxes_of(cell))
	var tinted := first.get_instance_shader_parameter(&"leaf_tint") != null
	var custom := first.multimesh.use_custom_data or tinted
	var box := AABB()
	var widest := 0.0
	for cell: MultiMeshInstance3D in cells:
		var reach := (cell.global_transform * cell.get_aabb()).grow(cell.extra_cull_margin)
		widest = maxf(widest, reach.size.length() * 0.5)
		box = reach if box.size == Vector3.ZERO else box.merge(reach)
		_hush(cell)
	# The engine measures to the middle of a cell: its farthest instance is seen from this far.
	var gone := vanish.y
	if gone <= 0.0 and first.visibility_range_end > 0.0:
		gone = first.visibility_range_end + widest
	pile.constants = constants_of(
		first.multimesh.mesh.get_aabb().grow(first.extra_cull_margin),
		pile,
		gone,
		first.multimesh.use_colors,
		custom,
	)
	for level in pile.levels.meshes.size():
		pile.nodes.append(_list_node(pile, level, first, vanish, custom, box))
	_piles.append(pile)
	return pile.count


## The node that draws what the shader wrote for one level.
func _list_node(
	pile: Pile, level: int, like: MultiMeshInstance3D, vanish: Vector2, custom: bool, box: AABB
) -> MultiMeshInstance3D:
	var many := MultiMesh.new()
	RenderingServer.multimesh_allocate_data(
		many.get_rid(),
		pile.count,
		RenderingServer.MULTIMESH_TRANSFORM_3D,
		like.multimesh.use_colors,
		custom,
		true
	)
	# After the room is made: the command is written for the mesh that comes in.
	many.mesh = pile.levels.meshes[level]
	var node := MultiMeshInstance3D.new()
	node.name = "%s_level%d" % [pile.label, level]
	node.multimesh = many
	node.material_override = like.material_override
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	node.custom_aabb = box
	# Leaves with smooth edges are sorted with the see-through things. They write depth: drawn
	# before the shafts of light, the mist and the water, those find their place by themselves.
	# Among solid things the same order puts the near levels, which hide the most, first.
	node.sorting_offset = -EARLY * (level + 1)
	node.set_meta(DrawDistance.DONE, true)
	if vanish.y > 0.0:
		node.set_instance_shader_parameter(&"vanish", vanish)
	# Trees that share a model have a figure of their own (own_shape.gdshaderinc).
	var figure: Variant = like.get_instance_shader_parameter(&"own_shape")
	if figure != null:
		node.set_instance_shader_parameter(&"own_shape", figure)
	add_child(node)
	return node


func _hush(node: GeometryInstance3D) -> void:
	if not _hushed.has(node):
		_hushed[node] = node.layers
	node.layers = 0


## The instances of `cells` in world space, 20 floats each.
static func things_of(cells: Array) -> PackedFloat32Array:
	var all := PackedFloat32Array()
	for number in cells.size():
		var cell: MultiMeshInstance3D = cells[number]
		var many := cell.multimesh
		var data := many.buffer
		var stride := data.size() / many.instance_count
		var tint: Variant = cell.get_instance_shader_parameter(&"leaf_tint")
		var shade := Color(1, 1, 1, 1)
		if tint is Color:
			shade = (tint as Color).srgb_to_linear()
			# Tells the leaves that the tint of the instance is here (storybook_leaves).
			shade.a = 1.0
		var place := cell.global_transform
		var start := all.size()
		all.resize(start + many.instance_count * THING)
		for i in many.instance_count:
			var k := i * stride
			var at := (
				place
				* Transform3D(
					Vector3(data[k], data[k + 4], data[k + 8]),
					Vector3(data[k + 1], data[k + 5], data[k + 9]),
					Vector3(data[k + 2], data[k + 6], data[k + 10]),
					Vector3(data[k + 3], data[k + 7], data[k + 11])
				)
			)
			var to := start + i * THING
			for row in 3:
				all[to + row * 4] = at.basis.x[row]
				all[to + row * 4 + 1] = at.basis.y[row]
				all[to + row * 4 + 2] = at.basis.z[row]
				all[to + row * 4 + 3] = at.origin[row]
			var from := k + 12
			for slot in 4:
				all[to + 12 + slot] = data[from + slot] if many.use_colors else 1.0
			if many.use_colors:
				from += 4
			for slot in 4:
				all[to + 16 + slot] = data[from + slot] if many.use_custom_data else shade[slot]
			all[to + 20] = number
	return all


## The corners of the box of a cell and of the far block that takes over from it.
static func _boxes_of(cell: MultiMeshInstance3D) -> PackedFloat32Array:
	var corners := PackedFloat32Array()
	var later: GeometryInstance3D = cell
	if not cell.visibility_parent.is_empty():
		later = cell.get_node(cell.visibility_parent)
	for node: GeometryInstance3D in [cell, later]:
		var own := node.custom_aabb if node.custom_aabb.has_volume() else node.get_aabb()
		var box := node.global_transform * own
		for corner: Vector3 in [box.position, box.end]:
			corners.append_array([corner.x, corner.y, corner.z, 0.0])
	return corners


## The constants of a pile, in the order of the shader.
static func constants_of(
	model: AABB, pile: Pile, gone: float, colours: bool, custom: bool
) -> PackedByteArray:
	var bytes := PackedByteArray()
	bytes.resize(PILE_BYTES)
	var numbers := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
	for axis in 3:
		numbers[axis] = model.position[axis]
		numbers[4 + axis] = model.end[axis]
	numbers[3] = pile.count
	numbers[7] = gone
	for i in range(1, pile.levels.edges.size()):
		numbers[7 + i] = pile.levels.edges[i]
	numbers[11] = pile.levels.meshes.size()
	for i in numbers.size():
		bytes.encode_float(i * 4, numbers[i])
	for i in pile.levels.meshes.size():
		bytes.encode_u32(48 + i * 4, pile.levels.meshes[i].get_surface_count())
	bytes.encode_u32(64, 12 + (4 if colours else 0) + (4 if custom else 0))
	bytes.encode_u32(68, 1 if colours else 0)
	bytes.encode_u32(72, 1 if custom else 0)
	bytes.encode_u32(76, pile.by_cell)
	return bytes


func _watch_depth(environment: WorldEnvironment) -> void:
	_environment = environment
	if environment.compositor == null:
		environment.compositor = Compositor.new()
	_depth = FarDepth.new()
	environment.compositor.compositor_effects += [_depth]


func _prepare() -> void:
	_rd = RenderingServer.get_rendering_device()
	if not _shader.is_valid():
		_shader = _rd.shader_create_from_spirv(CODE.get_spirv())
		_pipeline = _rd.compute_pipeline_create(_shader)
		_nearest = _rd.sampler_create(RDSamplerState.new())
		_blank = _rd.storage_buffer_create(COMMAND * 4)
		_look = _rd.uniform_buffer_create(LOOK_BYTES)
	for pile in _piles:
		var bytes := pile.things.to_byte_array()
		pile.store = _rd.storage_buffer_create(bytes.size(), bytes)
		pile.things = PackedFloat32Array()
		var set_of: Array[RDUniform] = [_buffer(0, pile.store)]
		for level in LEVELS:
			var list := _blank
			var command := _blank
			if level < pile.nodes.size():
				var many := pile.nodes[level].multimesh.get_rid()
				list = RenderingServer.multimesh_get_buffer_rd_rid(many)
				command = RenderingServer.multimesh_get_command_buffer_rd_rid(many)
				pile.command_rids.append(command)
				pile.commands.append(_rd.buffer_get_data(command))
			set_of.append(_buffer(1 + level, list))
			set_of.append(_buffer(1 + LEVELS + level, command))
		pile.uniforms = _rd.uniform_set_create(set_of, _shader, 0)
	_warm = true


func _buffer(binding: int, store: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	uniform.binding = binding
	uniform.add_id(store)
	return uniform


func _release(piles: Array[Pile]) -> void:
	if _rd == null:
		return
	for pile in piles:
		for rid: RID in [pile.uniforms, pile.store]:
			if rid.is_valid() and (rid != pile.uniforms or _rd.uniform_set_is_valid(rid)):
				_rd.free_rid(rid)
		# The engine forgets the commands of a MultiMesh when it goes (4.7.2).
		for command in pile.command_rids:
			_rd.free_rid(command)
	for rid: RID in [_shader, _nearest, _blank, _look]:
		if rid.is_valid():
			_rd.free_rid(rid)
	_shader = RID()
	_nearest = RID()
	_blank = RID()
	_look = RID()


func _before_frame() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or _piles.is_empty():
		return
	var width := get_viewport().get_visible_rect().size.x
	if get_viewport() is Window:
		width = (get_viewport() as Window).size.x
	var reach := width * get_viewport().scaling_3d_scale * camera.get_camera_projection().x.x * 0.5
	var eye := camera.get_global_transform_interpolated().origin
	RenderingServer.call_on_render_thread(
		_sift.bind(camera.get_frustum(), eye, reach / get_viewport().mesh_lod_threshold)
	)


func _sift(planes: Array[Plane], eye: Vector3, reach: float) -> void:
	if not _warm:
		return
	var looks := PackedByteArray()
	looks.resize(LOOK_BYTES)
	var hides := _depth != null and _depth.map.is_valid()
	if hides:
		for column in 4:
			for row in 4:
				looks.encode_float((column * 4 + row) * 4, _depth.view[column][row])
		looks.encode_float(176, _depth.size.x)
		looks.encode_float(180, _depth.size.y)
		looks.encode_float(184, _depth.levels)
		looks.encode_float(188, 1.0)
		looks.encode_float(192, eye.distance_to(_depth.eye))
	for i in 6:
		var at := 64 + i * 16
		looks.encode_float(at, planes[i].normal.x)
		looks.encode_float(at + 4, planes[i].normal.y)
		looks.encode_float(at + 8, planes[i].normal.z)
		looks.encode_float(at + 12, planes[i].d)
	looks.encode_float(160, eye.x)
	looks.encode_float(164, eye.y)
	looks.encode_float(168, eye.z)
	looks.encode_float(172, reach * detail)
	looks.encode_float(196, reach)
	_rd.buffer_update(_look, 0, LOOK_BYTES, looks)
	for pile in _piles:
		for level in pile.command_rids.size():
			_rd.buffer_update(
				pile.command_rids[level], 0, pile.commands[level].size(), pile.commands[level]
			)
	var uniforms := _look_uniforms(hides)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	_rd.compute_list_bind_uniform_set(list, uniforms, 1)
	for pile in _piles:
		_rd.compute_list_bind_uniform_set(list, pile.uniforms, 0)
		_rd.compute_list_set_push_constant(list, pile.constants, PILE_BYTES)
		_rd.compute_list_dispatch(list, ceili(float(pile.count) / WORKERS), 1, 1)
	_rd.compute_list_end()


func _look_uniforms(hides: bool) -> RID:
	var look := RDUniform.new()
	look.uniform_type = RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER
	look.binding = 0
	look.add_id(_look)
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
	return UniformSetCacheRD.get_cache(_shader, 1, [look, depth])
