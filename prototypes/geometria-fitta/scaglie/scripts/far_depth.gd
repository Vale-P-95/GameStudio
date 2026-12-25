# PROTOTYPE - NOT FOR PRODUCTION
## Keeps the depth of the last frame in ever coarser copies, each holding the farthest and the
## nearest value of the four under it (a "hierarchical depth buffer"). SurfaceGrowth asks it whether something was
## wholly hidden a frame ago. Costs about as much as reading the depth once.
class_name FarDepth
extends CompositorEffect

const CODE := preload("res://shaders/far_depth.glsl")

## The map and what it was seen with. Read them from the render thread.
var map: RID
## Sides of the finest copy, and of the picture it comes from.
var size := Vector2i.ZERO
var seen := Vector2i.ZERO
var levels := 0
var view := Transform3D()
## Of the lens: x and y scale, x and y shift (y already turned as the texture is).
var lens := Vector4.ZERO
## Depth in the map of what is m metres ahead: turn.x + turn.y / m.
var turn := Vector2.ZERO
var eye := Vector3.ZERO

var _rd: RenderingDevice
var _users := 0
var _shader: RID
var _pipeline: RID
var _nearest: RID
var _slices: Array[RID] = []


## The map of this environment, made the first time: all who ask share one. Give it back with `leave`.
static func share(environment: WorldEnvironment) -> FarDepth:
	if environment.compositor == null:
		environment.compositor = Compositor.new()
	var one: FarDepth
	for effect in environment.compositor.compositor_effects:
		if effect is FarDepth:
			one = effect
	if one == null:
		one = FarDepth.new()
		environment.compositor.compositor_effects += [one]
	one._users += 1
	return one


## Takes the map away from the environment when nobody uses it any more.
func leave(environment: WorldEnvironment) -> void:
	_users -= 1
	if _users > 0 or environment.compositor == null:
		return
	var others := environment.compositor.compositor_effects.duplicate()
	others.erase(self)
	environment.compositor.compositor_effects = others


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_OPAQUE
	access_resolved_depth = true
	RenderingServer.call_on_render_thread(_build)


func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE or _rd == null:
		return
	# No call to a method of its own here: the script is already gone. The slices leave with the map.
	for rid: RID in [map, _shader, _nearest]:
		if rid.is_valid():
			_rd.free_rid(rid)


## Sides of the copy `level` steps coarser than `full`, rounded up.
static func side_at(full: Vector2i, level: int) -> Vector2i:
	for i in level:
		full = Vector2i(maxi(1, (full.x + 1) / 2), maxi(1, (full.y + 1) / 2))
	return full


## Copies needed to get from `full` to a single value.
static func levels_for(full: Vector2i) -> int:
	var count := 1
	while side_at(full, count - 1) != Vector2i.ONE:
		count += 1
	return count


func _build() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	_shader = _rd.shader_create_from_spirv(CODE.get_spirv())
	_pipeline = _rd.compute_pipeline_create(_shader)
	_nearest = _rd.sampler_create(RDSamplerState.new())


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if _rd == null or not _pipeline.is_valid() or buffers == null:
		return
	var full := buffers.get_internal_size()
	if full != seen or not map.is_valid():
		_make_map(full)
	var before := buffers.get_depth_texture()
	var finer := full
	for level in levels:
		var now := side_at(size, level)
		var uniforms := UniformSetCacheRD.get_cache(
			_shader, 0, [_sampled(0, before), _image(1, _slices[level])]
		)
		var push := PackedInt32Array([finer.x, finer.y, 1 if level == 0 else 0, 0]).to_byte_array()
		# A list each: a copy reads the one before.
		var list := _rd.compute_list_begin()
		_rd.compute_list_bind_compute_pipeline(list, _pipeline)
		_rd.compute_list_bind_uniform_set(list, uniforms, 0)
		_rd.compute_list_set_push_constant(list, push, push.size())
		_rd.compute_list_dispatch(list, ceili(now.x / 8.0), ceili(now.y / 8.0), 1)
		_rd.compute_list_end()
		before = _slices[level]
		finer = now
	var scene := data.get_render_scene_data()
	var from := scene.get_cam_transform()
	# The engine has already turned it to the texture: y down, 1 near, 0 far.
	var through := scene.get_cam_projection()
	view = from.affine_inverse()
	lens = Vector4(through.x.x, through.y.y, through.z.x, through.z.y)
	turn = Vector2(-through.z.z, through.w.z)
	eye = from.origin


## The smallest sides of a texture halve rounding down, ours round up: each copy is a texture of
## its own inside a map with room for all.
func _make_map(full: Vector2i) -> void:
	_drop_map()
	seen = full
	# The finest copy is half the picture: a quarter of the memory, and small balls lose little.
	size = side_at(full, 1)
	levels = levels_for(size)
	var form := RDTextureFormat.new()
	form.format = RenderingDevice.DATA_FORMAT_R32G32_SFLOAT
	form.width = nearest_po2(size.x)
	form.height = nearest_po2(size.y)
	form.mipmaps = levels
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	map = _rd.texture_create(form, RDTextureView.new())
	for level in levels:
		_slices.append(_rd.texture_create_shared_from_slice(RDTextureView.new(), map, 0, level))


func _drop_map() -> void:
	if map.is_valid():
		# The slices go away with the map.
		_rd.free_rid(map)
	map = RID()
	_slices.clear()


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
