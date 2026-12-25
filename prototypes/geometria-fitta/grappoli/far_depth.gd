# PROTOTYPE - NOT FOR PRODUCTION
## Keeps the depth of the last frame in ever coarser copies, each holding the farthest and the
## nearest value of the four under it (a "hierarchical depth buffer"). ClusterGeometry asks it
## whether something was wholly hidden a frame ago. Grown from src/rendering/far_depth.gd, which
## keeps the farthest only: the nearest tells how much the view can shift when the eye moves.
class_name FarDepth
extends CompositorEffect

const CODE := preload("res://far_depth.glsl")

## The map and what it was seen with. Read them from the render thread.
var map: RID
var size := Vector2i.ZERO
var levels := 0
var view := Projection()
var eye := Vector3.ZERO
## Metres from the depth d in the map: turn.y / (d - turn.x).
var turn := Vector2.ZERO

var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID
var _nearest: RID
var _slices: Array[RID] = []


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
	if full != size or not map.is_valid():
		_make_map(full)
	var before := buffers.get_depth_texture()
	var finer := full
	for level in levels:
		var now := side_at(full, level)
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
	view = scene.get_cam_projection() * Projection(from.affine_inverse())
	eye = from.origin
	var lens := scene.get_cam_projection()
	turn = Vector2(-lens.z.z, lens.w.z)


## The smallest sides of a texture halve rounding down, ours round up: each copy is a texture of
## its own inside a map with room for all.
func _make_map(full: Vector2i) -> void:
	_drop_map()
	size = full
	levels = levels_for(full)
	var form := RDTextureFormat.new()
	form.format = RenderingDevice.DATA_FORMAT_R32G32_SFLOAT
	form.width = nearest_po2(full.x)
	form.height = nearest_po2(full.y)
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
