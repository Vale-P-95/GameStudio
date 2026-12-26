# PROTOTYPE - NOT FOR PRODUCTION
## The clouds of the painted sky as one map of the sun they let through, baked now and then and
## carried by the wind in between. The formula is `nubi_beer` of nubi/nubi.glslinc.
extends RefCounted

const Kit := preload("gpu_kit.gd")
const Settings := preload("living_air_settings.gd")
const SIZE := 1024
const LEVELS := 11
const NOISE_SIDE := 512
## Speed of the clouds in the sky's shader: repeats per second (NUBI_SPEED).
const SPEED := 0.0063
## Seconds before the drawing of the clouds is made again: between two they only slide.
const EVERY := 0.5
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

## R8, sun let through on the layer of the clouds, with mips.
var map: RID
var noise: RID
## (origin x, z, side in m, texels) and metres the clouds moved since the bake.
var window := Vector4(0, 0, 1, 1)
var shift := Vector2.ZERO
var bakes := 0

var _kit: Kit
var _repeat: RID
var _slices: Array[RID] = []
var _shaders: Array[RID] = []
var _pipes: Array[RID] = []
var _key: Array = []
var _baked_at := -INF


func _init(kit: Kit) -> void:
	_kit = kit
	_repeat = kit.sampler(true, true)
	noise = _make_noise()
	var form := RDTextureFormat.new()
	form.format = RenderingDevice.DATA_FORMAT_R8_UNORM
	form.width = SIZE
	form.height = SIZE
	form.mipmaps = LEVELS
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	)
	map = kit.keep(kit.rd.texture_create(form, RDTextureView.new()))
	for level in LEVELS:
		var slice := kit.rd.texture_create_shared_from_slice(RDTextureView.new(), map, 0, level)
		_slices.append(kit.keep(slice))
	for body: String in [BAKE.replace("//#NUBI", kit.text("../nubi/nubi.glslinc")), HALVE]:
		var shader := kit.shader(body)
		_shaders.append(shader)
		_pipes.append(kit.rd.compute_pipeline_create(shader))


## Brings the map up to `s.time` around `eye`; bakes it again only when it is time to.
func follow(s: Settings, to_sun: Vector3, eye: Vector3) -> void:
	var way := s.wind.normalized()
	var texel := s.cloud_window / SIZE
	var centre := Vector2(eye.x, eye.z)
	centre += Vector2(to_sun.x, to_sun.z) * (s.cloud_height - eye.y) / maxf(to_sun.y, 0.1)
	var middle := Vector2(window.x, window.y) + Vector2.ONE * window.z * 0.5
	var key := [s.cloud_height, s.cloud_tile, s.cloud_coverage, s.cloud_depth, s.cloud_window]
	var late := absf(s.time - _baked_at)
	shift = way * (SPEED * s.cloud_tile * (s.time - _baked_at)) if late <= EVERY else Vector2.ZERO
	if key == _key and late <= EVERY and middle.distance_to(centre) < s.cloud_window * 0.05:
		return
	_key = key
	_baked_at = s.time
	shift = Vector2.ZERO
	bakes += 1
	var from := ((centre - Vector2.ONE * s.cloud_window * 0.5) / texel).floor() * texel
	window = Vector4(from.x, from.y, s.cloud_window, SIZE)
	var push := PackedVector4Array(
		[
			Vector4(to_sun.x, to_sun.y, to_sun.z, 0.0),
			Vector4(s.cloud_height, s.cloud_tile, s.cloud_coverage, s.cloud_depth),
			Vector4(way.x, way.y, s.time, s.cloud_penumbra),
			window,
			Vector4(0.0, 0.0, s.cloud_place.x, s.cloud_place.y),
		]
	)
	var first: Array[RDUniform] = [
		Kit.sampled(0, _repeat, noise),
		Kit.image(1, _slices[0]),
	]
	_kit.run(_shaders[0], _pipes[0], first, Vector2i(SIZE, SIZE), push.to_byte_array())
	for level in range(1, LEVELS):
		var pair: Array[RDUniform] = [
			Kit.image(0, _slices[level - 1]),
			Kit.image(1, _slices[level]),
		]
		_kit.run(_shaders[1], _pipes[1], pair, Vector2i.ONE * (SIZE >> level))


## Bytes of the map with its mips and of the noise with its own.
static func bytes() -> int:
	return SIZE * SIZE * 4 / 3 + NOISE_SIDE * NOISE_SIDE * 4 / 3


## Same settings as StorybookAtmosphere.make_sky.
func _make_noise() -> RID:
	var maker := FastNoiseLite.new()
	maker.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	maker.seed = 11
	maker.frequency = 4.0 / NOISE_SIDE
	maker.fractal_octaves = 4
	var picture := maker.get_seamless_image(NOISE_SIDE, NOISE_SIDE, false, false, 0.5, true)
	picture.convert(Image.FORMAT_R8)
	picture.generate_mipmaps()
	var form := RDTextureFormat.new()
	form.format = RenderingDevice.DATA_FORMAT_R8_UNORM
	form.width = NOISE_SIDE
	form.height = NOISE_SIDE
	form.mipmaps = picture.get_mipmap_count() + 1
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	return _kit.keep(_kit.rd.texture_create(form, RDTextureView.new(), [picture.get_data()]))
