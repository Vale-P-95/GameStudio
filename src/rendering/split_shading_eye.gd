## The half of `SplitShading` that lives on the render thread. One of these stands at the end of
## the small picture and hands over its points; the other stands on the screen and weaves them.
class_name SplitShadingEye
extends CompositorEffect

const CODE := preload("res://src/rendering/split_shading.glsl")
const SCOPE := &"split_shading"
const TURNS: Array[StringName] = [&"even", &"odd"]
## Bytes of the constants handed to the shader: a matrix, four integers and eight floats.
const PUSH_BYTES := 112

## Frames the colours are gathered over; 0 shows every frame as it is.
var patience := 1.25
## How far the past may stray from what is around the pixel now, in standard deviations.
var leeway := 1.0
## Reach of an edge point, in pixels of the screen: less is sharper and noisier.
var reach := 0.45
## How far from the middle of its small pixel a colour counts, in pixels of the screen.
var centre := 0.95
## How sharply the frame before is read: 0.5 blurs a little at every frame, more makes up for it.
var crisp := 0.83
## How much less a past that had to be bent is believed.
var doubt := 15.0
## The eye of the small picture, for the one on the screen; null for the small one itself.
var small: SplitShadingEye

# What the small picture hands over, valid for this frame only.
var _color: RID
var _depth: RID
var _size := Vector2i.ZERO
var _lens := Projection()
var _place := Transform3D()

var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID
var _nearest: RID
var _linear: RID
var _last_view := Projection()
var _last_size := Vector2i.ZERO
var _frame := 0


func _init(small_eye: SplitShadingEye = null) -> void:
	small = small_eye
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	if small != null:
		RenderingServer.call_on_render_thread(_build)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		# The pipeline goes away with its shader.
		for rid: RID in [_shader, _nearest, _linear]:
			if rid.is_valid():
				_rd.free_rid(rid)


func _build() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	_shader = _rd.shader_create_from_spirv(CODE.get_spirv())
	if _shader.is_valid():
		_pipeline = _rd.compute_pipeline_create(_shader)
	_nearest = _rd.sampler_create(RDSamplerState.new())
	var smooth := RDSamplerState.new()
	smooth.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	smooth.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_linear = _rd.sampler_create(smooth)


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if buffers == null:
		return
	if small == null:
		_hand_over(buffers, data.get_render_scene_data())
	elif _rd != null and _pipeline.is_valid():
		_weave(buffers)


func _hand_over(buffers: RenderSceneBuffersRD, scene: RenderSceneData) -> void:
	_color = buffers.get_color_layer(0, true)
	_depth = buffers.get_depth_layer(0, true)
	_size = buffers.get_internal_size()
	_lens = scene.get_cam_projection()
	_place = scene.get_cam_transform()


func _weave(buffers: RenderSceneBuffersRD) -> void:
	if not small._color.is_valid() or not _rd.texture_is_valid(small._color):
		return
	var size := buffers.get_internal_size()
	var fresh := size != _last_size or not buffers.has_texture(SCOPE, TURNS[0])
	if fresh:
		_make_past(buffers, size)
	_frame += 1
	var nudge := nudge_of(small._lens, small._size)
	var view := straight(small._lens) * Projection(small._place.affine_inverse())
	var uniforms := (
		UniformSetCacheRD
		. get_cache(
			_shader,
			0,
			[
				_sampled(0, _nearest, small._color),
				_sampled(1, _nearest, small._depth),
				_sampled(2, _linear, buffers.get_texture(SCOPE, TURNS[(_frame + 1) % 2])),
				_image(3, buffers.get_texture(SCOPE, TURNS[_frame % 2])),
				_image(4, buffers.get_color_layer(0)),
			]
		)
	)
	var push := push_constant(
		_last_view * view.inverse(), size, small._size, nudge, 0.0 if fresh else patience
	)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	_rd.compute_list_bind_uniform_set(list, uniforms, 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()
	_last_view = view
	_last_size = size


## How far a lens moved aside has shifted the picture, in its own pixels.
static func nudge_of(lens: Projection, size: Vector2i) -> Vector2:
	return Vector2(-lens.z.x * 0.5 * size.x, -lens.z.y * 0.5 * size.y)


## The same lens looking straight ahead.
static func straight(lens: Projection) -> Projection:
	var still := lens
	still.z.x = 0.0
	still.z.y = 0.0
	return still


## The constants of the shader, in its order.
func push_constant(
	to_last: Projection, size: Vector2i, small_size: Vector2i, nudge: Vector2, patience_now: float
) -> PackedByteArray:
	var bytes := PackedByteArray()
	bytes.resize(PUSH_BYTES)
	for column in 4:
		for row in 4:
			bytes.encode_float((column * 4 + row) * 4, to_last[column][row])
	bytes.encode_s32(64, size.x)
	bytes.encode_s32(68, size.y)
	bytes.encode_s32(72, small_size.x)
	bytes.encode_s32(76, small_size.y)
	bytes.encode_float(80, nudge.x)
	bytes.encode_float(84, nudge.y)
	bytes.encode_float(88, patience_now)
	bytes.encode_float(92, leeway)
	bytes.encode_float(96, reach)
	bytes.encode_float(100, centre)
	bytes.encode_float(104, crisp)
	bytes.encode_float(108, doubt)
	return bytes


func _make_past(buffers: RenderSceneBuffersRD, size: Vector2i) -> void:
	buffers.clear_context(SCOPE)
	var usage := (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	)
	for turn in TURNS:
		buffers.create_texture(
			SCOPE,
			turn,
			RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT,
			usage,
			RenderingDevice.TEXTURE_SAMPLES_1,
			size,
			1,
			1,
			true,
			false
		)


func _sampled(binding: int, sampler: RID, texture: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	uniform.binding = binding
	uniform.add_id(sampler)
	uniform.add_id(texture)
	return uniform


func _image(binding: int, texture: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	uniform.binding = binding
	uniform.add_id(texture)
	return uniform
