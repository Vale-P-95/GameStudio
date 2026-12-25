## PROTOTYPE - NOT FOR PRODUCTION
## Bends and cuts the triangles of near meshes on the card ("software tessellation"). A compute
## pass chooses for every triangle how fine it must be; an indirect MultiMesh whose six surfaces
## are the patches (1, 4, 16 ... 1024 triangles) draws them with the material of the object itself.
##
##     var refiner := SurfaceRefiner.new()
##     add_child(refiner)
##     refiner.environment = world_environment  # optional: also drops what is hidden
##     refiner.refine(barrel)                   # "" or the reason why not
##     refiner.give_back(barrel)                # as before
##
## Far from the eye nothing changes: the object is drawn by its own MeshInstance3D. The refined
## surface takes its place when some edge asks for more than itself, and at that moment it IS the
## source mesh, so the swap cannot be seen. The source stays in the scene, out of every layer.
##
## Shadows: a second list, whole (what is off the screen casts too) and coarser, is the only
## caster. It follows the same surface to `shadow_tolerance_px`, so it does not shade itself.
## Not thread safe: call from the main thread; the card is reached on the render thread.
class_name SurfaceRefiner
extends Node3D

## `node` was asked for but goes on as before; only for what is known once its shader is read.
signal refused(node: MeshInstance3D, why: String)

const CODE := preload("res://refine.glsl")
const LEVELS := 6
const WORKERS := 64
## Of an indirect command: indices, instances, first index, vertex offset, first instance.
const COMMAND_WORDS := 5
## Two rows of four floats: triangle, object, three edge levels, inner level, two spare.
const INSTANCE_BYTES := 32
const LOOK_BYTES := 224
const PUSH_BYTES := 64
const FLOAT_WIDTH := 4096
const HALF_WIDTH := 3072
const SEAM_WIDTH := 4095
const EXTRA_WIDTH := 3072
const DROP_BACK := 1
const MIRRORED := 2
const COUNT := 0
const SHARE := 1 << 8
const FILL := 2 << 8
## Where the engine sends the shader of a material that is asked to show it (material.cpp).
const LISTENERS := &"_native_shader_source_visualizer"

## Pixels the drawn surface may be away from the smooth one.
@export_range(0.05, 4.0, 0.05) var tolerance_px := 0.35
## The same for the surface that casts the shadows, and its finest patch.
@export_range(0.05, 8.0, 0.05) var shadow_tolerance_px := 1.0
@export_range(0, 5) var shadow_level := 4
## File with the function `surface_height`, the largest height it gives (m, 0 = none) and the
## wanted side of the triangles where there is height (px).
@export_file("*.gdshaderinc") var height_file := "res://surface_height.gdshaderinc"
@export var relief_metres := 0.0
## Values of the uniforms of that file (a height texture, for example). Read by refresh().
@export var height_parameters: Dictionary[StringName, Variant] = {}
@export_range(2.0, 32.0, 0.5) var side_px := 8.0
## Where to hang the depth of the frame before; null: nothing counts as hidden.
@export var environment: WorldEnvironment
## Leaves out what the camera cannot see.
@export var cull := true
@export_group("Tests")
## Off only to show the pops.
@export var morph := true
## All triangles at this level, -1 = as needed.
@export var force_level := -1
@export var defines := PackedStringArray()

## Records already worked out (or loaded); those that miss are worked out by refine().
var records: Dictionary[Mesh, RefineRecord] = {}

var _objects: Array[Taken] = []
var _groups: Array[Group] = []
var _dirty := false
var _shaders: Dictionary[Material, RID] = {}
var _asked: Array[Material] = []
var _made: Dictionary[String, Array] = {}
var _patches: ArrayMesh
var _starts: Dictionary[Mesh, int] = {}
var _tables: Dictionary[StringName, ImageTexture] = {}
var _row_image: Image
var _rows: ImageTexture
var _depth: FarDepth
var _hung_on: WorldEnvironment
var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID
var _nearest: RID
var _looks: Array[RID] = []


## A mesh of the scene in care of the refiner.
class Taken:
	extends RefCounted
	var node: MeshInstance3D
	var mesh: Mesh
	var record: RefineRecord
	var near := false
	var box := AABB()
	var push := PackedByteArray()


## What is drawn with the same material and settings: one node for the eye, one for the lights.
class Group:
	extends RefCounted
	var passes: Array[ShaderMaterial] = []
	var drops_back := true
	var room := 0
	## Object, first triangle, how many.
	var parts: Array[Vector3i] = []
	var nodes: Array[MultiMeshInstance3D] = []
	var lists: Array[RID] = []
	var commands: Array[RID] = []
	var blank := PackedByteArray()


## Takes `node` in care; it shows from the next frames. Returns "" or why it cannot.
func refine(node: MeshInstance3D) -> String:
	if RenderingServer.get_rendering_device() == null:
		return "serve un renderer RD"
	if node == null or node.mesh == null:
		return "nessuna mesh"
	if not node.skeleton.is_empty() and node.get_node_or_null(node.skeleton) is Skeleton3D:
		if node.skin != null or (node.mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_BONES) != 0:
			return "mesh con scheletro"
	if node.mesh is ArrayMesh and (node.mesh as ArrayMesh).get_blend_shape_count() > 0:
		return "mesh con blend shape"
	if node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
		return "nodo di sola ombra"
	for one in _objects:
		if one.node == node:
			return ""
	if not records.has(node.mesh):
		records[node.mesh] = RefineRecord.of(node.mesh)
	var one := Taken.new()
	one.node = node
	one.mesh = node.mesh
	one.record = records[node.mesh]
	if one.record.count == 0:
		return "nessun triangolo"
	_objects.append(one)
	_dirty = true
	return ""


## `node` as before refine(); null: all of them.
func give_back(node: MeshInstance3D = null) -> void:
	for one: Taken in _objects.duplicate():
		if node == null or one.node == node:
			_show_source(one, true)
			_objects.erase(one)
			_dirty = true
	if _objects.is_empty():
		_clear()
		_dirty = false


## Reads again the materials of the objects in care: after changing a value of one of them.
func refresh() -> void:
	_shaders.clear()
	_dirty = true


## True when all that was asked is on screen.
func is_settled() -> bool:
	return not _dirty


func _exit_tree() -> void:
	give_back()


func _process(_delta: float) -> void:
	if not _dirty or not _asked.is_empty():
		return
	for one: Taken in _objects.duplicate():
		if not is_instance_valid(one.node):
			_objects.erase(one)
			continue
		if one.node.mesh != one.mesh:
			give_back(one.node)
			refine(one.node)
			return
		for paint in _paints(one.node):
			if not _shaders.has(paint) and not paint in _asked:
				_ask_shader(paint)
	if _asked.is_empty():
		_build()


func _paints(node: MeshInstance3D) -> Array[Material]:
	var list: Array[Material] = []
	for i in node.mesh.get_surface_count():
		list.append_array(_chain(node.get_active_material(i)))
	return list + _chain(node.material_overlay)


## A material and those that follow it.
func _chain(first: Material) -> Array[Material]:
	var list: Array[Material] = []
	while first != null and not first in list:
		list.append(first)
		first = first.next_pass
	return list


## The code of a StandardMaterial3D is not in any property, but the engine shows its shader to
## whoever listens (`Material.inspect_native_shader_code`, at the end of the frame).
func _ask_shader(paint: Material) -> void:
	if paint is ShaderMaterial:
		var shader := (paint as ShaderMaterial).shader
		_shaders[paint] = shader.get_rid() if shader != null else RID()
		return
	add_to_group(LISTENERS)
	_asked.append(paint)
	paint.inspect_native_shader_code()


func _inspect_shader(shader: RID) -> void:
	if _asked.is_empty():
		return
	_shaders[_asked.pop_front()] = shader
	if _asked.is_empty():
		remove_from_group(LISTENERS)


func _show_source(one: Taken, shown: bool) -> void:
	one.near = not shown
	if is_instance_valid(one.node):
		# Not through the node: its own settings stay as the game left them.
		RenderingServer.instance_set_layer_mask(
			one.node.get_instance(), one.node.layers if shown else 0
		)


## All the tables, lists and nodes anew.
func _build() -> void:
	_clear()
	_dirty = false
	if _patches == null:
		_patches = ArrayMesh.new()
		for level in LEVELS:
			patch(level, _patches)
	var by_key: Dictionary[Array, Group] = {}
	for one: Taken in _objects.duplicate():
		var made := _paint_all(one.node)
		if made.is_empty():
			_objects.erase(one)
			_show_source(one, true)
			continue
		var number := _objects.find(one)
		for surface in one.record.surface_starts.size() - 1:
			var first := one.record.surface_starts[surface]
			var many := one.record.surface_starts[surface + 1] - first
			if many == 0:
				continue
			var key: Array = made[surface]
			if not by_key.has(key):
				by_key[key] = _group(key)
			by_key[key].parts.append(Vector3i(number, first, many))
			by_key[key].room += many
	if _objects.is_empty():
		return
	_groups.assign(by_key.values())
	_upload()
	for group in _groups:
		_furnish(group)
	if environment != null:
		_hung_on = environment
		if environment.compositor == null:
			environment.compositor = Compositor.new()
		_depth = FarDepth.new()
		environment.compositor.compositor_effects += [_depth]
	RenderingServer.call_on_render_thread(_prepare)
	RenderingServer.frame_pre_draw.connect(_before_frame)


## For every surface the key of its group: what must be equal to be drawn together. Empty when
## some shader cannot be turned.
func _paint_all(node: MeshInstance3D) -> Array[Array]:
	var keys: Array[Array] = []
	var overlay := _chain(node.material_overlay)
	for i in node.mesh.get_surface_count():
		var chain := _chain(node.get_active_material(i))
		var key := [node.layers, node.cast_shadow, chain, overlay]
		for paint in chain + overlay:
			var shader := _turned(paint)
			if shader.refusal != "":
				push_warning("%s: %s" % [node.name, shader.refusal])
				refused.emit(node, shader.refusal)
				return []
		for asked in RenderingServer.instance_geometry_get_shader_parameter_list(node.get_instance()):
			key.append(asked.name)
			key.append(RenderingServer.instance_geometry_get_shader_parameter(node.get_instance(), asked.name))
		keys.append(key)
	return keys


func _turned(paint: Material) -> RefinedShader:
	var code := RenderingServer.shader_get_code(_shaders[paint])
	var key := _made_key(paint)
	if not _made.has(key):
		var turned := RefinedShader.from(code, height_file, defines)
		var shader := Shader.new()
		if turned.refusal == "":
			shader.code = turned.code
			for asked in RenderingServer.get_shader_parameter_list(_shaders[paint]):
				var given := RenderingServer.shader_get_default_texture_parameter(
					_shaders[paint], asked.name
				)
				if given.is_valid():
					RenderingServer.shader_set_default_texture_parameter(
						shader.get_rid(), asked.name, given
					)
		_made[key] = [turned, shader]
	return _made[key][0]


func _made_key(paint: Material) -> String:
	return "\n".join(
		[RenderingServer.shader_get_code(_shaders[paint]), height_file, ",".join(defines)]
	)


func _group(key: Array) -> Group:
	var one := Group.new()
	var chains: Array[ShaderMaterial] = [null, null]
	for which in 2:
		var after: ShaderMaterial = null
		var chain: Array[Material] = key[2 + which].duplicate()
		chain.reverse()
		for paint in chain:
			var copy := ShaderMaterial.new()
			var turned := _turned(paint)
			var from := _shaders[paint]
			copy.shader = _made[_made_key(paint)][1]
			copy.render_priority = paint.render_priority
			copy.next_pass = after
			for asked in RenderingServer.get_shader_parameter_list(from):
				var value: Variant = RenderingServer.material_get_param(paint.get_rid(), asked.name)
				if value != null and not (value is RID and not (value as RID).is_valid()):
					RenderingServer.material_set_param(copy.get_rid(), asked.name, value)
			for i in range(4, key.size(), 2):
				if key[i + 1] != null:
					RenderingServer.material_set_param(copy.get_rid(), key[i], key[i + 1])
			one.drops_back = one.drops_back and not turned.shows_back
			one.passes.append(copy)
			after = copy
		chains[which] = after
	for lights in 2:
		if lights == 1 and key[1] == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			break
		var node := MultiMeshInstance3D.new()
		node.multimesh = MultiMesh.new()
		node.material_override = chains[0]
		node.layers = key[0]
		node.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		node.top_level = true
		if lights == 0:
			node.material_overlay = chains[1]
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		one.nodes.append(node)
	return one


## The records of all the meshes one after the other, in textures.
func _upload() -> void:
	var floats := PackedFloat32Array()
	var halves := PackedByteArray()
	var seams := PackedFloat32Array()
	var colours := PackedByteArray()
	var second := PackedFloat32Array()
	var total := 0
	_starts.clear()
	for one in _objects:
		if _starts.has(one.mesh):
			continue
		var record := one.record
		_starts[one.mesh] = total
		var rows := seams.size() / RefineSource.SEAM_FLOATS
		var at := floats.size()
		floats.append_array(record.floats)
		if rows > 0:
			for t in record.seam_triangles:
				floats[at + t * RefineSource.FLOATS + 15] += rows * 64
		halves.append_array(record.halves)
		seams.append_array(record.seams)
		total += record.count
		# White and zero where a mesh has nothing to say, but only if some mesh does.
		if not record.colours.is_empty() or not colours.is_empty():
			var from := colours.size()
			colours.resize((total - record.count) * 12)
			for i in range(from, colours.size()):
				colours[i] = 255
			var own := record.colours
			if own.is_empty():
				own.resize(record.count * 12)
				own.fill(255)
			colours.append_array(own)
		if not record.second_uvs.is_empty() or not second.is_empty():
			second.resize((total - record.count) * 6)
			second.append_array(record.second_uvs)
			second.resize(total * 6)
	_tables = {
		&"refine_tri_floats": _texture(floats.to_byte_array(), FLOAT_WIDTH, Image.FORMAT_RGBAF),
		&"refine_tri_halves": _texture(halves, HALF_WIDTH, Image.FORMAT_RGBAH),
		&"refine_seam_rows": _texture(seams.to_byte_array(), SEAM_WIDTH, Image.FORMAT_RGBAF)
	}
	if not colours.is_empty():
		_tables[&"refine_tri_colours"] = _texture(colours, EXTRA_WIDTH, Image.FORMAT_RGBA8)
	if not second.is_empty():
		_tables[&"refine_tri_second_uv"] = _texture(
			second.to_byte_array(), EXTRA_WIDTH, Image.FORMAT_RGF
		)
	_row_image = Image.create_empty(3, _objects.size(), false, Image.FORMAT_RGBAF)
	_rows = ImageTexture.create_from_image(_row_image)
	_tables[&"refine_object_rows"] = _rows


func _texture(bytes: PackedByteArray, width: int, format: Image.Format) -> ImageTexture:
	var texel: int = {
		Image.FORMAT_RGBAF: 16, Image.FORMAT_RGBAH: 8, Image.FORMAT_RGF: 8, Image.FORMAT_RGBA8: 4
	}[format]
	var height := maxi(1, ceili(float(bytes.size()) / (width * texel)))
	var full := bytes.duplicate()
	full.resize(width * height * texel)
	return ImageTexture.create_from_image(
		Image.create_from_data(width, height, false, format, full)
	)


func _furnish(group: Group) -> void:
	for paint in group.passes:
		for table in _tables:
			paint.set_shader_parameter(table, _tables[table])
		for name in height_parameters:
			paint.set_shader_parameter(name, height_parameters[name])
	for node in group.nodes:
		RenderingServer.multimesh_allocate_data(
			node.multimesh.get_rid(),
			group.room,
			RenderingServer.MULTIMESH_TRANSFORM_2D,
			false,
			false,
			true
		)
		# After the room is made: the commands are written for the mesh that comes in.
		node.multimesh.mesh = _patches
		add_child(node, false, INTERNAL_MODE_BACK)


func _clear() -> void:
	if RenderingServer.frame_pre_draw.is_connected(_before_frame):
		RenderingServer.frame_pre_draw.disconnect(_before_frame)
	for one in _objects:
		if one.near:
			_show_source(one, true)
	if _hung_on != null and is_instance_valid(_hung_on) and _hung_on.compositor:
		var others := _hung_on.compositor.compositor_effects.duplicate()
		others.erase(_depth)
		_hung_on.compositor.compositor_effects = others
	_hung_on = null
	_depth = null
	var old := _groups
	_groups = []
	for group in old:
		for node in group.nodes:
			node.free()
	if _rd != null:
		RenderingServer.call_on_render_thread(_release.bind(old))
		RenderingServer.force_sync()


## Adds to `mesh` the patch of 4^level triangles; VERTEX holds whole coordinates and the level.
static func patch(level: int, mesh: ArrayMesh) -> void:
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
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)



## Instances of every patch and triangles of the last frame, for the eye and for one pass of
## shadows. Stops the card: for tools and tests only.
func chosen() -> Dictionary:
	var answer := {"instances": [0, 0, 0, 0, 0, 0], "triangles": 0, "shadow": 0, "source": 0, "near": 0}
	RenderingServer.call_on_render_thread(_ask.bind(answer))
	RenderingServer.force_sync()
	for one in _objects:
		answer.source += one.record.count
		if one.near:
			answer.near += 1
		else:
			answer.triangles += one.record.count
			answer.shadow += one.record.count
	return answer


## Bytes in video memory: records of the source triangles, lists (which grow with the objects).
func memory() -> Dictionary:
	var sum := {"triangles": 0, "record_bytes": 0, "list_bytes": 0}
	for mesh in _starts:
		sum.triangles += records[mesh].count
		sum.record_bytes += records[mesh].bytes()
	for group in _groups:
		sum.list_bytes += group.room * INSTANCE_BYTES * group.nodes.size()
	return sum


func _prepare() -> void:
	if _rd == null:
		_rd = RenderingServer.get_rendering_device()
		_shader = _rd.shader_create_from_spirv(CODE.get_spirv())
		_pipeline = _rd.compute_pipeline_create(_shader)
		_nearest = _rd.sampler_create(RDSamplerState.new())
		_looks = [_rd.uniform_buffer_create(LOOK_BYTES), _rd.uniform_buffer_create(LOOK_BYTES)]
	for group in _groups:
		for node in group.nodes:
			var many := node.multimesh.get_rid()
			var command := RenderingServer.multimesh_get_command_buffer_rd_rid(many)
			group.commands.append(command)
			group.blank = _rd.buffer_get_data(command)
			group.lists.append(
				_rd.uniform_set_create(
					[
						_uniform(0, RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, [RenderingServer.multimesh_get_buffer_rd_rid(many)]),
						_uniform(1, RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, [command])
					],
					_shader,
					0
				)
			)


func _uniform(binding: int, type: RenderingDevice.UniformType, ids: Array[RID]) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = type
	uniform.binding = binding
	for id in ids:
		uniform.add_id(id)
	return uniform


func _sampled(binding: int, texture: RID) -> RDUniform:
	return _uniform(
		binding, RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, [_nearest, texture]
	)


func _release(old: Array[Group]) -> void:
	for group in old:
		for list in group.lists:
			if _rd.uniform_set_is_valid(list):
				_rd.free_rid(list)
		# The engine forgets the commands of a MultiMesh when it goes (4.7.2).
		for command in group.commands:
			_rd.free_rid(command)


func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE or _rd == null:
		return
	for rid: RID in [_shader, _nearest] + _looks:
		_rd.free_rid(rid)


func _ask(answer: Dictionary) -> void:
	for group in _groups:
		for lights in group.commands.size():
			var numbers := _rd.buffer_get_data(group.commands[lights]).to_int32_array()
			for level in LEVELS:
				var instances := numbers[level * COMMAND_WORDS + 1]
				var triangles := numbers[level * COMMAND_WORDS] / 3 * instances
				if lights == 0:
					answer.instances[level] += instances
					answer.triangles += triangles
				else:
					answer.shadow += triangles


func _before_frame() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or _groups.is_empty():
		return
	var height := get_viewport().get_visible_rect().size.y
	if get_viewport() is Window:
		height = (get_viewport() as Window).size.y
	var focal := (
		height * get_viewport().scaling_3d_scale * camera.get_camera_projection().y.y * 0.5
	)
	var eye := camera.get_global_transform_interpolated().origin
	for number in _objects.size():
		var one := _objects[number]
		if not is_instance_valid(one.node) or one.node.mesh != one.mesh:
			_show_source(one, true)
			_dirty = true
			continue
		var at := one.node.get_global_transform_interpolated()
		one.box = (at * one.node.get_aabb()).grow(relief_metres * 2.0 + one.record.worst * at.basis.y.length())
		var near := is_visible_in_tree() and one.node.is_visible_in_tree() and _asks(one, eye, focal, at)
		if near != one.near:
			_show_source(one, not near)
		if near:
			_place(one, number, at)
	_rows.update(_row_image)
	var work: Array[Array] = []
	for group in _groups:
		work.append(_gather(group, eye))
		for paint in group.passes:
			paint.set_shader_parameter(&"refine_eye", eye)
			paint.set_shader_parameter(&"refine_focal", focal)
			paint.set_shader_parameter(&"refine_side", side_px)
			paint.set_shader_parameter(&"refine_morph", morph)
	RenderingServer.call_on_render_thread(
		_sift.bind(_groups, work, _look(camera.get_frustum(), eye, focal), eye)
	)


func _place(one: Taken, number: int, at: Transform3D) -> void:
	one.push.resize(PUSH_BYTES)
	for row in 3:
		var values := Color(at.basis.x[row], at.basis.y[row], at.basis.z[row], at.origin[row])
		_row_image.set_pixel(row, number, values)
		for slot in 4:
			one.push.encode_float((row * 4 + slot) * 4, values[slot])


## The calls of a group in this frame; shows its nodes around what is near.
func _gather(group: Group, eye: Vector3) -> Array[PackedByteArray]:
	var pushes: Array[PackedByteArray] = []
	var around := AABB()
	for part in group.parts:
		var one := _objects[part.x]
		if not one.near:
			continue
		around = one.box if pushes.is_empty() else around.merge(one.box)
		var push := one.push.duplicate()
		push.encode_u32(48, _starts[one.mesh] + part.y)
		push.encode_u32(52, part.z)
		push.encode_u32(56, part.x)
		var marks := DROP_BACK if group.drops_back else 0
		if one.node.global_basis.determinant() < 0.0:
			marks |= MIRRORED
		push.encode_u32(60, marks)
		pushes.append(push)
	# Lamps redraw their shadows only when something moves: a box that changes a little each time
	# the eye goes an eighth of the way nearer is enough.
	var gap := maxf(eye.distance_to(eye.clamp(around.position, around.end)), 0.05)
	var nudge := 0.001 + 0.0005 * (roundi(log(gap) / log(2.0) * 6.0) & 15)
	for lights in group.nodes.size():
		group.nodes[lights].visible = not pushes.is_empty()
		group.nodes[lights].custom_aabb = around.grow(nudge if lights == 1 else 0.001)
	return pushes


## True when some edge of the object may ask for more than one piece.
func _asks(one: Taken, eye: Vector3, focal: float, at: Transform3D) -> bool:
	var node := one.node
	var away := eye.distance_to((at * node.get_aabb()).get_center())
	if away < node.visibility_range_begin:
		return false
	if node.visibility_range_end > 0.0 and away > node.visibility_range_end:
		return false
	if force_level >= 0:
		return true
	var gap := maxf(eye.distance_to(eye.clamp(one.box.position, one.box.end)), 0.05)
	var scale_by := at.basis.y.length() * focal / gap
	if one.record.worst * scale_by > tolerance_px:
		return true
	return (
		relief_metres * focal / gap > tolerance_px and one.record.longest * scale_by > side_px
	)


## What the compute needs of the eye; the depth of the frame before is added on the render thread.
func _look(planes: Array[Plane], eye: Vector3, focal: float) -> PackedFloat32Array:
	var look := PackedFloat32Array()
	look.resize(LOOK_BYTES / 4)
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
	look[54] = 1.0
	return look


func _sift(
	groups: Array[Group], work: Array[Array], look: PackedFloat32Array, eye: Vector3
) -> void:
	var hides := _depth != null and _depth.map.is_valid()
	if hides:
		for i in 16:
			look[i] = _depth.view[i / 4][i % 4]
		look[44] = _depth.size.x
		look[45] = _depth.size.y
		look[46] = _depth.levels
		look[47] = 1.0
		look[55] = eye.distance_to(_depth.eye)
	_rd.buffer_update(_looks[0], 0, LOOK_BYTES, look.to_byte_array())
	# For the lights: all of it, coarser.
	look[47] = 0.0
	look[48] = maxf(shadow_tolerance_px, tolerance_px)
	look[49] = side_px * 2.0
	look[51] = shadow_level
	look[52] = mini(force_level, shadow_level)
	look[53] = 0.0
	_rd.buffer_update(_looks[1], 0, LOOK_BYTES, look.to_byte_array())
	var blank := RenderingServer.texture_get_rd_texture(RenderingServer.get_white_texture())
	var tables: Array[RDUniform] = [
		_sampled(1, _depth.map if hides else blank),
		_sampled(2, RenderingServer.texture_get_rd_texture(_tables[&"refine_tri_floats"].get_rid())),
		_sampled(3, RenderingServer.texture_get_rd_texture(_tables[&"refine_tri_halves"].get_rid()))
	]
	var seen: Array[RID] = []
	for lights in 2:
		var uniform := _uniform(0, RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER, [_looks[lights]])
		seen.append(UniformSetCacheRD.get_cache(_shader, 1, [uniform] + tables))
	for group in groups:
		for command in group.commands:
			_rd.buffer_update(command, 0, group.blank.size(), group.blank)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	for step: int in [COUNT, SHARE, FILL]:
		if step != COUNT:
			_rd.compute_list_add_barrier(list)
		for number in groups.size():
			for lights in groups[number].lists.size():
				_rd.compute_list_bind_uniform_set(list, groups[number].lists[lights], 0)
				_rd.compute_list_bind_uniform_set(list, seen[lights], 1)
				for push: PackedByteArray in work[number]:
					var own := push.duplicate()
					own.encode_u32(60, push.decode_u32(60) | step)
					_rd.compute_list_set_push_constant(list, own, PUSH_BYTES)
					var many := 1 if step == SHARE else ceili(push.decode_u32(52) / float(WORKERS))
					_rd.compute_list_dispatch(list, many, 1, 1)
					if step == SHARE:
						break
	_rd.compute_list_end()
