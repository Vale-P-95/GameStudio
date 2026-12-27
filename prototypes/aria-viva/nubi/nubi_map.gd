## PROTOTYPE - NOT FOR PRODUCTION
## The cloud transmission map on the layer: baked by compute from the sky's noise, with mips.

extends RefCounted

const SIZE := 1024
const LEVELS := 11
const HEAD := """#version 450
layout(local_size_x = 8, local_size_y = 8) in;
"""
const BAKE := """
layout(set = 0, binding = 0) uniform sampler2D nubi_noise;
layout(r8, set = 0, binding = 1) uniform restrict writeonly image2D target;
layout(push_constant, std430) uniform P {
	vec4 sun; vec4 layer; vec4 wind; vec4 window; vec4 shift;
} u;
#define nubi_sun u.sun.xyz
#define nubi_layer u.layer
#define nubi_wind u.wind
#define nubi_window u.window
#define nubi_shift u.shift
#define NUBI_NO_MAP
//#NUBI
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	vec2 p = nubi_window.xy + (vec2(at) + 0.5) / nubi_window.w * nubi_window.z;
	// Mip of the noise whose texel is as wide as one texel of the map.
	float lod = log2(nubi_window.z / nubi_window.w / (nubi_layer.y / 512.0));
	imageStore(target, at, vec4(nubi_beer(p, lod)));
}
"""
const HALVE := """
layout(r8, set = 0, binding = 0) uniform restrict readonly image2D fine;
layout(r8, set = 0, binding = 1) uniform restrict writeonly image2D coarse;
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, imageSize(coarse)))) {
		return;
	}
	ivec2 from = at * 2;
	float sum = imageLoad(fine, from).r + imageLoad(fine, from + ivec2(1, 0)).r
		+ imageLoad(fine, from + ivec2(0, 1)).r + imageLoad(fine, from + ivec2(1, 1)).r;
	imageStore(coarse, at, vec4(sum * 0.25));
}
"""

var rd: RenderingDevice
var noise: RID
var map: RID
var repeat_sampler: RID
var clamp_sampler: RID
var _slices: Array[RID] = []
var _bake: RID
var _halve: RID
var _bake_pipe: RID
var _halve_pipe: RID


## Creates noise, map and pipelines on `device`. Call `release` when done.
func _init(device: RenderingDevice) -> void:
	rd = device
	noise = _noise_texture()
	var form := RDTextureFormat.new()
	form.format = RenderingDevice.DATA_FORMAT_R8_UNORM
	form.width = SIZE
	form.height = SIZE
	form.mipmaps = LEVELS
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	map = rd.texture_create(form, RDTextureView.new())
	for level in LEVELS:
		_slices.append(rd.texture_create_shared_from_slice(RDTextureView.new(), map, 0, level))
	repeat_sampler = _sampler(RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT)
	clamp_sampler = _sampler(RenderingDevice.SAMPLER_REPEAT_MODE_CLAMP_TO_EDGE)
	_bake = compile(rd, HEAD + BAKE.replace("//#NUBI", source("nubi.glslinc")))
	_halve = compile(rd, HEAD + HALVE)
	_bake_pipe = rd.compute_pipeline_create(_bake)
	_halve_pipe = rd.compute_pipeline_create(_halve)


## Text of a file of this folder.
static func source(file: String) -> String:
	return FileAccess.get_file_as_string("res://nubi/" + file)


## Compiles a compute shader; errors are pushed.
static func compile(device: RenderingDevice, code: String) -> RID:
	var text := RDShaderSource.new()
	text.source_compute = code
	var spirv := device.shader_compile_spirv_from_source(text)
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
	return device.shader_create_from_spirv(spirv)


## Bakes the map. `params` holds sun, layer, wind, window, shift as five Vector4.
func bake(params: Array[Vector4]) -> void:
	var push := PackedVector4Array(params).to_byte_array()
	var first: Array[RDUniform] = [
		uniform(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 0, [repeat_sampler, noise]),
		uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 1, [_slices[0]]),
	]
	_run(_bake, _bake_pipe, first, push, SIZE)
	for level in range(1, LEVELS):
		var pair: Array[RDUniform] = [
			uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 0, [_slices[level - 1]]),
			uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 1, [_slices[level]]),
		]
		_run(_halve, _halve_pipe, pair, PackedByteArray(), SIZE >> level)


## Bytes of the map with its mips.
static func bytes() -> int:
	var total := 0
	for level in LEVELS:
		total += (SIZE >> level) * (SIZE >> level)
	return total


## Frees every GPU resource.
func release() -> void:
	for rid: RID in _slices:
		rd.free_rid(rid)
	for rid: RID in [map, noise, repeat_sampler, clamp_sampler, _bake, _halve]:
		rd.free_rid(rid)


static func uniform(type: int, binding: int, ids: Array) -> RDUniform:
	var one := RDUniform.new()
	one.uniform_type = type
	one.binding = binding
	for id: RID in ids:
		one.add_id(id)
	return one


func _run(
	shader: RID, pipe: RID, uniforms: Array[RDUniform], push: PackedByteArray, side: int
) -> void:
	var group := rd.uniform_set_create(uniforms, shader, 0)
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, pipe)
	rd.compute_list_bind_uniform_set(list, group, 0)
	if not push.is_empty():
		rd.compute_list_set_push_constant(list, push, push.size())
	var groups := ceili(side / 8.0)
	rd.compute_list_dispatch(list, groups, groups, 1)
	rd.compute_list_end()
	rd.free_rid(group)


func _sampler(mode: int) -> RID:
	var state := RDSamplerState.new()
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mip_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.max_lod = 16.0
	state.repeat_u = mode
	state.repeat_v = mode
	return rd.sampler_create(state)


## Same settings as StorybookAtmosphere.make_sky: the sky's noise.
func _noise_texture() -> RID:
	var maker := FastNoiseLite.new()
	maker.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	maker.seed = 11
	maker.frequency = 4.0 / 512.0
	maker.fractal_octaves = 4
	var image := maker.get_seamless_image(512, 512, false, false, 0.5, true)
	image.convert(Image.FORMAT_RGBA8)
	image.generate_mipmaps()
	var form := RDTextureFormat.new()
	form.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM
	form.width = 512
	form.height = 512
	form.mipmaps = image.get_mipmap_count() + 1
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	return rd.texture_create(form, RDTextureView.new(), [image.get_data()])
