# PROTOTYPE - NOT FOR PRODUCTION
## The plumbing of a compute effect: compiles, binds, runs, and frees all it made in one call.
## Render thread only.
extends RefCounted

const HEAD := "#version 450\nlayout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;\n"

## Put after HEAD to count every read of a texture: [reads of flat maps, of solid ones, points]
## for each pass. The macro does not call itself: the inner name is the real function.
const COUNTER := """
layout(set = 0, binding = 30, std430) restrict buffer Reads { uint of[96]; } reads;
uint reads_flat = 0u;
uint reads_solid = 0u;
int count_read(sampler2D s) { reads_flat++; return 0; }
int count_read(sampler3D s) { reads_solid++; return 0; }
#define textureLod(a, b, c) (count_read(a), textureLod(a, b, c))
#define texelFetch(a, b, c) (count_read(a), texelFetch(a, b, c))
#define textureGather(a, b, c) (count_read(a), textureGather(a, b, c))
"""
const COUNTER_MAIN := """
void main() {
	counted_main();
	atomicAdd(reads.of[%d], reads_flat);
	atomicAdd(reads.of[%d], reads_solid);
	atomicAdd(reads.of[%d], 1u);
}
"""

## Set by misure.gd before the effect starts: counts the reads, or marks the time of each pass.
static var count_reads := false
static var mark_time := false

var rd: RenderingDevice
var folder: String
## With `count_reads`: the counters, three for each shader in the order they were compiled.
var counters: RID
var _made: Array[RID] = []
var _shaders := 0


func _init(device: RenderingDevice, from: String) -> void:
	rd = device
	folder = from


## Remembers something to free later.
func keep(rid: RID) -> RID:
	_made.append(rid)
	return rid


## Frees one thing made here, if it still exists.
func drop(rid: RID) -> void:
	if rid.is_valid():
		_made.erase(rid)
		rd.free_rid(rid)


## Frees everything, last made first. Pipelines and sets go with their shaders and textures.
func release() -> void:
	for i in range(_made.size() - 1, -1, -1):
		rd.free_rid(_made[i])
	_made.clear()


## Text of a file, its path seen from this folder.
func text(file: String) -> String:
	var path := folder.path_join(file).simplify_path()
	var found := FileAccess.get_file_as_string(path)
	if found == "":
		push_error("LivingAir: cannot read " + path)
	return found + "\n"


## Compiles a compute shader of 8x8 groups; an empty RID when it does not compile.
func shader(body: String, defines := "") -> RID:
	var source := RDShaderSource.new()
	source.source_compute = HEAD + defines + (_counted(body) if count_reads else body)
	var spirv := rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
		return RID()
	return keep(rd.shader_create_from_spirv(spirv))


func _counted(body: String) -> String:
	if not counters.is_valid():
		var zero := PackedByteArray()
		zero.resize(96 * 4)
		counters = keep(rd.storage_buffer_create(zero.size(), zero))
	var at := _shaders * 3
	_shaders += 1
	return (
		COUNTER
		+ body.replace("void main()", "void counted_main()")
		+ COUNTER_MAIN % [at, at + 1, at + 2]
	)


func sampler(linear: bool, repeat: bool) -> RID:
	var state := RDSamplerState.new()
	if linear:
		state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
		state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
		state.mip_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
		state.max_lod = 16.0
	if repeat:
		state.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
		state.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
		state.repeat_w = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	return keep(rd.sampler_create(state))


## A texture to read; without `bytes` also to write, and empty.
func texture(format: int, size: Vector3i, bytes := PackedByteArray(), extra := 0) -> RID:
	var form := RDTextureFormat.new()
	form.format = format as RenderingDevice.DataFormat
	form.width = size.x
	form.height = size.y
	form.depth = size.z
	if size.z > 1:
		form.texture_type = RenderingDevice.TEXTURE_TYPE_3D
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | extra
	if not bytes.is_empty():
		return keep(rd.texture_create(form, RDTextureView.new(), [bytes]))
	form.usage_bits |= RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	form.usage_bits |= RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	var made := keep(rd.texture_create(form, RDTextureView.new()))
	rd.texture_clear(made, Color(0, 0, 0, 0), 0, 1, 0, 1)
	return made


## One dispatch over `size` points.
func run(
	made: RID,
	pipe: RID,
	uniforms: Array[RDUniform],
	size: Vector2i,
	push := PackedByteArray(),
	second: Array[RDUniform] = []
) -> void:
	if count_reads:
		uniforms = uniforms.duplicate()
		uniforms.append(single(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 30, counters))
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, pipe)
	rd.compute_list_bind_uniform_set(list, UniformSetCacheRD.get_cache(made, 0, uniforms), 0)
	if not second.is_empty():
		rd.compute_list_bind_uniform_set(list, UniformSetCacheRD.get_cache(made, 1, second), 1)
	if not push.is_empty():
		rd.compute_list_set_push_constant(list, push, push.size())
	rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	rd.compute_list_end()


static func sampled(binding: int, smooth: RID, texture_rid: RID) -> RDUniform:
	var one := RDUniform.new()
	one.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	one.binding = binding
	one.add_id(smooth)
	one.add_id(texture_rid)
	return one


static func image(binding: int, texture_rid: RID) -> RDUniform:
	return single(RenderingDevice.UNIFORM_TYPE_IMAGE, binding, texture_rid)


static func single(type: RenderingDevice.UniformType, binding: int, id: RID) -> RDUniform:
	var one := RDUniform.new()
	one.uniform_type = type
	one.binding = binding
	one.add_id(id)
	return one
