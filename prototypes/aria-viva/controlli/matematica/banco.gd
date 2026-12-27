## Small bench: runs GLSL text (with the real .glslinc inside) and gives the floats back.
extends RefCounted

var rd := RenderingServer.create_local_rendering_device()


static func text(file: String) -> String:
	return FileAccess.get_file_as_string("res://" + file) + "\n"


## `body` writes o.v[id * STRIDE + k].
func run(body: String, count: int, stride: int) -> PackedFloat32Array:
	var source := RDShaderSource.new()
	source.source_compute = (
		"#version 450\nlayout(local_size_x = 1) in;\n#define STRIDE %d\n" % stride
		+ "layout(set = 0, binding = 0, std430) restrict writeonly buffer Out { float v[]; } o;\n"
		+ body
	)
	var spirv := rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
	var shader := rd.shader_create_from_spirv(spirv)
	var pipe := rd.compute_pipeline_create(shader)
	var buffer := rd.storage_buffer_create(count * stride * 4)
	var one := RDUniform.new()
	one.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	one.add_id(buffer)
	var group := rd.uniform_set_create([one], shader, 0)
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, pipe)
	rd.compute_list_bind_uniform_set(list, group, 0)
	rd.compute_list_dispatch(list, count, 1, 1)
	rd.compute_list_end()
	rd.submit()
	rd.sync()
	return rd.buffer_get_data(buffer).to_float32_array()
