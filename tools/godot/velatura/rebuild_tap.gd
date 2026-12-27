## Saves what a way of rebuilding the picture starts from, and the whole picture it should give:
## lessons for whatever learns to put it together. One stands at the end of the small picture of
## `SplitShading`, one at the end of the whole picture.
extends CompositorEffect

## The four points of every pixel of the small picture side by side, then how the pixel moved.
## Written here because a tool should not need an import.
const POINTS := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(set = 0, binding = 0) uniform sampler2DMS small_color;
layout(set = 0, binding = 1) uniform sampler2DMS small_depth;
layout(set = 0, binding = 2) uniform sampler2D small_motion;
layout(rgba32f, set = 0, binding = 3) uniform restrict writeonly image2D laid;

void main() {
	ivec2 pixel = ivec2(gl_GlobalInvocationID.xy);
	ivec2 size = textureSize(small_color);
	if (any(greaterThanEqual(pixel, size))) {
		return;
	}
	for (int s = 0; s < 4; s++) {
		vec4 point = vec4(texelFetch(small_color, pixel, s).rgb, texelFetch(small_depth, pixel, s).r);
		imageStore(laid, ivec2(pixel.x + s * size.x, pixel.y), point);
	}
	vec4 motion = vec4(texelFetch(small_motion, pixel, 0).rg, 0.0, 0.0);
	imageStore(laid, ivec2(pixel.x + 4 * size.x, pixel.y), motion);
}
"""
## The whole picture, two pixels a side in one, each weighed as the eye will see it.
const WHOLE := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
layout(set = 0, binding = 0) uniform sampler2D whole;
layout(rgba32f, set = 0, binding = 3) uniform restrict writeonly image2D laid;

void main() {
	ivec2 pixel = ivec2(gl_GlobalInvocationID.xy);
	vec3 sum = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		vec3 c = clamp(texelFetch(whole, pixel * 2 + ivec2(i & 1, i >> 1), 0).rgb, 0.0, 64.0);
		sum += c / (1.0 + max(c.r, max(c.g, c.b)));
	}
	imageStore(laid, pixel, vec4(sum * 0.25, 1.0));
}
"""

var points := false
var laid := PackedByteArray()
## Size of what is laid down, and of the picture it comes from.
var laid_size := Vector2i.ZERO
var size := Vector2i.ZERO
var lens := Projection()
var place := Transform3D()

var _rd := RenderingServer.get_rendering_device()
var _shader: RID
var _pipeline: RID
var _near: RID
var _laid: RID


func _init(of_points: bool = false) -> void:
	points = of_points
	needs_motion_vectors = of_points
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	size = buffers.get_internal_size()
	lens = data.get_render_scene_data().get_cam_projection()
	place = data.get_render_scene_data().get_cam_transform()
	if not _shader.is_valid():
		_make()
	var from: Array[RID] = [buffers.get_color_layer(0, points)]
	if points:
		from += [buffers.get_depth_layer(0, true), buffers.get_velocity_layer(0)]
	var uniforms: Array[RDUniform] = [_uniform(3, [_laid])]
	for i in from.size():
		uniforms.append(_uniform(i, [_near, from[i]]))
	var set_now := UniformSetCacheRD.get_cache(_shader, 0, uniforms)
	var across := ceili((size.x if points else laid_size.x) / 8.0)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	_rd.compute_list_bind_uniform_set(list, set_now, 0)
	_rd.compute_list_dispatch(list, across, ceili(laid_size.y / 8.0), 1)
	_rd.compute_list_end()


## To be called on the render thread, once the frame is drawn.
func read() -> void:
	laid = _rd.texture_get_data(_laid, 0)


func _make() -> void:
	laid_size = Vector2i(size.x * 5, size.y) if points else size / 2
	var source := RDShaderSource.new()
	source.source_compute = POINTS if points else WHOLE
	_shader = _rd.shader_create_from_spirv(_rd.shader_compile_spirv_from_source(source))
	_pipeline = _rd.compute_pipeline_create(_shader)
	_near = _rd.sampler_create(RDSamplerState.new())
	var format := RDTextureFormat.new()
	format.width = laid_size.x
	format.height = laid_size.y
	format.format = RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT
	format.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	_laid = _rd.texture_create(format, RDTextureView.new())


func _uniform(binding: int, ids: Array[RID]) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = (
		RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		if ids.size() > 1
		else RenderingDevice.UNIFORM_TYPE_IMAGE
	)
	uniform.binding = binding
	for id in ids:
		uniform.add_id(id)
	return uniform
