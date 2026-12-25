## What fills the air of a land for AirVolume: the haze that thins with height and the low mist
## lying on the real ground, read from AirGround. It fills the `AirInputs` of the volume from the
## outside, since that script is known only at run time.
##
## With a `flow` (land_flow.gd) the fog of HeavyAir replaces the still mist: set it before `fill`.
extends RefCounted

const Ground := preload("ground_top.gd")
const Flow := preload("land_flow.gd")
const FLOW_CODE := "flusso/aria_pesante.glslinc"
const FLOATS := 28
const EMPTY_SUN := "float sun_through(vec3 p) { return 1.0; }\n"
const EMPTY_LOCAL := "vec4 local_air(vec3 p) { return vec4(0.0); }\n"

var flow: Flow

var _ground: Ground
var _values := PackedFloat32Array()
var _rd: RenderingDevice
var _buffer: RID
var _sampler: RID
var _inputs: WeakRef
var _uniforms: Array[RDUniform] = []


func _init(ground: Ground) -> void:
	_ground = ground
	_values.resize(FLOATS)


## Fills an `AirInputs` (volume/air_inputs.gd) with our three blocks of GLSL.
func fill(inputs: RefCounted) -> void:
	var here := (get_script() as Script).resource_path.get_base_dir()
	var code := FileAccess.get_file_as_string(here.path_join("land_fill.glslinc"))
	if flow != null:
		var fog := here.get_base_dir().path_join(FLOW_CODE)
		code = "#define LAND_FLOW\n" + code.replace("//FLOW", FileAccess.get_file_as_string(fog))
	inputs.set("heavy", code)
	inputs.set("sun", EMPTY_SUN)
	inputs.set("local", EMPTY_LOCAL)
	inputs.set("update", _update)
	# A callable does not keep its object alive: who fills has to hold on to this one.
	_inputs = weakref(inputs)


## Takes the state of the air from `AirSettings.read`.
func take(air: Dictionary) -> void:
	var mist: Dictionary = air["mist"]
	var window := _ground.window(false)
	var amount := 0.0 if flow != null else float(mist["amount"])
	var wind: Vector2 = air["wind"]
	var numbers: Array[float] = [window.x, window.y, window.z, 0.0]
	numbers.append_array([air["sigma"], air["height"], air["floor_y"], 0.0])
	numbers.append_array([float(mist["sigma"]) * amount, mist["depth"], mist["over_water"], 0.0])
	for i in numbers.size():
		_values[i] = numbers[i]
	_values[20] = wind.x
	_values[21] = wind.y


func _update(rd: RenderingDevice) -> void:
	if _rd == null:
		_create(rd)
	# The window moves between two readings of the settings: always the one of this frame.
	var window := _ground.window(false)
	_values[0] = window.x
	_values[1] = window.y
	if flow != null:
		_take_flow()
	var bytes := _values.to_byte_array()
	rd.buffer_update(_buffer, 0, bytes.size(), bytes)


func _create(rd: RenderingDevice) -> void:
	_rd = rd
	_buffer = rd.storage_buffer_create(FLOATS * 4)
	var state := RDSamplerState.new()
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_sampler = rd.sampler_create(state)
	var uniforms: Array[RDUniform] = []
	for texture: Texture2D in [_ground.near_heights, _ground.near_marks]:
		uniforms.append(_picture(uniforms.size(), _sampler, _ground.device_texture(texture)))
	var numbers := RDUniform.new()
	numbers.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	numbers.binding = uniforms.size()
	numbers.add_id(_buffer)
	uniforms.append(numbers)
	_uniforms = uniforms
	_give(uniforms)


## The maps of the flow change place at every step of its wake: they are handed over each time.
func _take_flow() -> void:
	var maps: Dictionary = flow.air.call("windows")
	for i in 2:
		var window: Vector4 = maps[["near", "far"][i]]
		for axis in 4:
			_values[12 + i * 4 + axis] = window[axis]
	_values[22] = Time.get_ticks_msec() * 0.001
	var uniforms := _uniforms.duplicate()
	for name: String in ["near_map", "far_map", "near_ground", "far_ground", "noise_map"]:
		uniforms.append(_picture(uniforms.size(), flow.sampler, flow.air.get(name)))
	uniforms.append(_picture(uniforms.size(), flow.sampler, flow.air.call("wake_map")))
	_give(uniforms)
	var wake: Vector4 = maps["wake"]
	_values[24] = wake.x
	_values[25] = wake.y
	_values[26] = wake.z


func _give(uniforms: Array[RDUniform]) -> void:
	var inputs: RefCounted = _inputs.get_ref()
	if inputs != null:
		inputs.set("uniforms", uniforms)


static func _picture(binding: int, sampler: RID, texture: RID) -> RDUniform:
	var uniform := RDUniform.new()
	uniform.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	uniform.binding = binding
	uniform.add_id(sampler)
	uniform.add_id(texture)
	return uniform


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		_rd.free_rid(_buffer)
		_rd.free_rid(_sampler)
