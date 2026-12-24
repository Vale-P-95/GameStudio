## Shades the screen as finely as the picture needs: tiles where neighbouring pixels are alike
## (sky, fog, flat walls, still water) compute one colour for two or four pixels, the others
## keep one each. Outlines, leaves and blades stay sharp, because only the colour is shared,
## never the shape. Godot has the hardware switch (variable rate shading) but only a fixed map
## for headsets; this writes the map every frame from the frame before, as Unreal and Gears 5 do.
##
## Forward+ only. On a card without the feature (before NVIDIA GTX 16, AMD RX 6000, Intel Arc)
## nothing happens and the picture is the usual one.
class_name AdaptiveShading
extends CompositorEffect

const CODE := preload("res://src/rendering/adaptive_shading.glsl")
const SCOPE := &"adaptive_shading"
const RANGES: Array[StringName] = [&"range_a", &"range_b"]
## Bytes of the constants handed to the shader: a matrix, six integers and two floats.
const PUSH_BYTES := 96
const REHEARSAL := &"adaptive_shading_rehearsal"

## Difference between neighbours, as a share of the local brightness, that counts as none.
## Unreal and Gears call similar values "quality"; twice as much begins to show.
@export_range(0.0, 0.2, 0.001) var sensitivity := 0.02
## Brightness added before taking the share, so that dark places are not judged too harshly.
@export_range(0.0, 0.5, 0.01) var dark_floor := 0.05
## Every tile is shaded in full once in this many frames, to look at itself afresh.
@export_range(2, 32) var refresh := 8

## Computes the map even where the card cannot use it, to look at it (tools and tests).
var rehearse := false
## The map of the last frame: one byte per tile, 0 = one colour per pixel, 4 = one for two
## across, 1 = one for two down, 5 = one for four. Read it from the render thread.
var map: RID
## True once the card is really using the map.
var in_use := false

var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID
var _nearest: RID
var _last_view := Projection()
var _last_size := Vector2i.ZERO
var _frame := 0


func _init() -> void:
	# After the depth pass, before any colour: the depth is of this frame, the colour still
	# that of the frame before.
	effect_callback_type = EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	access_resolved_depth = true
	RenderingServer.call_on_render_thread(_build)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		# The pipeline goes away with its shader.
		for rid: RID in [_shader, _nearest]:
			if rid.is_valid():
				_rd.free_rid(rid)


## Turns the feature on for `viewport`, or off with null. `environment` is the node that
## carries the compositor of the land.
static func apply(
	viewport: Viewport, environment: WorldEnvironment, effect: AdaptiveShading
) -> void:
	var compositor := environment.compositor
	if compositor == null:
		compositor = Compositor.new()
		environment.compositor = compositor
	var others := compositor.compositor_effects.filter(
		func(one: CompositorEffect) -> bool: return not one is AdaptiveShading
	)
	if effect != null:
		others.append(effect)
	compositor.compositor_effects = others
	# With no texture of its own the engine only makes the map; the effect fills it.
	viewport.vrs_update_mode = Viewport.VRS_UPDATE_DISABLED
	viewport.vrs_mode = Viewport.VRS_DISABLED if effect == null else Viewport.VRS_TEXTURE


func _build() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	_shader = _rd.shader_create_from_spirv(CODE.get_spirv())
	if _shader.is_valid():
		_pipeline = _rd.compute_pipeline_create(_shader)
	_nearest = _rd.sampler_create(RDSamplerState.new())


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if _rd == null or not _pipeline.is_valid() or buffers == null:
		return
	var size := buffers.get_internal_size()
	# No map: the viewport has it switched off, or the card cannot.
	if not buffers.has_texture(&"VRS", &"texture"):
		if not rehearse:
			return
		_make_rehearsal(buffers, size)
	var scope := &"VRS" if buffers.has_texture(&"VRS", &"texture") else REHEARSAL
	in_use = scope != REHEARSAL
	map = buffers.get_texture(scope, &"texture")
	var form := buffers.get_texture_format(scope, &"texture")
	if form.format != RenderingDevice.DATA_FORMAT_R8_UINT:
		return
	var cells := Vector2i(form.width, form.height)
	var scene := data.get_render_scene_data()
	var view := scene.get_cam_projection() * Projection(scene.get_cam_transform().affine_inverse())
	var fresh := size != _last_size or not buffers.has_texture(SCOPE, RANGES[0])
	if fresh:
		_make_ranges(buffers, cells)
	_frame += 1
	var now := RANGES[_frame % 2]
	var before := RANGES[(_frame + 1) % 2]
	var uniforms := (
		UniformSetCacheRD
		. get_cache(
			_shader,
			0,
			[
				_sampled(0, buffers.get_color_texture()),
				_sampled(1, buffers.get_depth_texture()),
				_sampled(2, buffers.get_texture(SCOPE, before)),
				_image(3, map),
				_image(4, buffers.get_texture(SCOPE, now)),
			]
		)
	)
	var push := push_constant(
		_last_view * view.inverse(), size, tile_side(size, cells), 0 if fresh else refresh
	)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	_rd.compute_list_bind_uniform_set(list, uniforms, 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(cells.x / 8.0), ceili(cells.y / 8.0), 1)
	_rd.compute_list_end()
	_last_view = view
	_last_size = size


## The constants of the shader, in its order.
func push_constant(
	to_last: Projection, size: Vector2i, tile: Vector2i, refresh_now: int
) -> PackedByteArray:
	var bytes := PackedByteArray()
	bytes.resize(PUSH_BYTES)
	for column in 4:
		for row in 4:
			bytes.encode_float((column * 4 + row) * 4, to_last[column][row])
	bytes.encode_s32(64, size.x)
	bytes.encode_s32(68, size.y)
	bytes.encode_s32(72, tile.x)
	bytes.encode_s32(76, tile.y)
	bytes.encode_float(80, sensitivity)
	bytes.encode_float(84, dark_floor)
	bytes.encode_s32(88, _frame)
	bytes.encode_s32(92, refresh_now)
	return bytes


## Side in pixels of the tiles of the card: a power of two (8, 16 or 32), which the engine
## does not tell but the size of the map does.
static func tile_side(size: Vector2i, cells: Vector2i) -> Vector2i:
	return Vector2i(
		nearest_po2(ceili(float(size.x) / cells.x)), nearest_po2(ceili(float(size.y) / cells.y))
	)


func _make_rehearsal(buffers: RenderSceneBuffersRD, size: Vector2i) -> void:
	if buffers.has_texture(REHEARSAL, &"texture"):
		return
	buffers.create_texture(
		REHEARSAL,
		&"texture",
		RenderingDevice.DATA_FORMAT_R8_UINT,
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT,
		RenderingDevice.TEXTURE_SAMPLES_1,
		Vector2i(ceili(size.x / 16.0), ceili(size.y / 16.0)),
		1,
		1,
		true,
		false
	)


func _make_ranges(buffers: RenderSceneBuffersRD, cells: Vector2i) -> void:
	buffers.clear_context(SCOPE)
	var usage := (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	)
	for range_name in RANGES:
		buffers.create_texture(
			SCOPE,
			range_name,
			RenderingDevice.DATA_FORMAT_R32G32_SFLOAT,
			usage,
			RenderingDevice.TEXTURE_SAMPLES_1,
			cells,
			1,
			1,
			true,
			false
		)


func _sampled(binding: int, texture: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	uniform.binding = binding
	uniform.add_id(_nearest)
	uniform.add_id(texture)
	return uniform


func _image(binding: int, texture: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	uniform.binding = binding
	uniform.add_id(texture)
	return uniform
