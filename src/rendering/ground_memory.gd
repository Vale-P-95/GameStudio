## Keeps the ground around the camera already painted, seen from above, in rings that get coarser
## with distance (what Unreal calls a runtime virtual texture and Godot does not have). Beyond a few
## metres the terrain reads the painted ground instead of blending its textures again at every
## pixel, every frame. Only the strips the camera walks into are painted anew. Where the memory has
## nothing yet, and on steep banks, the terrain draws itself as always: the picture does not wait.
##
## Usage: after the terrain material is complete, add the node and call `keep(terrain)`.
class_name GroundMemory
extends Node

const SIDE := 4096
const TILES := SIDE / GroundMemoryCode.TILE
const MIPS := 5
## Pixels at the edge of a ring that their smaller copies and filters would share with the
## opposite edge.
const MARGIN := 24.0
## RenderingDevice.TEXTURE_SLICE_2D_ARRAY: the engine takes it, but scripts do not see the name.
const SLICE_2D_ARRAY := 3
const FAR_LOOK := 100000.0

## Half the width of every ring, in metres. Each ring takes about 170 MB of video memory, and so
## does the far look they share.
@export var rings: PackedFloat32Array = [48.0, 96.0, 192.0]
## Nearer than this the terrain is always drawn in full: a kept pixel would be larger than a
## screen one.
@export var kept_from := 20.0
## Tiles painted in one frame, at most. A tile costs about as much as 16,000 pixels of ground.
@export var tiles_per_frame := 12

## The kept ground is filtered twice, once when painted and once when read, and would come out a
## little soft: both filters take a smaller footprint to give the sharpness back.
@export var painted_crispness := 0.5
@export var read_crispness := 0.85

var _terrain: Terrain3D
var _camera_override: Node3D
var _spans := PackedFloat32Array()
var _layers: Array[Vector2i] = []
var _far_only: Array[bool] = []
var _far_ring := -1
var _homes: Array[Dictionary] = []
var _kept: Array[Rect2i] = []
var _original := ""
var _colour := Texture2DArrayRD.new()
var _shape := Texture2DArrayRD.new()
var _painter := RID()
var _paint_pipeline := RID()
var _paint_set := RID()
var _folder := RID()
var _fold_pipeline := RID()
var _fold_sets: Array[RID] = []
var _owned: Array[RID] = []
var _ready_to_paint := false
var _painted := 0


## Starts remembering the ground of `terrain`, seen by `eye` (or by the camera in use). Returns
## false, leaving the terrain as it was, when its shader has changed or there is no compute.
func keep(terrain: Terrain3D, eye: Node3D = null) -> bool:
	forget()
	var material := terrain.material
	if material.shader_override == null or RenderingServer.get_rendering_device() == null:
		return false
	var code: String = material.shader_override.code
	if not GroundMemoryCode.fits(code):
		push_warning("GroundMemory: the terrain shader changed, the ground is drawn in full")
		return false
	_terrain = terrain
	_camera_override = eye
	_original = code
	_lay_rings(float(_value("dual_scale_near", 0.0)), float(_value("dual_scale_far", 0.0)))
	var names: Array[String] = []
	var source := GroundMemoryCode.painter(code, _value.bind(null), names)
	var lists: Array[PackedByteArray] = []
	for list_name in names:
		lists.append(bytes_of(_value(list_name, null)))
	var maps: Array[RID] = [
		terrain.data.get_height_maps_rid(),
		terrain.data.get_control_maps_rid(),
		terrain.data.get_color_maps_rid(),
		terrain.assets.get_albedo_array_rid(),
		terrain.assets.get_normal_array_rid(),
	]
	RenderingServer.call_on_render_thread(_prepare.bind(source, lists, maps))
	material.shader_override.code = GroundMemoryCode.reader(
		code, _spans, _layers, _spans[maxi(_far_ring, 0)], kept_from
	)
	material.set_shader_param("ground_memory_colour", _colour)
	material.set_shader_param("ground_memory_shape", _shape)
	material.set_shader_param("ground_memory_crispness", read_crispness)
	var affects: PackedFloat32Array = _value("_texture_ao_affect_array", PackedFloat32Array([0.0]))
	material.set_shader_param("ground_memory_ao_affect", affects[0])
	_publish()
	return true


## Gives the terrain its own shader back and frees the memory.
func forget() -> void:
	if _terrain != null and is_instance_valid(_terrain) and _original != "":
		_terrain.material.shader_override.code = _original
	_terrain = null
	_original = ""
	_ready_to_paint = false
	RenderingServer.call_on_render_thread(_release)


## Tiles still missing around the camera: 0 when every ring is complete.
func missing() -> int:
	var count := 0
	if _terrain == null:
		return 0
	for ring in rings.size():
		count += _wanting(ring, _window(ring)).size()
	return count


## Tiles painted since the start, to measure how much work walking makes.
func painted() -> int:
	return _painted


## The square of tiles around `spot` that fills a ring `span` metres wide.
static func window_around(spot: Vector2, span: float) -> Rect2i:
	var tile := span / TILES
	var middle := Vector2i((spot / tile).round())
	return Rect2i(middle - Vector2i.ONE * (TILES / 2), Vector2i.ONE * TILES)


## The metres of a square of tiles that can be read without touching its opposite edge.
static func readable(square: Rect2i, span: float) -> Vector4:
	if square.size.x <= 0 or square.size.y <= 0:
		return Vector4(1.0, 1.0, 0.0, 0.0)
	var tile := span / TILES
	var edge := MARGIN * span / SIDE
	return Vector4(
		square.position.x * tile + edge,
		square.position.y * tile + edge,
		square.end.x * tile - edge,
		square.end.y * tile - edge
	)


func _exit_tree() -> void:
	forget()


func _process(_delta: float) -> void:
	if _terrain == null or not _ready_to_paint:
		return
	var left := tiles_per_frame
	var orders: Array[PackedByteArray] = []
	var spots: Array[Vector3i] = []
	for ring in range(rings.size() - 1, -1, -1):
		var window := _window(ring)
		var wanting := _wanting(ring, window)
		if wanting.size() > left:
			_kept[ring] = _kept[ring].intersection(window)
			wanting.resize(left)
		else:
			_kept[ring] = window
		for tile in wanting:
			_homes[ring][_slot(tile)] = tile
			var texel := _spans[ring] / SIDE
			for look in 2 if ring == _far_ring else 1:
				var seen_from := FAR_LOOK if look == 1 or _far_only[ring] else 0.0
				var layer := _layers[ring][look]
				orders.append(_order(tile, layer, texel, seen_from))
				spots.append(Vector3i(_slot(tile).x, _slot(tile).y, layer))
		left -= wanting.size()
	_painted += spots.size()
	if not spots.is_empty():
		RenderingServer.call_on_render_thread(_paint.bind(orders, spots))
	_publish()


## Rings wholly before or after the band where the ground changes scale need one look. The ones
## across it need both, and the terrain blends them by distance as it always did; the far look is
## a broader drawing, so neighbours share the one of the widest ring across the band.
func _lay_rings(band_from: float, band_to: float) -> void:
	_spans.clear()
	_layers.clear()
	_far_only.clear()
	_homes.clear()
	_kept.clear()
	_far_ring = -1
	for i in rings.size():
		var inner := rings[i - 1] if i > 0 else 0.0
		_spans.append(rings[i] * 2.0)
		_far_only.append(inner >= band_to)
		_homes.append({})
		_kept.append(Rect2i())
		if rings[i] > band_from and inner < band_to:
			_far_ring = i
	for i in rings.size():
		var inner := rings[i - 1] if i > 0 else 0.0
		var across := rings[i] > band_from and inner < band_to
		_layers.append(Vector2i(i, rings.size() if across else i))


func _window(ring: int) -> Rect2i:
	var eye := _camera_override
	if eye == null:
		eye = _terrain.get_viewport().get_camera_3d()
	var spot := eye.global_position if eye != null else Vector3.ZERO
	return window_around(Vector2(spot.x, spot.z), _spans[ring])


func _wanting(ring: int, window: Rect2i) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	if _kept[ring] == window:
		return out
	for y in range(window.position.y, window.end.y):
		for x in range(window.position.x, window.end.x):
			var tile := Vector2i(x, y)
			if _homes[ring].get(_slot(tile)) != tile:
				out.append(tile)
	return out


func _slot(tile: Vector2i) -> Vector2i:
	return Vector2i(posmod(tile.x, TILES), posmod(tile.y, TILES))


func _publish() -> void:
	var out := PackedVector4Array()
	for ring in rings.size():
		out.append(readable(_kept[ring], _spans[ring]))
	_terrain.material.set_shader_param("ground_memory_rings", out)


func _order(tile: Vector2i, layer: int, texel: float, seen_from: float) -> PackedByteArray:
	var out := PackedInt32Array([tile.x, tile.y, layer, TILES]).to_byte_array()
	out.append_array(PackedFloat32Array([texel, seen_from, painted_crispness, 0.0]).to_byte_array())
	return out


func _value(uniform_name: String, fallback: Variant) -> Variant:
	var material := _terrain.material.get_material_rid()
	var value: Variant = RenderingServer.material_get_param(material, uniform_name)
	if value == null:
		var shader := _terrain.material.get_shader_rid()
		value = RenderingServer.shader_get_parameter_default(shader, uniform_name)
	return fallback if value == null else value


## The values of a list as the graphics card reads them.
static func bytes_of(value: Variant) -> PackedByteArray:
	if value is PackedByteArray:
		return value
	if value is PackedColorArray:
		var linear := PackedColorArray()
		for color: Color in value:  # the engine does the same for every colour a material receives
			linear.append(color.srgb_to_linear())
		return linear.to_byte_array()
	if value is PackedVector2Array or value is PackedVector4Array:
		return value.to_byte_array()
	if value is PackedInt32Array or value is PackedFloat32Array:
		return value.to_byte_array()
	var numbers := PackedFloat32Array()
	for item: Variant in value:
		if item is Vector2 or item is Vector2i:
			numbers.append_array([float(item.x), float(item.y)])
		else:
			numbers.append(float(item))
	return numbers.to_byte_array()


# Everything below runs on the render thread.


func _prepare(source: String, lists: Array[PackedByteArray], maps: Array[RID]) -> void:
	var rd := RenderingServer.get_rendering_device()
	_painter = _compiled(rd, source)
	_folder = _compiled(rd, GroundMemoryCode.FOLD)
	if not _painter.is_valid() or not _folder.is_valid():
		return
	var layer_count := rings.size() + (1 if _far_ring >= 0 else 0)
	var colour := _blank(rd, layer_count)
	var shape := _blank(rd, layer_count)
	_paint_pipeline = _own(rd.compute_pipeline_create(_painter))
	_fold_pipeline = _own(rd.compute_pipeline_create(_folder))
	var uniforms: Array[RDUniform] = []
	for i in maps.size():
		var state := RDSamplerState.new()
		state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
		state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
		state.mip_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
		var around := i >= 3
		state.repeat_u = (
			RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
			if around
			else RenderingDevice.SAMPLER_REPEAT_MODE_CLAMP_TO_EDGE
		)
		state.repeat_v = state.repeat_u
		if i == 0 or i == 1:
			state.mag_filter = RenderingDevice.SAMPLER_FILTER_NEAREST
			state.min_filter = RenderingDevice.SAMPLER_FILTER_NEAREST
		var picture := RenderingServer.texture_get_rd_texture(maps[i], i == 2 or i == 3)
		if not picture.is_valid():
			push_warning("GroundMemory: %s has no picture" % GroundMemoryCode.MAPS[i])
			return
		uniforms.append(
			_uniform(
				RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE,
				i,
				[_own(rd.sampler_create(state)), picture]
			)
		)
	uniforms.append(_uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 5, [_smaller(rd, colour, 0)]))
	uniforms.append(_uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 6, [_smaller(rd, shape, 0)]))
	for i in lists.size():
		var buffer := _own(rd.storage_buffer_create(lists[i].size(), lists[i]))
		uniforms.append(
			_uniform(
				RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER,
				GroundMemoryCode.FIRST_LIST_BINDING + i,
				[buffer]
			)
		)
	_paint_set = rd.uniform_set_create(uniforms, _painter, 0)
	for picture: RID in [colour, shape]:
		for mip in range(1, MIPS):
			(
				_fold_sets
				. append(
					(
						rd
						. uniform_set_create(
							[
								_uniform(
									RenderingDevice.UNIFORM_TYPE_IMAGE,
									0,
									[_smaller(rd, picture, mip - 1)]
								),
								_uniform(
									RenderingDevice.UNIFORM_TYPE_IMAGE,
									1,
									[_smaller(rd, picture, mip)]
								),
							],
							_folder,
							0
						)
					)
				)
			)
	_colour.texture_rd_rid = colour
	_shape.texture_rd_rid = shape
	_ready_to_paint = _paint_set.is_valid()


func _paint(orders: Array[PackedByteArray], spots: Array[Vector3i]) -> void:
	if not _paint_set.is_valid():
		return
	var rd := RenderingServer.get_rendering_device()
	rd.draw_command_begin_label("ground_memory", Color.SANDY_BROWN)
	var groups := GroundMemoryCode.TILE / 8
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, _paint_pipeline)
	rd.compute_list_bind_uniform_set(list, _paint_set, 0)
	for order in orders:
		rd.compute_list_set_push_constant(list, order, order.size())
		rd.compute_list_dispatch(list, groups, groups, 1)
	rd.compute_list_end()
	for mip in range(1, MIPS):
		var side := GroundMemoryCode.TILE >> mip
		list = rd.compute_list_begin()
		rd.compute_list_bind_compute_pipeline(list, _fold_pipeline)
		for picture in 2:
			rd.compute_list_bind_uniform_set(list, _fold_sets[picture * (MIPS - 1) + mip - 1], 0)
			for spot in spots:
				var order := (
					PackedInt32Array(
						[spot.x * side, spot.y * side, spot.z, side, 1 - picture, 0, 0, 0]
					)
					. to_byte_array()
				)
				rd.compute_list_set_push_constant(list, order, order.size())
				rd.compute_list_dispatch(list, ceili(side / 8.0), ceili(side / 8.0), 1)
		rd.compute_list_end()
	rd.draw_command_end_label()


func _release() -> void:
	_colour.texture_rd_rid = RID()
	_shape.texture_rd_rid = RID()
	var rd := RenderingServer.get_rendering_device()
	if rd == null:
		return
	for i in range(_owned.size() - 1, -1, -1):
		if _owned[i].is_valid():
			rd.free_rid(_owned[i])
	_owned.clear()
	_fold_sets.clear()
	_paint_set = RID()


func _own(thing: RID) -> RID:
	_owned.append(thing)
	return thing


func _compiled(rd: RenderingDevice, code: String) -> RID:
	var source := RDShaderSource.new()
	source.source_compute = code
	var spirv := rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error("GroundMemory: " + spirv.compile_error_compute)
		return RID()
	return _own(rd.shader_create_from_spirv(spirv))


func _blank(rd: RenderingDevice, layer_count: int) -> RID:
	var format := RDTextureFormat.new()
	format.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY
	format.width = SIDE
	format.height = SIDE
	format.array_layers = layer_count
	format.mipmaps = MIPS
	format.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM
	format.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	format.add_shareable_format(RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM)
	format.add_shareable_format(RenderingDevice.DATA_FORMAT_R8G8B8A8_SRGB)
	return _own(rd.texture_create(format, RDTextureView.new()))


func _smaller(rd: RenderingDevice, picture: RID, mip: int) -> RID:
	var view := RDTextureView.new()
	return _own(
		rd.texture_create_shared_from_slice(
			view, picture, 0, mip, 1, SLICE_2D_ARRAY as RenderingDevice.TextureSliceType
		)
	)


func _uniform(kind: RenderingDevice.UniformType, binding: int, things: Array) -> RDUniform:
	var out := RDUniform.new()
	out.uniform_type = kind
	out.binding = binding
	for thing: RID in things:
		out.add_id(thing)
	return out
