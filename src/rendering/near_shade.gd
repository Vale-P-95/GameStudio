## The ambient occlusion of the engine, without what it makes everything else pay. With the one of
## the engine on, the first pass over the scene also writes normals, and so every leaf and rock runs
## its whole material twice. This one reads the slope of things from the depth alone, and hands its
## shade to the engine in the place of the engine's own, which stays off.
##
## Usage: `NearShade.take_over(world_environment)` takes the settings of its environment and turns
## the occlusion of the engine off; `give_back` undoes it. Forward+ only, one view, perspective
## cameras. Not together with SkyShade, which fills the same place.
class_name NearShade
extends CompositorEffect

const CODE := preload("res://src/rendering/near_shade.glsl")
const SCOPE := &"near_shade"
## Where the engine looks for its own occlusion when it draws the colours (ss_effects.cpp, 4.7).
const ENGINE_SHADE := &"rb_ssao"
const FINAL := &"final"
const PUSH_BYTES := 80
const PASSES: Array[StringName] = [
	&"shrink", &"shrink_points", &"look", &"smooth_out", &"spread", &"spread_points"
]
## Where the shade fades with distance (m): the engine's own figures.
const FADE_FROM := 50.0
const FADE_TO := 300.0

var _node: WorldEnvironment
var _environment: Environment
var _lit := false
var _rd: RenderingDevice
var _shaders: Dictionary[StringName, RID] = {}
var _pipelines: Dictionary[StringName, RID] = {}
var _nearest: RID


## The end of the frame: turns the occlusion of the engine off again, before the next one begins.
class Tail:
	extends CompositorEffect
	var head: NearShade

	func _init(of: NearShade) -> void:
		head = of
		effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT

	func _render_callback(_type: int, _data: RenderData) -> void:
		if head != null and head._lit:
			head._switch(false)


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	RenderingServer.call_on_render_thread(_build)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		# The pipelines go away with their shaders.
		for rid: RID in _shaders.values() + [_nearest]:
			if rid.is_valid():
				_rd.free_rid(rid)


## Puts this effect in the place of the occlusion of `node`; null if it had none.
static func take_over(node: WorldEnvironment) -> NearShade:
	if not node.environment.ssao_enabled:
		return null
	var effect := NearShade.new()
	effect._node = node
	effect._environment = node.environment
	node.environment.ssao_enabled = false
	if node.compositor == null:
		node.compositor = Compositor.new()
	# Held by the compositor alone: it knows the head, the head does not know it.
	node.compositor.compositor_effects += [effect, Tail.new(effect)]
	return effect


static func give_back(node: WorldEnvironment) -> void:
	if node.compositor == null:
		return
	var all := node.compositor.compositor_effects
	var others := all.filter(
		func(one: CompositorEffect) -> bool: return not (one is NearShade or one is Tail)
	)
	if others.size() < all.size():
		node.compositor.compositor_effects = others
		node.environment.ssao_enabled = true


## The one at work on `node`, or null.
static func of(node: WorldEnvironment) -> NearShade:
	if node.compositor != null:
		for one in node.compositor.compositor_effects:
			if one is NearShade:
				return one
	return null


func _build() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	for pass_name in PASSES:
		_shaders[pass_name] = _rd.shader_create_from_spirv(CODE.get_spirv(pass_name))
		_pipelines[pass_name] = _rd.compute_pipeline_create(_shaders[pass_name])
	_nearest = _rd.sampler_create(RDSamplerState.new())


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if _rd == null or buffers == null or not is_at_home():
		return
	var size := buffers.get_internal_size()
	var half := (size + Vector2i.ONE) / 2
	_make(buffers, size, half)
	var points := buffers.get_msaa_3d() != RenderingServer.VIEWPORT_MSAA_DISABLED
	var depth := buffers.get_depth_layer(0, points)
	var far := buffers.get_texture(SCOPE, &"far")
	var slope := buffers.get_texture(SCOPE, &"slope")
	var seen := buffers.get_texture(SCOPE, &"seen")
	var even := buffers.get_texture(SCOPE, &"even")
	var final := buffers.get_texture(ENGINE_SHADE, FINAL)
	var push := push_constant(data.get_render_scene_data().get_cam_projection(), half)
	_run(&"shrink_points" if points else &"shrink", push, half, [depth], [far, slope])
	_run(&"look", push, half, [far, slope], [seen])
	_run(&"smooth_out", push, half, [seen], [even])
	_run(&"smooth_out", push, half, [even], [seen])
	_run(&"spread_points" if points else &"spread", push, size, [depth, seen, far], [final])
	# From here to the end of the frame the engine believes this is its own.
	_switch(true)


func _switch(on: bool) -> void:
	_lit = on
	RenderingServer.environment_set_ssao(
		_environment.get_rid(),
		on,
		_environment.ssao_radius,
		_environment.ssao_intensity,
		_environment.ssao_power,
		_environment.ssao_detail,
		_environment.ssao_horizon,
		_environment.ssao_sharpness,
		_environment.ssao_light_affect,
		_environment.ssao_ao_channel_affect
	)


## Rooms put their own environment on the same node, with their own occlusion: there this one
## steps aside. So it does if somebody turns the one of the engine on.
func is_at_home() -> bool:
	return (
		_environment != null
		and is_instance_valid(_node)
		and _node.environment == _environment
		and not _environment.ssao_enabled
	)


## The constants of the shader, in its order. The size is written by each pass.
func push_constant(lens: Projection, half: Vector2i) -> PackedByteArray:
	var up := 1.0 / absf(lens.y.y)
	var values: Array[float] = [
		1.0 / half.x,
		1.0 / half.y,
		1.0 / lens.x.x,
		up,
		lens.z.z,
		lens.w.z,
		_environment.ssao_radius,
		_environment.ssao_intensity,
		_environment.ssao_power,
		_environment.ssao_detail,
		_environment.ssao_horizon,
		_environment.ssao_radius * 1.2 / up,
		FADE_FROM,
		FADE_TO,
		_environment.ssao_sharpness,
	]
	var bytes := PackedByteArray()
	bytes.resize(PUSH_BYTES)
	for i in values.size():
		bytes.encode_float(8 + i * 4, values[i])
	return bytes


func _run(
	pass_name: StringName, push: PackedByteArray, size: Vector2i, read: Array, write: Array
) -> void:
	var uniforms: Array[RDUniform] = []
	for texture: RID in read:
		var uniform := RDUniform.new()
		uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		uniform.binding = uniforms.size()
		uniform.add_id(_nearest)
		uniform.add_id(texture)
		uniforms.append(uniform)
	for texture: RID in write:
		var uniform := RDUniform.new()
		uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
		uniform.binding = uniforms.size()
		uniform.add_id(texture)
		uniforms.append(uniform)
	push.encode_s32(0, size.x)
	push.encode_s32(4, size.y)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipelines[pass_name])
	_rd.compute_list_bind_uniform_set(
		list, UniformSetCacheRD.get_cache(_shaders[pass_name], 0, uniforms), 0
	)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()


func _make(buffers: RenderSceneBuffersRD, size: Vector2i, half: Vector2i) -> void:
	if not buffers.has_texture(SCOPE, &"far"):
		_texture(buffers, SCOPE, &"far", RenderingDevice.DATA_FORMAT_R32_SFLOAT, half)
		_texture(buffers, SCOPE, &"slope", RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, half)
		_texture(buffers, SCOPE, &"seen", RenderingDevice.DATA_FORMAT_R8G8_UNORM, half)
		_texture(buffers, SCOPE, &"even", RenderingDevice.DATA_FORMAT_R8G8_UNORM, half)
	if not buffers.has_texture(ENGINE_SHADE, FINAL):
		_texture(buffers, ENGINE_SHADE, FINAL, RenderingDevice.DATA_FORMAT_R8_UNORM, size)


func _texture(
	buffers: RenderSceneBuffersRD,
	scope: StringName,
	name: StringName,
	form: RenderingDevice.DataFormat,
	size: Vector2i
) -> void:
	var usage := (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	)
	buffers.create_texture(
		scope, name, form, usage, RenderingDevice.TEXTURE_SAMPLES_1, size, 1, 1, true, false
	)
