## PROTOTYPE - NOT FOR PRODUCTION
## Our own stand-ins for the other prototypes: valley mist with noise in the wind, no clouds,
## dust in the room of the test house.
extends "air_inputs.gd"

const NOISE := 64

## Valley mist: density (1/m), level under which it is full (m), height it fades over (m),
## contrast of the wisps.
var mist := Vector4(0.020, 4.0, 6.0, 2.8)
## Thin haze everywhere: density (1/m), scale height (m).
var haze := Vector2(0.0022, 60.0)
## Wind (m/s).
var wind := Vector3(1.4, 0.0, 0.6)
## Dusty room; an empty box means none.
var room := AABB()
## Dust tint and density (1/m).
var dust := Color(1.0, 0.93, 0.82, 0.055)
## Seconds of wind passed; advance it from the game.
var seconds := 0.0

var _rd: RenderingDevice
var _noise: RID
var _sampler: RID
var _buffer: RID


func _init() -> void:
	var here := (get_script() as Script).resource_path.get_base_dir()
	heavy = FileAccess.get_file_as_string(here + "/fallback_heavy.glslinc")
	sun = FileAccess.get_file_as_string(here + "/fallback_sun.glslinc")
	local = FileAccess.get_file_as_string(here + "/fallback_local.glslinc")
	update = _update


func _update(rd: RenderingDevice) -> void:
	if _rd == null:
		_create(rd)
	var gone := wind * seconds
	var data := PackedFloat32Array([gone.x, gone.y, gone.z, 0.0])
	data.append_array([mist.x, mist.y, mist.z, mist.w, haze.x, haze.y, 0.0, 0.0])
	var lo := room.position
	var hi := room.end
	data.append_array([lo.x, lo.y, lo.z, 0.0, hi.x, hi.y, hi.z, 0.0, dust.r, dust.g, dust.b, dust.a])
	var bytes := data.to_byte_array()
	rd.buffer_update(_buffer, 0, bytes.size(), bytes)


func _create(rd: RenderingDevice) -> void:
	_rd = rd
	var form := RDTextureFormat.new()
	form.texture_type = RenderingDevice.TEXTURE_TYPE_3D
	form.format = RenderingDevice.DATA_FORMAT_R8_UNORM
	form.width = NOISE
	form.height = NOISE
	form.depth = NOISE
	form.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var texels := PackedByteArray()
	texels.resize(NOISE * NOISE * NOISE)
	for i in texels.size():
		texels[i] = rng.randi() & 255
	_noise = rd.texture_create(form, RDTextureView.new(), [texels])
	var state := RDSamplerState.new()
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_w = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	_sampler = rd.sampler_create(state)
	_buffer = rd.storage_buffer_create(96)
	var tex := RDUniform.new()
	tex.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	tex.binding = 0
	tex.add_id(_sampler)
	tex.add_id(_noise)
	var params := RDUniform.new()
	params.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	params.binding = 1
	params.add_id(_buffer)
	uniforms = [tex, params]


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		for rid: RID in [_buffer, _sampler, _noise]:
			_rd.free_rid(rid)
