## Soft darkness where the sky is hidden (under eaves, at the foot of walls, inside crowns) and
## shade that leans to violet blue as in the painted plates. Works on every material of the game
## without touching a shader: the darkness is handed to the engine in the place of its own ambient
## occlusion, which stays off and costs nothing, and the plain light of the land changes hue only
## while the picture is drawn.
##
## Usage: `SkyShade.apply(world_environment, SkyShade.new())`, and null to take it off. Off by
## default. Forward+ only, one view, perspective cameras.
class_name SkyShade
extends CompositorEffect

const CODE := preload("res://src/rendering/sky_shade.glsl")
const SCOPE := &"sky_shade"
## Where the engine looks for its own effect when it draws the colours (ss_effects.h, 4.7).
const ENGINE_SHADE := &"rb_ssao"
const FINAL := &"final"
## Bytes of the constants handed to the shader.
const PUSH_BYTES := 64
const PASSES: Array[StringName] = [
	&"shrink", &"shrink_points", &"halve", &"look", &"smooth_out", &"spread", &"spread_points"
]

## How far around a point things hide the sky from it (m).
@export_range(0.2, 6.0, 0.1) var radius := 2.5
## How deep things are taken to be, as only their front is seen (m).
@export_range(0.05, 2.0, 0.05) var thickness := 0.35
@export_range(10.0, 300.0, 1.0) var distance_end := 120.0
@export_range(0.0, 1.0, 0.05) var strength := 1.0
## Above 1 deepens the creases and leaves the open places alone.
@export_range(0.5, 4.0, 0.1) var power := 1.4
## Share of the darkness that falls on the sun and the lamps too, as a painter would. The
## storybook light fills its shadows by itself, so without it the shadows would stay flat.
@export_range(0.0, 1.0, 0.05) var on_lights := 0.1
## Hue of the light of the sky, violet blue in the painted plates. Only its hue counts: how strong
## the light is comes from the environment, so night and rain keep their own.
@export var sky_hue := Color(0.53, 0.6, 0.79)
## How much of the plain ambient light of the land gives way to that hue.
@export_range(0.0, 1.0, 0.05) var sky_share := 0.7
## Strength of that light against the plain one: below 1 the shade is deeper than today.
@export_range(0.2, 1.5, 0.05) var sky_fill := 0.8

var _slices := 1
var _node: WorldEnvironment
var _environment: Environment
var _lit := false
var _rd: RenderingDevice
var _shaders: Dictionary[StringName, RID] = {}
var _pipelines: Dictionary[StringName, RID] = {}
var _nearest: RID


## After the opaque things: gives the environment back as it was. Blades of grass are drawn later,
## with soft edges, and keep the gold of the land.
class Tail:
	extends CompositorEffect
	var head: SkyShade

	func _init(of: SkyShade) -> void:
		head = of
		effect_callback_type = EFFECT_CALLBACK_TYPE_PRE_TRANSPARENT

	func _render_callback(_type: int, _data: RenderData) -> void:
		if head != null and head._lit:
			head._lit = false
			head._switch(false)


## `slices` is how many cuts of the surroundings each point looks at: 2 has less grain and costs
## more, to the eye they are alike.
func _init(slices := 1) -> void:
	_slices = slices
	effect_callback_type = EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	RenderingServer.call_on_render_thread(_build)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		# The pipelines go away with their shaders.
		for rid: RID in _shaders.values() + [_nearest]:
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


## Rooms put their own environment on the same node, with their own light and occlusion: there the
## effect steps aside.
func is_outdoors() -> bool:
	return _environment != null and is_instance_valid(_node) and _node.environment == _environment


## The plain light of the land leaning to our hue: `sky_share` of it changes, as strong as
## `sky_fill` says.
func sky_light(plain: Color) -> Color:
	var before := plain.srgb_to_linear()
	var hue := sky_hue.srgb_to_linear()
	var level := before.get_luminance() / maxf(hue.get_luminance(), 0.001) * sky_fill
	var sky := Color(hue.r * level, hue.g * level, hue.b * level, before.a)
	return before.lerp(sky, sky_share).linear_to_srgb()


## The constants of the shader, in its order. The size is written by each pass.
func push_constant(lens: Projection, size: Vector2i) -> PackedByteArray:
	var bytes := PackedByteArray()
	bytes.resize(PUSH_BYTES)
	bytes.encode_float(0, 1.0 / lens.x.x)
	bytes.encode_float(4, 1.0 / lens.y.y)
	bytes.encode_float(8, lens.z.x)
	bytes.encode_float(12, lens.z.y)
	bytes.encode_float(16, lens.z.z)
	bytes.encode_float(20, lens.w.z)
	bytes.encode_float(32, radius)
	bytes.encode_float(36, thickness)
	bytes.encode_float(40, distance_end)
	bytes.encode_float(44, absf(lens.y.y) * size.y * 0.25)
	bytes.encode_float(48, strength)
	bytes.encode_float(52, power)
	return bytes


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


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if _rd == null or buffers == null or not is_outdoors():
		return
	var size := buffers.get_internal_size()
	var half := (size + Vector2i.ONE) / 2
	_make(buffers, size, half)
	var points := buffers.get_msaa_3d() != RenderingServer.VIEWPORT_MSAA_DISABLED
	var depth := buffers.get_depth_layer(0, points)
	var fars: Array[RID] = []
	for name: StringName in [&"far_0", &"far_1", &"far_2"]:
		fars.append(buffers.get_texture(SCOPE, name))
	var seen := buffers.get_texture(SCOPE, &"seen")
	var smoothed := buffers.get_texture(SCOPE, &"smoothed")
	var final := buffers.get_texture(ENGINE_SHADE, FINAL)
	var push := push_constant(data.get_render_scene_data().get_cam_projection(), size)
	_run(&"shrink_points" if points else &"shrink", push, half, [depth], fars[0])
	_run(&"halve", push, (half + Vector2i.ONE) / 2, [fars[0]], fars[1])
	_run(&"halve", push, (half + Vector2i.ONE * 3) / 4, [fars[1]], fars[2])
	_run(&"look", push, half, fars, seen)
	_run(&"smooth_out", push, half, [seen, fars[0]], smoothed)
	_run(&"spread_points" if points else &"spread", push, size, [depth, smoothed, fars[0]], final)
	# From here to the transparent things the engine believes this is its own.
	_lit = true
	_switch(true)


func _switch(on: bool) -> void:
	var rid := _environment.get_rid()
	var plain := _environment.ambient_light_color
	RenderingServer.environment_set_ssao(rid, on, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, on_lights, 1.0)
	RenderingServer.environment_set_ambient_light(
		rid,
		sky_light(plain) if on else plain,
		_environment.ambient_light_source as RenderingServer.EnvironmentAmbientSource,
		_environment.ambient_light_energy,
		_environment.ambient_light_sky_contribution,
		_environment.reflected_light_source as RenderingServer.EnvironmentReflectionSource
	)


func _run(
	pass_name: StringName, push: PackedByteArray, size: Vector2i, read: Array[RID], write: RID
) -> void:
	var uniforms: Array[RDUniform] = []
	for texture in read:
		var uniform := RDUniform.new()
		uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		uniform.binding = uniforms.size()
		uniform.add_id(_nearest)
		uniform.add_id(texture)
		uniforms.append(uniform)
	var out := RDUniform.new()
	out.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	out.binding = uniforms.size()
	out.add_id(write)
	uniforms.append(out)
	push.encode_s32(24, size.x)
	push.encode_s32(28, size.y)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipelines[pass_name])
	_rd.compute_list_bind_uniform_set(
		list, UniformSetCacheRD.get_cache(_shaders[pass_name], 0, uniforms), 0
	)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()


func _make(buffers: RenderSceneBuffersRD, size: Vector2i, half: Vector2i) -> void:
	var metres := RenderingDevice.DATA_FORMAT_R16_SFLOAT
	var share := RenderingDevice.DATA_FORMAT_R8_UNORM
	if not buffers.has_texture(SCOPE, &"far_0"):
		_texture(buffers, SCOPE, &"far_0", metres, half)
		_texture(buffers, SCOPE, &"far_1", metres, (half + Vector2i.ONE) / 2)
		_texture(buffers, SCOPE, &"far_2", metres, (half + Vector2i.ONE * 3) / 4)
		_texture(buffers, SCOPE, &"seen", share, half)
		_texture(buffers, SCOPE, &"smoothed", share, half)
	if not buffers.has_texture(ENGINE_SHADE, FINAL):
		_texture(buffers, ENGINE_SHADE, FINAL, share, size)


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
