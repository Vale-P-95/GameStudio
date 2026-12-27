## Reads the depth of one camera back from the card, as raw 32 bit floats.
extends CompositorEffect

const CODE := """
#version 450
layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D from;
layout(r32f, set = 0, binding = 1) uniform restrict writeonly image2D to;
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (all(lessThan(at, imageSize(to)))) {
		imageStore(to, at, texelFetch(from, at, 0));
	}
}
"""

## What is read: the depth, or with true the darkness that the engine is about to use.
var shade := false
var wanted := false
## The drawing runs on its own thread: only the frame seen from here is the one asked for.
var seen_from := Transform3D()
## A row of eyes asked for in one go, and what came back: the drawing is a frame or two behind.
var row: Dictionary[int, Transform3D] = {}
var got: Dictionary[int, PackedByteArray] = {}
var bytes := PackedByteArray()
var size := Vector2i.ZERO
var projection := Projection()
var _shader := RID()
var _pipeline := RID()
var _sampler := RID()


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	access_resolved_depth = true


func _render_callback(_type: int, data: RenderData) -> void:
	if not wanted and row.is_empty():
		return
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if buffers == null:
		return
	var now := data.get_render_scene_data().get_cam_transform()
	var which := -1
	for index: int in row:
		if _same(now, row[index]):
			which = index
	if which < 0 and not (wanted and _same(now, seen_from)):
		return
	var rd := RenderingServer.get_rendering_device()
	if not _shader.is_valid():
		var source := RDShaderSource.new()
		source.source_compute = CODE
		_shader = rd.shader_create_from_spirv(rd.shader_compile_spirv_from_source(source))
		_pipeline = rd.compute_pipeline_create(_shader)
		_sampler = rd.sampler_create(RDSamplerState.new())
	size = buffers.get_internal_size()
	projection = data.get_render_scene_data().get_cam_projection()
	var form := RDTextureFormat.new()
	form.width = size.x
	form.height = size.y
	form.format = RenderingDevice.DATA_FORMAT_R32_SFLOAT
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	var copy := rd.texture_create(form, RDTextureView.new())
	var from := RDUniform.new()
	from.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	from.add_id(_sampler)
	if shade:
		from.add_id(
			(
				buffers.get_texture(&"rb_ssao", &"final")
				if buffers.has_texture(&"rb_ssao", &"final")
				else buffers.get_depth_layer(0)
			)
		)
	else:
		from.add_id(buffers.get_depth_layer(0))
	var to := RDUniform.new()
	to.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	to.binding = 1
	to.add_id(copy)
	var uniforms := rd.uniform_set_create([from, to], _shader, 0)
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, _pipeline)
	rd.compute_list_bind_uniform_set(list, uniforms, 0)
	rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	rd.compute_list_end()
	bytes = rd.texture_get_data(copy, 0)
	rd.free_rid(uniforms)
	rd.free_rid(copy)
	if which >= 0:
		row.erase(which)
		got[which] = bytes
	else:
		wanted = false


static func _same(one: Transform3D, two: Transform3D) -> bool:
	return (
		one.origin.distance_to(two.origin) < 0.005 and one.basis.z.distance_to(two.basis.z) < 0.0005
	)
