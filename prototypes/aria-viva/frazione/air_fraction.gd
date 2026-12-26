# PROTOTYPE - NOT FOR PRODUCTION
## Air as "lit fraction x closed form". At small resolution only the share of the in-scattered light
## that comes from sunlit air is computed (few shadow lookups at equal steps of transmittance,
## blue-noise jitter, own history); transmittance is closed form at full resolution, so edges stay
## sharp. Runs after transparents (the only stage that survives MSAA): see README.md.
class_name AirFraction
extends CompositorEffect

const Atlas := preload("shadow_atlas.gd")
const FOLDER := "res://frazione/"
## Size of the data block of common.glslinc, in floats.
const FLOATS := 16 * 6 + 4 * 12

## Small resolution = screen / scale (2 or 4; 1 for reference pictures). Set before first use.
var scale := 2
## Sun lookups per small point.
var samples := 12
## Smallest weight of the new frame in the history (1 = no history).
var new_weight := 0.1
## Low layer and haze: density at y_ref (1/m) and scale height (m).
var low_density := 0.022
var low_height := 8.0
var haze_density := 0.0008
var haze_height := 130.0
## Height (m) at which the two densities are given.
var y_ref := -4.0
## Metres in front of the eye left clear (keeps foreground blacks black).
var start := 8.0
## Length of the rays that end in the sky (m).
var sky_distance := 1500.0
var noise_strength := 0.85
var noise_period := 5.0
## Wind that carries the noise (m/s) and time (s). Time is given by the caller: repeatable runs.
var wind := Vector3(1.4, 0.0, 0.6)
var time := 0.0
var phase_front := 0.68
var phase_back := -0.2
var phase_back_weight := 0.35
## Multiplies the sun irradiance seen by the air (1 = as the surfaces).
var sun_gain := 1.0
## How much the air above dims the sun on each point (1 outdoors, 0 in a closed room: the flat
## layers know nothing of roofs).
var sun_fade := 1.0
## Ambient light of the air, linear: in the sun (warm) and in shadow (blue).
var lit_tint := Color(0.19, 0.17, 0.15)
var shade_tint := Color(0.06, 0.12, 0.25)
## GLSL with `float heavy_sigma(vec3)` and `float sun_through(vec3)`. Set before first use.
var heavy_code := ""
## Uniforms that `heavy_code` declares in set 1.
var heavy_uniforms: Array[RDUniform] = []

var _sun: DirectionalLight3D
var _rd: RenderingDevice
var _atlas: Atlas
var _shaders: Array[RID] = []
var _pipes: Array[RID] = []
var _buffer := RID()
var _near_sampler := RID()
var _wrap_sampler := RID()
var _noise := RID()
var _blue := RID()
var _raw := RID()
var _history: Array[RID] = []
var _size := Vector2i.ZERO
var _frame := 0
var _prev_view := Transform3D()
var _prev_tan := Vector2.ONE
var _usable := false
var _tries := 0


func _init() -> void:
	effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	access_resolved_color = true
	access_resolved_depth = true


## Adds the effect to `compositor`: a small head before the opaques (to find the shadow atlas) and
## this effect's work after the transparents.
func attach(compositor: Compositor, sun: DirectionalLight3D) -> void:
	_sun = sun
	var head := Head.new()
	head.body = weakref(self)
	effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	compositor.compositor_effects = [head, self]


## Forgets the history: call after a camera cut.
func cut() -> void:
	_usable = false


## Bytes of our own textures for a screen of `screen` pixels (raw + two histories + tables).
func bytes_for(screen: Vector2i) -> int:
	var small := _small(screen)
	return small.x * small.y * 8 * 3 + 32 * 32 * 32 + 64 * 64 + FLOATS * 4


## Runs on the render thread, before the opaques: starts the search of the atlas.
func prepare() -> void:
	if _rd == null:
		_setup()
	if not _atlas.atlas.is_valid() or not _rd.texture_is_valid(_atlas.atlas):
		_atlas.atlas = RID()
		# Searching makes the engine rebuild its atlas: give up after a few frames.
		if _tries < 4:
			_tries += 1
			_atlas.open()
		elif _tries == 4:
			_tries += 1
			push_warning("AirFraction: no shadow atlas (sun without shadows?), the air is off")


func _render_callback(_type: int, data: RenderData) -> void:
	if _rd == null or _sun == null:
		return
	_atlas.close()
	if not _atlas.atlas.is_valid():
		return
	_tries = 0
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	var scene := data.get_render_scene_data()
	var screen := buffers.get_internal_size()
	if screen.x == 0:
		return
	if screen != _size:
		_make_targets(screen)
	var eye := scene.get_cam_transform()
	var lens := scene.get_cam_projection()
	var tan_half := Vector2(1.0 / lens.x.x, 1.0 / absf(lens.y.y))
	# The matrix given here already has Godot's correction (reversed Z):
	# view distance = lens.w.z / (depth + lens.z.z).
	var planes := Vector2(lens.w.z, lens.z.z)
	_write_data(eye, tan_half, planes, screen)

	var small := _small(screen)
	var depth := buffers.get_depth_layer(0)
	var sampled := RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	var image := RenderingDevice.UNIFORM_TYPE_IMAGE
	var data_block := _uniform(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 0, [_buffer])
	var now := _frame & 1
	_run(
		0,
		[
			data_block,
			_uniform(sampled, 1, [_near_sampler, depth]),
			_uniform(sampled, 2, [_near_sampler, _atlas.atlas]),
			_uniform(sampled, 3, [_wrap_sampler, _noise]),
			_uniform(sampled, 4, [_near_sampler, _blue]),
			_uniform(image, 5, [_raw]),
		],
		small
	)
	_run(
		1,
		[
			data_block,
			_uniform(sampled, 1, [_near_sampler, _raw]),
			_uniform(sampled, 2, [_near_sampler, _history[1 - now]]),
			_uniform(image, 3, [_history[now]]),
			_uniform(sampled, 4, [_near_sampler, depth]),
		],
		small
	)
	_run(
		2,
		[
			data_block,
			_uniform(sampled, 1, [_near_sampler, depth]),
			_uniform(sampled, 2, [_near_sampler, _history[now]]),
			_uniform(image, 3, [buffers.get_color_layer(0)]),
		],
		screen
	)
	_prev_view = eye.affine_inverse()
	_prev_tan = tan_half
	_usable = true
	_frame += 1


func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE or _rd == null:
		return
	# Freeing a texture or a shader also drops the sets and pipelines built on it.
	var all: Array[RID] = [_buffer, _near_sampler, _wrap_sampler, _noise, _blue, _raw]
	all.append_array(_history)
	all.append_array(_shaders)
	for rid in all:
		if rid.is_valid():
			_rd.free_rid(rid)


func _small(screen: Vector2i) -> Vector2i:
	return (screen + Vector2i(scale - 1, scale - 1)) / scale


func _setup() -> void:
	_rd = RenderingServer.get_rendering_device()
	_atlas = Atlas.new(_rd)
	var math := _text("air_math.glslinc")
	var common := _text("common.glslinc")
	var heavy := heavy_code if heavy_code != "" else _text("heavy_none.glslinc")
	var march := _text("pass_march.glslinc").replace("#include_march", _text("air_march.glslinc"))
	var resolve := _text("pass_resolve.glslinc")
	# The resolve pass needs the depth map only to find the pixel a texel stands for.
	var finder := (
		"layout(set = 0, binding = 4) uniform sampler2D depth_map;\n"
		+ "ivec2 chosen_pixel_uv(ivec2 texel) { return chosen_pixel(depth_map, texel, SCALE); }\n"
	)
	var bodies: Array[String] = [
		math + common + heavy + march,
		common + finder + resolve,
		math + common + _text("pass_compose.glslinc")
	]
	for body in bodies:
		var source := RDShaderSource.new()
		source.source_compute = (
			"#version 450\nlayout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;\n"
			+ "#define SCALE %d\n" % scale
			+ body
		)
		var spirv := _rd.shader_compile_spirv_from_source(source)
		if spirv.compile_error_compute != "":
			push_error(spirv.compile_error_compute)
		var shader := _rd.shader_create_from_spirv(spirv)
		_shaders.append(shader)
		_pipes.append(_rd.compute_pipeline_create(shader))
	var zero := PackedByteArray()
	zero.resize(FLOATS * 4)
	_buffer = _rd.storage_buffer_create(FLOATS * 4, zero)
	_near_sampler = _rd.sampler_create(RDSamplerState.new())
	var wrap := RDSamplerState.new()
	wrap.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	wrap.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	wrap.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	wrap.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	wrap.repeat_w = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	_wrap_sampler = _rd.sampler_create(wrap)
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var cells := PackedByteArray()
	cells.resize(32 * 32 * 32)
	for i in cells.size():
		cells[i] = rng.randi() & 255
	_noise = _texture(RenderingDevice.DATA_FORMAT_R8_UNORM, Vector3i(32, 32, 32), cells)
	var blue := Image.load_from_file(ProjectSettings.globalize_path(FOLDER + "blue_noise.png"))
	blue.convert(Image.FORMAT_R8)
	_blue = _texture(RenderingDevice.DATA_FORMAT_R8_UNORM, Vector3i(64, 64, 1), blue.get_data())


func _text(file: String) -> String:
	return FileAccess.get_file_as_string(FOLDER + file) + "\n"


func _texture(format: int, size: Vector3i, bytes := PackedByteArray()) -> RID:
	var form := RDTextureFormat.new()
	form.format = format as RenderingDevice.DataFormat
	form.width = size.x
	form.height = size.y
	form.depth = size.z
	if size.z > 1:
		form.texture_type = RenderingDevice.TEXTURE_TYPE_3D
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	if bytes.is_empty():
		form.usage_bits |= RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	var data: Array[PackedByteArray] = []
	if not bytes.is_empty():
		data.append(bytes)
	return _rd.texture_create(form, RDTextureView.new(), data)


func _make_targets(screen: Vector2i) -> void:
	for rid: RID in [_raw] + _history:
		if rid.is_valid():
			_rd.free_rid(rid)
	_size = screen
	var small := _small(screen)
	var size := Vector3i(small.x, small.y, 1)
	var half := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	_raw = _texture(half, size)
	_history = [_texture(half, size), _texture(half, size)]
	_usable = false


func _write_data(eye: Transform3D, tan_half: Vector2, planes: Vector2, screen: Vector2i) -> void:
	var f := PackedFloat32Array()
	_matrix(f, Projection(eye))
	_matrix(f, Projection(_prev_view))
	var near := planes.x / (1.0 + planes.y)
	var far := planes.x / planes.y
	var shadow := Atlas.cascades(_sun, eye, tan_half, near, far)
	for map: Projection in shadow.maps:
		_matrix(f, map)
	var to_sun := _sun.global_basis.z.normalized()
	var small := _small(screen)
	var colour := _sun.light_color.srgb_to_linear() * (PI * _sun.light_energy * sun_gain)
	var rows: Array[Vector4] = [
		shadow.splits,
		Vector4(tan_half.x, tan_half.y, planes.x, planes.y),
		Vector4(_prev_tan.x, _prev_tan.y, _frame, 1.0 if _usable and new_weight < 1.0 else 0.0),
		Vector4(to_sun.x, to_sun.y, to_sun.z, maxf(to_sun.y, 0.0)),
		Vector4(low_density, 1.0 / low_height, haze_density, 1.0 / haze_height),
		Vector4(y_ref, start, sky_distance, sun_fade),
		Vector4(wind.x * time, wind.y * time, wind.z * time, noise_strength),
		Vector4(noise_period, new_weight, samples, phase_back_weight),
		Vector4(colour.r, colour.g, colour.b, phase_front),
		Vector4(lit_tint.r, lit_tint.g, lit_tint.b, phase_back),
		Vector4(shade_tint.r, shade_tint.g, shade_tint.b, 0.0),
		Vector4(screen.x, screen.y, small.x, small.y),
	]
	for row in rows:
		f.append_array([row.x, row.y, row.z, row.w])
	var bytes := f.to_byte_array()
	_rd.buffer_update(_buffer, 0, bytes.size(), bytes)


func _matrix(f: PackedFloat32Array, m: Projection) -> void:
	for column in 4:
		f.append_array([m[column].x, m[column].y, m[column].z, m[column].w])


func _uniform(type: RenderingDevice.UniformType, binding: int, ids: Array) -> RDUniform:
	var one := RDUniform.new()
	one.uniform_type = type
	one.binding = binding
	for id: RID in ids:
		one.add_id(id)
	return one


func _run(which: int, uniforms: Array, size: Vector2i) -> void:
	var typed: Array[RDUniform] = []
	typed.assign(uniforms)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipes[which])
	var set0 := UniformSetCacheRD.get_cache(_shaders[which], 0, typed)
	_rd.compute_list_bind_uniform_set(list, set0, 0)
	if which == 0 and not heavy_uniforms.is_empty():
		var set1 := UniformSetCacheRD.get_cache(_shaders[which], 1, heavy_uniforms)
		_rd.compute_list_bind_uniform_set(list, set1, 1)
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()


## The part that must run before the opaques.
class Head:
	extends CompositorEffect
	## Weak, to avoid a reference loop.
	var body: WeakRef

	func _init() -> void:
		effect_callback_type = CompositorEffect.EFFECT_CALLBACK_TYPE_PRE_OPAQUE

	func _render_callback(_type: int, _data: RenderData) -> void:
		var effect: Object = body.get_ref()
		if effect != null:
			effect.call("prepare")
