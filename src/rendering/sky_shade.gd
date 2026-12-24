## Soft darkness where the sky is hidden (under eaves, at the foot of walls, inside crowns) and
## light thrown back by what the sun strikes near by, tinted by it. Works on every material of the
## game without touching a shader: the result is handed to the engine in the place of its own
## ambient occlusion and indirect light, which stay off and cost nothing.
##
## Usage: `SkyShade.apply(world_environment, SkyShade.new())`, and null to take it off. Off by
## default. Forward+ only, one view, perspective cameras.
class_name SkyShade
extends CompositorEffect

const CODE := preload("res://src/rendering/sky_shade.glsl")
const SCOPE := &"sky_shade"
## Where the engine looks for its own effects when it draws the colours (ss_effects.h, 4.7).
const ENGINE_SHADE := &"rb_ssao"
const ENGINE_BOUNCE := &"rb_ssil"
const FINAL := &"final"
## Slices of the look around each point: 2 is the full version, 1 the light one.
const FULL_SLICES := 2
## Bytes of the constants handed to the shader.
const PUSH_BYTES := 128
const PASSES: Array[StringName] = [
	&"shrink",
	&"shrink_points",
	&"halve",
	&"look",
	&"smooth_out",
	&"spread",
	&"spread_points",
	&"light"
]

## How far around a point things hide the sky from it (m).
@export_range(0.2, 6.0, 0.1) var radius := 2.5
## How deep things are taken to be, as only their front is seen (m).
@export_range(0.05, 2.0, 0.05) var thickness := 0.35
@export_range(10.0, 300.0, 1.0) var distance_end := 120.0
@export_range(0.0, 1.0, 0.05) var strength := 1.0
## Above 1 deepens the creases and leaves the open places alone.
@export_range(0.5, 4.0, 0.1) var power := 1.8
## Share of the darkness that falls on the sun and the lamps too, as a painter would. The
## storybook light fills its shadows by itself, so without it the shadows would stay flat.
@export_range(0.0, 1.0, 0.05) var on_lights := 0.2
## Strength of the light thrown back.
@export_range(0.0, 4.0, 0.1) var bounce := 2.0
## Hue of the light of the sky, violet blue in the painted plates. Only its hue counts: how strong
## the light is comes from the environment, so night, rain and rooms keep their own.
@export var sky_hue := Color(0.53, 0.6, 0.79)
## How much of the plain ambient light of the land gives way to that hue.
@export_range(0.0, 1.0, 0.05) var sky_share := 0.7
## Strength of that light against the plain one: below 1 the shade is deeper than today.
@export_range(0.2, 1.5, 0.05) var sky_fill := 0.9

var _slices := FULL_SLICES
var _node: WorldEnvironment
var _environment: Environment
var _lit := false
var _tail: Tail
var _rd: RenderingDevice
var _shaders: Dictionary[StringName, RID] = {}
var _pipelines: Dictionary[StringName, RID] = {}
var _nearest: RID
var _linear: RID
var _last_view := Projection()
var _last_size := Vector2i.ZERO


## The end of the frame: keeps a small copy of the picture for the light of the next one, and
## puts the switches of the engine back.
class Tail:
	extends CompositorEffect
	var head: SkyShade

	func _init(of: SkyShade) -> void:
		head = of
		effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
		access_resolved_color = true

	func _render_callback(_type: int, data: RenderData) -> void:
		var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
		if head != null and buffers != null:
			head._keep_light(buffers)


func _init(slices := FULL_SLICES) -> void:
	_slices = slices
	effect_callback_type = EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	RenderingServer.call_on_render_thread(_build)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		# The pipelines go away with their shaders.
		for rid: RID in _shaders.values() + [_nearest, _linear]:
			if rid.is_valid():
				_rd.free_rid(rid)


## Puts the effect on the compositor of `node`, or takes it off with null.
static func apply(node: WorldEnvironment, effect: SkyShade) -> void:
	var compositor := node.compositor
	if compositor == null:
		compositor = Compositor.new()
		node.compositor = compositor
	var others := compositor.compositor_effects.filter(
		func(one: CompositorEffect) -> bool: return not (one is SkyShade or one is Tail)
	)
	if effect != null:
		effect._node = node
		effect._environment = node.environment
		# Held by the compositor alone: it knows the head, the head does not know it.
		others.append_array([effect, Tail.new(effect)])
	compositor.compositor_effects = others


func _build() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	for pass_name in PASSES:
		var shader := _rd.shader_create_from_spirv(CODE.get_spirv(pass_name))
		_shaders[pass_name] = shader
		var constants: Array[RDPipelineSpecializationConstant] = []
		if pass_name == &"look":
			var slices := RDPipelineSpecializationConstant.new()
			slices.constant_id = 0
			slices.value = _slices
			constants.append(slices)
		_pipelines[pass_name] = _rd.compute_pipeline_create(shader, constants)
	_nearest = _rd.sampler_create(RDSamplerState.new())
	var soft := RDSamplerState.new()
	soft.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	soft.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_linear = _rd.sampler_create(soft)


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if _rd == null or buffers == null or not is_outdoors():
		return
	var size := buffers.get_internal_size()
	var half := (size + Vector2i.ONE) / 2
	_make(buffers, size, half)
	var scene := data.get_render_scene_data()
	var lens := scene.get_cam_projection()
	var view := lens * Projection(scene.get_cam_transform().affine_inverse())
	var to_last := _last_view * view.inverse()
	if size != _last_size:
		to_last = Projection.IDENTITY
	_last_view = view
	_last_size = size
	var points := buffers.get_msaa_3d() != RenderingServer.VIEWPORT_MSAA_DISABLED
	var depth := buffers.get_depth_layer(0, points)
	var fars: Array[RID] = []
	for name: StringName in [&"far_0", &"far_1", &"far_2"]:
		fars.append(buffers.get_texture(SCOPE, name))
	var seen := buffers.get_texture(SCOPE, &"seen")
	var smoothed := buffers.get_texture(SCOPE, &"smoothed")
	var before := buffers.get_texture(SCOPE, &"light")
	var push := push_constant(to_last, lens, size, _ambient())
	_run(&"shrink_points" if points else &"shrink", push, half, [depth], [fars[0]])
	_run(&"halve", push, (half + Vector2i.ONE) / 2, [fars[0]], [fars[1]])
	_run(&"halve", push, (half + Vector2i.ONE * 3) / 4, [fars[1]], [fars[2]])
	_run(&"look", push, half, [fars[0], fars[1], fars[2], before], [seen])
	_run(&"smooth_out", push, half, [seen, fars[0]], [smoothed])
	_run(
		&"spread_points" if points else &"spread",
		push,
		size,
		[depth, smoothed, fars[0]],
		[buffers.get_texture(ENGINE_SHADE, FINAL), buffers.get_texture(ENGINE_BOUNCE, FINAL)]
	)
	# From here to the end of the frame the engine believes these are its own.
	_switch(true)
	_lit = true


func _keep_light(buffers: RenderSceneBuffersRD) -> void:
	if not _lit:
		return
	_lit = false
	_switch(false)
	if _rd == null or not buffers.has_texture(SCOPE, &"light"):
		return
	var quarter := (buffers.get_internal_size() + Vector2i.ONE * 3) / 4
	var push := PackedByteArray()
	push.resize(PUSH_BYTES)
	_run(
		&"light",
		push,
		quarter,
		[buffers.get_color_texture()],
		[buffers.get_texture(SCOPE, &"light")]
	)


func _switch(on: bool) -> void:
	RenderingServer.environment_set_ssao(
		_environment.get_rid(), on, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, on_lights, 1.0
	)
	# The server hides this one from scripts: the resource passes it on at once.
	_environment.ssil_enabled = on


## Rooms put their own environment on the same node, with their own light and occlusion: there the
## effect steps aside.
func is_outdoors() -> bool:
	return _environment != null and is_instance_valid(_node) and _node.environment == _environment


func _ambient() -> Color:
	var plain := _environment.ambient_light_color.srgb_to_linear()
	return plain * _environment.ambient_light_energy


## The light of the sky for the shader: as strong as `ambient` (linear), of our hue, with the share
## it takes in the alpha.
func sky_light(ambient: Color) -> Color:
	var hue := sky_hue.srgb_to_linear()
	var level := ambient.get_luminance() / maxf(hue.get_luminance(), 0.001) * sky_fill
	return Color(hue.r * level, hue.g * level, hue.b * level, sky_share).clamp()


## The constants of the shader, in its order. The size is written by each pass.
func push_constant(
	to_last: Projection, lens: Projection, size: Vector2i, ambient := Color.BLACK
) -> PackedByteArray:
	var bytes := PackedByteArray()
	bytes.resize(PUSH_BYTES)
	for column in 4:
		for row in 4:
			bytes.encode_float((column * 4 + row) * 4, to_last[column][row])
	bytes.encode_float(64, 1.0 / lens.x.x)
	bytes.encode_float(68, 1.0 / lens.y.y)
	bytes.encode_float(72, lens.z.x)
	bytes.encode_float(76, lens.z.y)
	bytes.encode_float(80, lens.z.z)
	bytes.encode_float(84, lens.w.z)
	bytes.encode_float(96, radius)
	bytes.encode_float(100, thickness)
	bytes.encode_float(104, distance_end)
	bytes.encode_float(108, absf(lens.y.y) * size.y * 0.25)
	bytes.encode_float(112, strength)
	bytes.encode_float(116, bounce)
	bytes.encode_float(120, power)
	bytes.encode_u32(124, sky_light(ambient).to_abgr32())
	return bytes


func _run(
	pass_name: StringName, push: PackedByteArray, size: Vector2i, read: Array, write: Array
) -> void:
	var uniforms: Array[RDUniform] = []
	for texture: RID in read:
		var uniform := RDUniform.new()
		uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		uniform.binding = uniforms.size()
		var soft := (pass_name == &"look" and uniforms.size() == 3) or pass_name == &"light"
		uniform.add_id(_linear if soft else _nearest)
		uniform.add_id(texture)
		uniforms.append(uniform)
	for texture: RID in write:
		var uniform := RDUniform.new()
		uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
		uniform.binding = uniforms.size()
		uniform.add_id(texture)
		uniforms.append(uniform)
	push.encode_s32(88, size.x)
	push.encode_s32(92, size.y)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipelines[pass_name])
	_rd.compute_list_bind_uniform_set(
		list, UniformSetCacheRD.get_cache(_shaders[pass_name], 0, uniforms), 0
	)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()


func _make(buffers: RenderSceneBuffersRD, size: Vector2i, half: Vector2i) -> void:
	var small := RenderingDevice.DATA_FORMAT_R16_SFLOAT
	var colour := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	if not buffers.has_texture(SCOPE, &"far_0"):
		_texture(buffers, SCOPE, &"far_0", small, half)
		_texture(buffers, SCOPE, &"far_1", small, (half + Vector2i.ONE) / 2)
		_texture(buffers, SCOPE, &"far_2", small, (half + Vector2i.ONE * 3) / 4)
		_texture(buffers, SCOPE, &"seen", colour, half)
		_texture(buffers, SCOPE, &"smoothed", colour, half)
		_texture(buffers, SCOPE, &"light", colour, (size + Vector2i.ONE * 3) / 4)
		_rd.texture_clear(buffers.get_texture(SCOPE, &"light"), Color.BLACK, 0, 1, 0, 1)
	if not buffers.has_texture(ENGINE_SHADE, FINAL):
		_texture(buffers, ENGINE_SHADE, FINAL, RenderingDevice.DATA_FORMAT_R8_UNORM, size)
	if not buffers.has_texture(ENGINE_BOUNCE, FINAL):
		_texture(buffers, ENGINE_BOUNCE, FINAL, colour, size)


func _texture(
	buffers: RenderSceneBuffersRD,
	scope: StringName,
	name: StringName,
	form: RenderingDevice.DataFormat,
	size: Vector2i
) -> void:
	var usage := (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	)
	buffers.create_texture(
		scope, name, form, usage, RenderingDevice.TEXTURE_SAMPLES_1, size, 1, 1, true, false
	)
