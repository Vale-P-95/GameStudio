## The maps of MeadowShade on the global RenderingDevice: the shape of the tufts and the sun left
## inside them, in two layers around the viewer (fine and near, coarse and far). Texels are tied to
## the world, so a map is written again only when the viewer has walked a few metres or the sun has
## turned, and nothing swims when it is.
class_name MeadowShadeMap
extends Node

const SIDE := 512
## Metres per texel of the two layers, and metres the viewer walks before each is written again.
const CELLS: Array[float] = [0.125, 0.5]
const STRIDES: Array[float] = [4.0, 8.0]
const SOURCE := "res://src/rendering/meadow_shade.glsl"
## Texels of the map of the mean light, a quarter of the others.
const EVEN_SIDE := 128
const TEXTURE := RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE

## Leaf area per cubic metre of grass (1/m).
@export var density := 1.8
## Metres between two long waves of the meadow.
@export var swell := 10.0
## Metres between two big tufts and between two small ones.
@export var wide := 3.4
@export var fine := 0.85
## Growth of the blades in the hollows and on the tops (1 = as the mesh is).
@export var low := 0.36
@export var high := 1.75
## Smallest move of the sun (degrees) that writes the light again.
@export var sun_threshold_deg := 0.3

## Layers written so far, for the measures.
var updates_done := 0

var _rd: RenderingDevice
var _setters: Array[Callable] = []
var _firsts: Array[Vector2i] = [Vector2i.MAX, Vector2i.MAX]
var _sun := Vector3.ZERO
var _land := 0.0
var _patches := {}
var _field_tex := Texture2DArrayRD.new()
var _light_tex := Texture2DArrayRD.new()
var _even_tex := Texture2DArrayRD.new()
var _shaders: Array[RID] = []
var _pipelines: Array[RID] = []
var _textures: Array[RID] = []
var _samplers: Array[RID] = []
var _sets: Array[RID] = []


## `heights` (RF) and `paint` (control map of Terrain3D, RF) have a texel per metre of a square land
## centred on the origin; `clumps` (R8) covers the same land. `patches` holds patch_noise (Image),
## patch_metres and bare_strength.
func setup(heights: Image, paint: Image, clumps: Image, patches: Dictionary) -> void:
	_land = heights.get_width()
	_patches = patches
	var images: Array[Image] = [heights, paint, clumps, patches["patch_noise"]]
	RenderingServer.call_on_render_thread(_init_rd.bind(images))


## Adds a material that reads the maps: `setter` takes the name and value of each parameter.
func register(setter: Callable) -> void:
	_setters.append(setter)
	setter.call("ms_field", _field_tex)
	setter.call("ms_light", _light_tex)
	setter.call("ms_even", _even_tex)
	setter.call("ms_span", Vector2(CELLS[0], CELLS[1]) * SIDE)


## Sends one parameter to every material that reads the maps.
func publish(key: String, value: Variant) -> void:
	for setter: Callable in _setters:
		if setter.is_valid():
			setter.call(key, value)


## Follows the viewer and the sun (`to_sun` is the direction toward it).
func follow(viewer: Vector3, to_sun: Vector3) -> void:
	var turned := _sun == Vector3.ZERO or rad_to_deg(_sun.angle_to(to_sun)) > sun_threshold_deg
	if turned:
		_sun = to_sun.normalized()
	# The far layer first: the near one reads it past its own edge.
	for layer in range(CELLS.size() - 1, -1, -1):
		var first := first_cell(Vector2(viewer.x, viewer.z), layer)
		var moved := first != _firsts[layer]
		_firsts[layer] = first
		if moved or turned:
			updates_done += 1
			RenderingServer.call_on_render_thread(_dispatch.bind(_push(layer), moved))


## World cell of the corner of the window of a layer, in steps so that it seldom changes.
static func first_cell(viewer: Vector2, layer: int) -> Vector2i:
	var stride := STRIDES[layer]
	var steps := Vector2i((viewer / stride).round())
	return steps * roundi(stride / CELLS[layer]) - Vector2i.ONE * (SIDE / 2)


func _push(layer: int) -> PackedByteArray:
	var flat := Vector2(_sun.x, _sun.z)
	var toward := flat.normalized()
	var first := _firsts[layer]
	var bytes := PackedInt32Array([first.x, first.y]).to_byte_array()
	var numbers := [
		toward.x,
		toward.y,
		_sun.y / maxf(flat.length(), 0.001),
		CELLS[layer],
		density,
		_land * 0.5,
		_patches["patch_metres"],
		_patches["bare_strength"],
		wide,
		fine,
	]
	bytes.append_array(PackedFloat32Array(numbers).to_byte_array())
	bytes.append_array(PackedInt32Array([layer]).to_byte_array())
	bytes.append_array(PackedFloat32Array([swell, low, high]).to_byte_array())
	return bytes


func _init_rd(images: Array[Image]) -> void:
	_rd = RenderingServer.get_rendering_device()
	for version: StringName in [&"shape", &"light", &"even"]:
		_shaders.append(_rd.shader_create_from_spirv(_spirv(version)))
		_pipelines.append(_rd.compute_pipeline_create(_shaders[-1]))
	var formats := [
		RenderingDevice.DATA_FORMAT_R32_SFLOAT,
		RenderingDevice.DATA_FORMAT_R32_UINT,
		RenderingDevice.DATA_FORMAT_R8_UNORM,
		RenderingDevice.DATA_FORMAT_R8_UNORM,
	]
	for i in images.size():
		var width := images[i].get_width()
		_textures.append(_texture(formats[i], width, 1, [images[i].get_data()]))
	_textures.append(_texture(RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, SIDE, 2, []))
	_textures.append(_texture(RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM, SIDE, 2, []))
	_textures.append(_texture(RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, EVEN_SIDE, 2, []))
	for i in 2:  # smooth and clamped, whole texels, smooth and wrapped
		var state := RDSamplerState.new()
		state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
		state.mag_filter = state.min_filter
		if i == 1:
			state.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
			state.repeat_v = state.repeat_u
		_samplers.append(_rd.sampler_create(state))
	_samplers.append(_rd.sampler_create(RDSamplerState.new()))
	_field_tex.texture_rd_rid = _textures[4]
	_light_tex.texture_rd_rid = _textures[5]
	_even_tex.texture_rd_rid = _textures[6]
	_make_sets()


## `shape` reads the land and writes the field; `light` reads the field and writes the light;
## `even` reads both and writes the mean.
func _make_sets() -> void:
	var image := RenderingDevice.UNIFORM_TYPE_IMAGE
	var smooth := _samplers[0]
	var wrapped := _samplers[1]
	var shape: Array[RDUniform] = [
		_uniform(0, TEXTURE, [smooth, _textures[0]]),
		_uniform(1, TEXTURE, [_samplers[2], _textures[1]]),
		_uniform(2, TEXTURE, [smooth, _textures[2]]),
		_uniform(3, TEXTURE, [wrapped, _textures[3]]),
		_uniform(4, image, [_textures[4]]),
	]
	var light: Array[RDUniform] = [
		_uniform(0, TEXTURE, [smooth, _textures[0]]),
		_uniform(1, TEXTURE, [wrapped, _textures[4]]),
		_uniform(2, image, [_textures[5]]),
	]
	_sets.append(_rd.uniform_set_create(shape, _shaders[0], 0))
	var even: Array[RDUniform] = [
		_uniform(1, TEXTURE, [wrapped, _textures[4]]),
		_uniform(2, TEXTURE, [wrapped, _textures[5]]),
		_uniform(3, image, [_textures[6]]),
	]
	_sets.append(_rd.uniform_set_create(light, _shaders[1], 0))
	_sets.append(_rd.uniform_set_create(even, _shaders[2], 0))


static func _uniform(binding: int, type: RenderingDevice.UniformType, ids: Array) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = type
	uniform.binding = binding
	for id: RID in ids:
		uniform.add_id(id)
	return uniform


## The imported shader, or the text compiled on the spot where it has not been imported yet.
func _spirv(version: StringName) -> RDShaderSPIRV:
	if ResourceLoader.exists(SOURCE):
		return (load(SOURCE) as RDShaderFile).get_spirv(version)
	var text := FileAccess.get_file_as_string(SOURCE)
	var source := RDShaderSource.new()
	source.source_compute = (text.substr(text.find("#version")).replace(
		"#VERSION_DEFINES", "#define %s" % String(version).to_upper()
	))
	return _rd.shader_compile_spirv_from_source(source)


func _texture(format: int, width: int, layers: int, data: Array) -> RID:
	var wanted := RDTextureFormat.new()
	wanted.format = format
	wanted.width = width
	wanted.height = width
	wanted.array_layers = layers
	wanted.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	if layers > 1:
		wanted.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY
		wanted.usage_bits |= RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	return _rd.texture_create(wanted, RDTextureView.new(), data)


func _dispatch(push: PackedByteArray, shape_too: bool) -> void:
	for step in range(0 if shape_too else 1, _pipelines.size()):
		var list := _rd.compute_list_begin()
		_rd.compute_list_bind_compute_pipeline(list, _pipelines[step])
		_rd.compute_list_bind_uniform_set(list, _sets[step], 0)
		_rd.compute_list_set_push_constant(list, push, push.size())
		var groups := (SIDE if step < 2 else EVEN_SIDE) / 8
		_rd.compute_list_dispatch(list, groups, groups, 1)
		_rd.compute_list_end()


func _exit_tree() -> void:
	publish("ms_span", Vector2.ZERO)
	publish("ms_field", null)
	publish("ms_light", null)
	publish("ms_even", null)
	_setters.clear()
	RenderingServer.call_on_render_thread(_free_rd)


func _free_rd() -> void:
	_field_tex.texture_rd_rid = RID()
	_light_tex.texture_rd_rid = RID()
	_even_tex.texture_rd_rid = RID()
	for rid: RID in _sets + _textures + _samplers + _pipelines + _shaders:
		if rid.is_valid() and (not rid in _sets or _rd.uniform_set_is_valid(rid)):
			_rd.free_rid(rid)
