## Copies the depth of the solid things of a frame to the processor, once, when asked.
extends CompositorEffect

const DepthMap := preload("res://tools/godot/cost_lens/depth_map.gd")
## Read as text: tools/ is outside the import, so the shader is compiled here.
const CODE := "res://tools/godot/cost_lens/depth_grab.glsl"

var size := Vector2i.ZERO

var _rd: RenderingDevice
var _shader: RID
var _pipeline: RID
var _nearest: RID
var _values := PackedFloat32Array()
var _wanted := false


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_OPAQUE
	access_resolved_depth = true
	RenderingServer.call_on_render_thread(_build)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		for rid: RID in [_shader, _nearest]:
			if rid.is_valid():
				_rd.free_rid(rid)


## Draws one more frame and gives its depth.
func take(tree: SceneTree) -> DepthMap:
	_wanted = true
	while _wanted:
		await tree.process_frame
		await RenderingServer.frame_post_draw
	return DepthMap.new(_values, size)


func _build() -> void:
	_rd = RenderingServer.get_rendering_device()
	var source := RDShaderSource.new()
	source.source_compute = FileAccess.get_file_as_string(CODE).replace("#[compute]", "")
	_shader = _rd.shader_create_from_spirv(_rd.shader_compile_spirv_from_source(source))
	_pipeline = _rd.compute_pipeline_create(_shader)
	_nearest = _rd.sampler_create(RDSamplerState.new())


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if not _wanted or buffers == null or not _pipeline.is_valid():
		return
	size = buffers.get_internal_size()
	var store := _rd.storage_buffer_create(size.x * size.y * 4)
	var depth := RDUniform.new()
	depth.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	depth.binding = 0
	depth.add_id(_nearest)
	depth.add_id(buffers.get_depth_texture())
	var out := RDUniform.new()
	out.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	out.binding = 1
	out.add_id(store)
	var uniforms := _rd.uniform_set_create([depth, out], _shader, 0)
	var push := PackedInt32Array([size.x, size.y, 0, 0]).to_byte_array()
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	_rd.compute_list_bind_uniform_set(list, uniforms, 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()
	_values = _rd.buffer_get_data(store).to_float32_array()
	_rd.free_rid(store)
	_wanted = false
