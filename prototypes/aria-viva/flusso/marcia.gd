## PROTOTYPE - NOT FOR PRODUCTION
## The simplest honest picture of the heavy air: 128 steps along the ray, the closed formula of
## the layer for its own shadow, hills in the way of the sun. Slow, only to look at the motion.
extends CompositorEffect

const Air := preload("heavy_air.gd")

var air: Air
var maps: Array[RID] = []
var sun := Vector3.UP
var wind := Vector2.ZERO
## Strength of sun and sky on the fog, and how golden the sun is (0..1).
var power := 1.0
var sky := 1.0
var golden := 0.5
var time := 0.0
var _rd: RenderingDevice
var _shader: RID
var _pipe: RID
var _smooth: RID
var _sharp: RID
var _numbers: RID


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT


func _render_callback(_type: int, data: RenderData) -> void:
	if _rd == null:
		_prepare()
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	var scene := data.get_render_scene_data()
	var size := buffers.get_internal_size()
	var floats := PackedFloat32Array()
	var back := Projection(scene.get_cam_transform()) * scene.get_cam_projection().inverse()
	for column: Vector4 in [back.x, back.y, back.z, back.w]:
		floats.append_array([column.x, column.y, column.z, column.w])
	var eye := scene.get_cam_transform().origin
	floats.append_array([eye.x, eye.y, eye.z, time, sun.x, sun.y, sun.z, power])
	floats.append_array([wind.x, wind.y, golden, sky])
	var windows := air.windows()
	for name: String in ["near", "far", "wake"]:
		var w: Vector4 = windows[name]
		floats.append_array([w.x, w.y, w.z, w.w])
	_rd.buffer_update(_numbers, 0, floats.size() * 4, floats.to_byte_array())
	var parts: Array[RDUniform] = [
		Air._image(0, buffers.get_color_layer(0)),
		Air._sampled(1, _sharp, buffers.get_depth_layer(0)),
		Air._buffer(2, _numbers, RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER),
		Air._sampled(3, _smooth, air.near_map),
		Air._sampled(4, _smooth, air.far_map),
		Air._sampled(5, _smooth, air.near_ground),
		Air._sampled(6, _smooth, air.far_ground),
		Air._sampled(7, _smooth, air.wake_map()),
		Air._sampled(8, _smooth, air.noise_map),
		Air._sampled(9, _smooth, maps[0]),
	]
	var group := UniformSetCacheRD.get_cache(_shader, 0, parts)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipe)
	_rd.compute_list_bind_uniform_set(list, group, 0)
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()


## Frees what this effect made.
func free_all() -> void:
	for one: RID in [_numbers, _smooth, _sharp, _pipe, _shader]:
		_rd.free_rid(one)


func _prepare() -> void:
	_rd = RenderingServer.get_rendering_device()
	var folder := (get_script() as Script).resource_path.get_base_dir()
	var code := FileAccess.get_file_as_string(folder + "/marcia.glslinc")
	code = code.replace("//PASTE", FileAccess.get_file_as_string(folder + "/aria_pesante.glslinc"))
	var source := RDShaderSource.new()
	source.source_compute = "#version 450\n" + code
	var spirv := _rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
	_shader = _rd.shader_create_from_spirv(spirv)
	_pipe = _rd.compute_pipeline_create(_shader)
	_numbers = _rd.uniform_buffer_create(160)
	var state := RDSamplerState.new()
	_sharp = _rd.sampler_create(state)
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_w = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	_smooth = _rd.sampler_create(state)
