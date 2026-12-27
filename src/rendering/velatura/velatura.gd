## Velatura: a small network of our own guesses, from the depth of the picture alone, how much of
## the sky each point sees, as if the whole land had been measured around it. The result takes the
## place of the engine's ambient occlusion, so every material of the game listens to it.
##
## Usage: `Velatura.apply(world_environment, Velatura.new())`, and null to take it off. Off by
## default. Forward+ only, one view, perspective cameras. Not together with SkyShade: both write
## in the same place.
class_name Velatura
extends CompositorEffect

const CODE := preload("res://src/rendering/velatura/velatura.glsl")
const NET := "res://src/rendering/velatura/velatura_net.json"
const WEIGHTS := "res://src/rendering/velatura/velatura_weights.bin"
const SCOPE := &"velatura"
## Where the engine looks for its own effects when it draws the colours (ss_effects.h, 4.7).
const ENGINE_SHADE := &"rb_ssao"
const ENGINE_BOUNCE := &"rb_ssil"
const FINAL := &"final"
## Points of the picture on each side of a cell of the network.
const CELL := 8
const SEEN_LAYERS := 7
## Bytes of the constants of a frame, in the order of the shader.
const FRAME_BYTES := 192

## What is missing to 1 is the light that comes back from walls and ground where no sky is seen.
## Above 0.6 the grade of the land turns the inside of a barn black at noon and at night.
@export_range(0.0, 1.0, 0.05) var strength := 0.6
## Without the network the light baked for the land is used as it is: cheaper, and softer.
@export var with_network := true
## Above 1 deepens the creases and leaves the open places alone.
@export_range(0.5, 4.0, 0.1) var power := 1.0
## Share of the darkness that falls on the sun and the lamps too, as a painter would.
@export_range(0.0, 1.0, 0.05) var on_lights := 0.2
## Hue of the light of the sky; its strength comes from the environment.
@export var sky_hue := Color(0.53, 0.6, 0.79)
## How much of the ambient light of the land gives way to that hue. At 0 each hour keeps its own
## colours, and a picture as large as the screen is saved.
@export_range(0.0, 1.0, 0.05) var sky_share := 0.0
@export_range(0.2, 1.5, 0.05) var sky_fill := 0.9
## How open the land is where nothing was baked.
@export_range(0.0, 1.0, 0.05) var open_beyond := 0.85

## The baked light: a point every metre, four numbers each. The corner is its first point (m).
var _baked_points := Vector3i.ONE
var _baked_corner := Vector3.ZERO

var _node: WorldEnvironment
var _environment: Environment
var _tail: Tail
var _lit := false
var _passes: Array = []
var _rd: RenderingDevice
var _shaders: Dictionary[StringName, RID] = {}
var _pipelines: Dictionary[StringName, RID] = {}
var _sampler: RID
var _weights: RID
var _frame: RID
var _smooth: RID
var _baked: RID


## The end of the frame: puts the switches of the engine back.
class Tail:
	extends CompositorEffect
	var head: WeakRef

	func _init(of: Velatura) -> void:
		head = weakref(of)
		effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT

	func _render_callback(_type: int, _data: RenderData) -> void:
		var owner := head.get_ref() as Velatura
		if owner != null and owner._lit:
			owner._lit = false
			owner._switch(false)


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_PRE_OPAQUE
	_passes = (JSON.parse_string(FileAccess.get_file_as_string(NET)) as Dictionary)["passes"]
	RenderingServer.call_on_render_thread(_build.bind(FileAccess.get_file_as_bytes(WEIGHTS)))
	bake(
		Vector3.ZERO, Vector3i.ONE, PackedFloat32Array([open_beyond, 0.0, 0.0, 0.0]).to_byte_array()
	)


## Hands over the light baked for a piece of land: `points` on each side (x, y, z), one every metre
## from `corner`, four 32 bit numbers each (the share of open sky, how it leans along x, y, z).
func bake(corner: Vector3, points: Vector3i, light: PackedByteArray) -> void:
	assert(light.size() == points.x * points.y * points.z * 16)
	_baked_corner = corner
	_baked_points = points
	RenderingServer.call_on_render_thread(_keep.bind(points, light))


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		# The pipelines go away with their shaders.
		for rid: RID in _shaders.values() + [_sampler, _smooth, _weights, _frame, _baked]:
			if rid.is_valid():
				_rd.free_rid(rid)


## Puts the effect on the compositor of `node`, or takes it off with null.
static func apply(node: WorldEnvironment, effect: Velatura) -> void:
	var compositor := node.compositor
	if compositor == null:
		compositor = Compositor.new()
		node.compositor = compositor
	var others := compositor.compositor_effects.filter(
		func(one: CompositorEffect) -> bool: return not (one is Velatura or one is Tail)
	)
	if effect != null:
		effect._node = node
		effect._environment = node.environment
		others.append_array([effect, Tail.new(effect)])
	compositor.compositor_effects = others


func _build(weights: PackedByteArray) -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	var names: Array = [&"read", &"read_points", &"know", &"lay", &"lay_points"]
	for step: Dictionary in _passes:
		names.append(StringName(step["name"]))
	for name: StringName in names:
		_shaders[name] = _rd.shader_create_from_spirv(CODE.get_spirv(name))
		_pipelines[name] = _rd.compute_pipeline_create(_shaders[name])
	_sampler = _rd.sampler_create(RDSamplerState.new())
	_weights = _rd.storage_buffer_create(weights.size(), weights)
	_frame = _rd.uniform_buffer_create(FRAME_BYTES)
	var smooth := RDSamplerState.new()
	smooth.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	smooth.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_smooth = _rd.sampler_create(smooth)


func _keep(points: Vector3i, light: PackedByteArray) -> void:
	if _rd == null:
		return
	if _baked.is_valid():
		_rd.free_rid(_baked)
	var form := RDTextureFormat.new()
	form.texture_type = RenderingDevice.TEXTURE_TYPE_3D
	form.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	form.width = points.x
	form.height = points.y
	form.depth = points.z
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	)
	# The card blends half floats everywhere, whole ones not on every card.
	var half := Image.create_from_data(
		points.x, points.y * points.z, false, Image.FORMAT_RGBAF, light
	)
	half.convert(Image.FORMAT_RGBAH)
	_baked = _rd.texture_create(form, RDTextureView.new(), [half.get_data()])


func _render_callback(_type: int, data: RenderData) -> void:
	var buffers := data.get_render_scene_buffers() as RenderSceneBuffersRD
	if _rd == null or buffers == null or not is_outdoors():
		return
	var whole := buffers.get_internal_size()
	var grid := (whole + Vector2i.ONE * (CELL - 1)) / CELL
	var sizes := _make(buffers, whole, grid)
	var scene := data.get_render_scene_data()
	var constants := frame_constants(
		scene.get_cam_projection().inverse(), scene.get_cam_transform(), whole
	)
	_rd.buffer_update(_frame, 0, FRAME_BYTES, constants)
	var points := buffers.get_msaa_3d() != RenderingServer.VIEWPORT_MSAA_DISABLED
	var depth := buffers.get_depth_layer(0, points)
	var seen := buffers.get_texture(SCOPE, &"x")
	_run(&"read_points" if points else &"read", grid, {0: depth}, {1: seen})
	var known := buffers.get_texture(SCOPE, &"known")
	_run(&"know", grid, {0: seen, 1: _baked}, {2: known})
	for step: Dictionary in _passes if with_network else []:
		var read := {0: buffers.get_texture(SCOPE, step["input"])}
		if step["skip"] != "":
			read[1] = buffers.get_texture(SCOPE, step["skip"])
		var to := buffers.get_texture(SCOPE, step["name"])
		_run(StringName(step["name"]), sizes[step["name"]], read, {2: to}, true)
	_run(
		&"lay_points" if points else &"lay",
		whole,
		{0: depth, 1: buffers.get_texture(SCOPE, &"out") if with_network else known, 2: seen},
		{3: buffers.get_texture(ENGINE_SHADE, FINAL), 4: buffers.get_texture(ENGINE_BOUNCE, FINAL)}
	)
	# From here to the end of the frame the engine believes these are its own.
	_switch(true)
	_lit = true


func _switch(on: bool) -> void:
	RenderingServer.environment_set_ssao(
		_environment.get_rid(), on, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, on_lights, 1.0
	)
	# The server hides this one from scripts: the resource passes it on at once.
	_environment.ssil_enabled = on and sky_share > 0.0


## Rooms put their own environment on the same node, with their own light and occlusion: there the
## effect steps aside.
func is_outdoors() -> bool:
	return _environment != null and is_instance_valid(_node) and _node.environment == _environment


## The light of the sky for the shader: as strong as `ambient` (linear), of our hue, with the share
## it takes in the alpha.
func sky_light(ambient: Color) -> Color:
	var hue := sky_hue.srgb_to_linear()
	var level := ambient.get_luminance() / maxf(hue.get_luminance(), 0.001) * sky_fill
	return Color(hue.r * level, hue.g * level, hue.b * level, sky_share).clamp()


## The constants of a frame for the shader, in its order.
func frame_constants(unproject: Projection, eye: Transform3D, whole: Vector2i) -> PackedByteArray:
	var land := Projection(eye)
	var lens := absf(1.0 / unproject[1][1])
	var values := PackedFloat32Array()
	for matrix: Projection in [unproject, land]:
		for column in 4:
			for row in 4:
				values.append(matrix[column][row])
	for axis in 3:
		values.append(_baked_corner[axis])
	values.append(open_beyond)
	for axis in 3:
		values.append(_baked_points[axis])
	values.append_array([lens, 0.0, 0.0, strength, power])
	var ambient := Color.BLACK
	if _environment != null:
		ambient = (
			_environment.ambient_light_color.srgb_to_linear() * _environment.ambient_light_energy
		)
	var sky := sky_light(ambient)
	values.append_array([sky.r, sky.g, sky.b, sky.a])
	var bytes := values.to_byte_array()
	bytes.encode_s32(160, whole.x)
	bytes.encode_s32(164, whole.y)
	return bytes


func _run(
	name: StringName, size: Vector2i, read: Dictionary, write: Dictionary, weighted := false
) -> void:
	var uniforms: Array[RDUniform] = []
	for binding: int in read:
		var uniform := RDUniform.new()
		uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
		uniform.binding = binding
		uniform.add_id(_smooth if read[binding] == _baked else _sampler)
		uniform.add_id(read[binding])
		uniforms.append(uniform)
	for binding: int in write:
		var uniform := RDUniform.new()
		uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
		uniform.binding = binding
		uniform.add_id(write[binding])
		uniforms.append(uniform)
	if weighted:
		var uniform := RDUniform.new()
		uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
		uniform.binding = 3
		uniform.add_id(_weights)
		uniforms.append(uniform)
	var frame := RDUniform.new()
	frame.uniform_type = RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER
	frame.binding = 5
	frame.add_id(_frame)
	uniforms.append(frame)
	var push := PackedInt32Array([size.x, size.y, 0, 0]).to_byte_array()
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipelines[name])
	_rd.compute_list_bind_uniform_set(
		list, UniformSetCacheRD.get_cache(_shaders[name], 0, uniforms), 0
	)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	_rd.compute_list_end()


## Makes what is missing and returns the size of the picture of each step.
func _make(buffers: RenderSceneBuffersRD, whole: Vector2i, grid: Vector2i) -> Dictionary:
	var half_float := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	var sizes := {"x": grid, "known": grid}
	_texture(buffers, SCOPE, &"x", half_float, grid, SEEN_LAYERS)
	_texture(buffers, SCOPE, &"known", half_float, grid, 2)
	for step: Dictionary in _passes:
		var size: Vector2i = sizes[step["input"]]
		if step["up"]:
			size = sizes[step["skip"]]
		elif int(step["stride"]) == 2:
			size = (size + Vector2i.ONE) / 2
		sizes[step["name"]] = size
		# With one layer the card would make a plain picture, not a stack.
		_texture(
			buffers, SCOPE, StringName(step["name"]), half_float, size, maxi(int(step["layers"]), 2)
		)
	_texture(buffers, ENGINE_SHADE, FINAL, RenderingDevice.DATA_FORMAT_R8_UNORM, whole, 1)
	# What falls out of a picture is not written: where it is not used, one point is enough.
	var glow := whole if sky_share > 0.0 else Vector2i.ONE
	if (
		buffers.has_texture(ENGINE_BOUNCE, FINAL)
		and buffers.get_texture_slice_size(ENGINE_BOUNCE, FINAL, 0) != glow
	):
		buffers.clear_context(ENGINE_BOUNCE)
	_texture(buffers, ENGINE_BOUNCE, FINAL, half_float, glow, 1)
	return sizes


func _texture(
	buffers: RenderSceneBuffersRD,
	scope: StringName,
	name: StringName,
	form: RenderingDevice.DataFormat,
	size: Vector2i,
	layers: int
) -> void:
	if buffers.has_texture(scope, name):
		return
	var usage := (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
	)
	buffers.create_texture(
		scope, name, form, usage, RenderingDevice.TEXTURE_SAMPLES_1, size, layers, 1, true, false
	)
