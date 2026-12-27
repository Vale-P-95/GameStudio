class_name HorizonShadowMap
extends Node
## Shadows of the sun from a height field, on the global RenderingDevice.
##
## The field (ground, solids, crowns with their base) is built once; the shadow map is computed
## again only when the sun moves by [member sun_threshold_deg], a strip at a time, and fades from
## the old map to the new one so that no jump is seen. Shaders read it through global values (see
## horizon_shadow.gdshaderinc). See HorizonShadows.

const LAYERS := 3
## Textures and vectors of horizon_shadow.gdshaderinc.
const TEXTURES: Dictionary[StringName, int] = {
	&"hs_field": RenderingServer.GLOBAL_VAR_TYPE_SAMPLER2D,
	&"hs_maps": RenderingServer.GLOBAL_VAR_TYPE_SAMPLER2DARRAY,
	&"hs_crown_far": RenderingServer.GLOBAL_VAR_TYPE_SAMPLER2DARRAY,
}
const VECTORS: Array[StringName] = [&"hs_sun_new", &"hs_sun_old", &"hs_state", &"hs_look"]
## RenderingDevice.TEXTURE_SLICE_2D: the engine takes it, but scripts do not see the name.
const SLICE_2D := 0

static var _declared := false

## Cells on the side of the field and of the map (a power of two).
@export var size: int = 1024
## Metres per cell.
@export var cell: float = 1.0
## How much the march step grows with distance (0 = one cell always, dearer).
@export var growth: float = 0.025
## Seconds an update of the map is spread over, and seconds of the fade that follows.
@export var update_seconds := 0.6
@export var blend_seconds := 0.6
## Smallest move of the sun (degrees) that starts an update.
@export var sun_threshold_deg: float = 0.5
## Half the width of the sun as seen from the ground (radians). The true one is 0.0047: a little
## more makes the soft tips of the long shadows readable in the painted light.
@export var sun_radius := 0.007
## Half the penumbra of a crown, per metre of distance.
@export var crown_softness := 0.012
## How dark the shadow of a crown is.
@export var crown_density := 0.96
## Metres from the eye over which the map takes over from Godot's own shadow.
@export var takeover := Vector2(40.0, 51.0)

## Complete updates done, for the measures.
var updates_done := 0

var _rd: RenderingDevice
var _ready_to_march := false
var _pipeline: RID
var _sets: Array[RID] = []
## Everything to free, in an order the device accepts.
var _owned: Array[RID] = []
var _field_tex := Texture2DRD.new()
var _maps_tex := Texture2DArrayRD.new()
var _far_tex := Texture2DArrayRD.new()
var _max_height := 0.0
var _shown := false
var _front := -1
var _prev := -1
var _work := -1
var _row := 0
var _blend := 1.0
var _suns: Array[Vector3] = [Vector3.UP, Vector3.UP, Vector3.UP]
var _wanted := Vector3.UP


## Makes the global values, once. Must run before any shader that includes the reading code; with
## `hs_state` at zero they all read full light.
static func declare() -> void:
	if _declared:
		return
	_declared = true
	for texture in TEXTURES:
		RenderingServer.global_shader_parameter_add(texture, TEXTURES[texture], RID())
	for vector in VECTORS:
		RenderingServer.global_shader_parameter_add(
			vector, RenderingServer.GLOBAL_VAR_TYPE_VEC4, Vector4.ZERO
		)


## Loads the field: `levels` are its mips in RGBA half floats (HorizonField.packed).
func setup(levels: Array[PackedByteArray], max_height: float) -> void:
	declare()
	_max_height = max_height
	var data := PackedByteArray()
	for level in levels:
		data.append_array(level)
	RenderingServer.call_on_render_thread(_build.bind(data, levels.size()))


## The direction toward the sun to follow.
func set_sun(to_sun: Vector3) -> void:
	_wanted = to_sun.normalized()


## True when there is a map to show.
func has_map() -> bool:
	return _front >= 0


## Lets the shaders read the map, or gives them full light again.
func show_map(on: bool) -> void:
	_shown = on and has_map()
	_publish()


## True when the map shown is that of the sun asked for and the fade is over.
func is_settled() -> bool:
	return _shown and _work < 0 and _blend >= 1.0 and not _moved(_suns[_front])


## Rows to compute in a frame of `delta` seconds: whole groups of eight.
func rows_in(delta: float) -> int:
	return clampi(ceili(size * delta / maxf(update_seconds, 0.001) / 8.0) * 8, 8, size)


## The flat direction toward the sun and the tangents of the elevation of its centre, its upper
## and its lower edge.
static func edges_of(to_sun: Vector3, radius: float) -> PackedFloat32Array:
	var flat := Vector2(to_sun.x, to_sun.z)
	var way := flat.normalized() if flat.length() > 0.0001 else Vector2.RIGHT
	var height := clampf(atan2(to_sun.y, flat.length()), 0.0, 1.5)
	return PackedFloat32Array(
		[way.x, way.y, tan(height), tan(height + radius), tan(maxf(height - radius, 0.0))]
	)


func _moved(from: Vector3) -> bool:
	return rad_to_deg(from.angle_to(_wanted)) > sun_threshold_deg


func _process(delta: float) -> void:
	if not _ready_to_march:
		return
	if _blend < 1.0:
		_blend = minf(1.0, _blend + delta / maxf(blend_seconds, 0.001))
		_publish()
	if _work < 0 and (_front < 0 or _moved(_suns[_front])):
		# A ring of three: the new map goes where neither the shown nor the leaving one is.
		_work = (_front + 1) % LAYERS
		_row = 0
		_suns[_work] = _wanted
	if _work < 0:
		return
	if _row < size:
		var rows := mini(rows_in(delta), size - _row)
		RenderingServer.call_on_render_thread(_dispatch.bind(_work, _row, rows, _suns[_work]))
		_row += rows
	# A map ready early waits for the fade before it: only two are ever read together.
	elif _blend >= 1.0:
		_prev = _front if _front >= 0 else _work
		_blend = 0.0 if _front >= 0 and _shown else 1.0
		_front = _work
		_work = -1
		updates_done += 1
		_publish()


func _publish() -> void:
	var state := Vector4(0.0, size * cell, _blend, 0.0)
	if _shown:
		state.x = 1.0
		_tell(&"hs_sun_new", _sun_value(_front))
		_tell(&"hs_sun_old", _sun_value(_prev))
		_tell(&"hs_look", Vector4(takeover.x, takeover.y, crown_density, crown_softness))
	_tell(&"hs_state", state)


func _tell(value_name: StringName, value: Variant) -> void:
	RenderingServer.global_shader_parameter_set(value_name, value)


func _sun_value(layer: int) -> Vector4:
	var edges := edges_of(_suns[layer], sun_radius)
	return Vector4(edges[0], edges[1], edges[2], layer)


func _build(data: PackedByteArray, mips: int) -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	var file: RDShaderFile = load("res://src/rendering/horizon_shadow.glsl")
	var shader := _rd.shader_create_from_spirv(file.get_spirv())
	if not shader.is_valid():
		return
	_pipeline = _rd.compute_pipeline_create(shader)
	var read := RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	var write := read | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	var half := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	var field := _texture(half, mips, 1, [data], read)
	var maps := _texture(half, 1, LAYERS, [], write)
	var far := _texture(RenderingDevice.DATA_FORMAT_R16_SFLOAT, 1, LAYERS, [], write)
	var samplers: Array[RID] = []
	for filter: int in [
		RenderingDevice.SAMPLER_FILTER_LINEAR, RenderingDevice.SAMPLER_FILTER_NEAREST
	]:
		var state := RDSamplerState.new()
		state.min_filter = filter
		state.mag_filter = filter
		state.mip_filter = RenderingDevice.SAMPLER_FILTER_NEAREST
		state.max_lod = mips
		samplers.append(_rd.sampler_create(state))
	var slices: Array[RID] = []
	for layer in LAYERS:
		var into: Array[RID] = []
		for whole: RID in [maps, far]:
			into.append(
				_rd.texture_create_shared_from_slice(
					RDTextureView.new(), whole, layer, 0, 1, SLICE_2D
				)
			)
		slices.append_array(into)
		var uniforms: Array[RDUniform] = []
		for i in 2:
			var sampled := RDUniform.new()
			sampled.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
			sampled.binding = i
			sampled.add_id(samplers[i])
			sampled.add_id(field)
			uniforms.append(sampled)
			var written := RDUniform.new()
			written.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
			written.binding = 2 + i
			written.add_id(into[i])
			uniforms.append(written)
		_sets.append(_rd.uniform_set_create(uniforms, shader, 0))
	_owned.append_array(_sets + slices + [maps, far, field] + samplers + [_pipeline, shader])
	_field_tex.texture_rd_rid = field
	_maps_tex.texture_rd_rid = maps
	_far_tex.texture_rd_rid = far
	_tell(&"hs_field", _field_tex.get_rid())
	_tell(&"hs_maps", _maps_tex.get_rid())
	_tell(&"hs_crown_far", _far_tex.get_rid())
	_ready_to_march = true


func _texture(format: int, mips: int, layers: int, data: Array, usage: int) -> RID:
	var f := RDTextureFormat.new()
	f.format = format
	f.width = size
	f.height = size
	f.mipmaps = mips
	f.usage_bits = usage
	if layers > 1:
		f.texture_type = RenderingDevice.TEXTURE_TYPE_2D_ARRAY
		f.array_layers = layers
	return _rd.texture_create(f, RDTextureView.new(), data)


func _dispatch(target: int, row: int, rows: int, sun: Vector3) -> void:
	if not _ready_to_march:
		return
	var numbers := edges_of(sun, sun_radius)
	numbers.append_array([cell, growth, _max_height, crown_softness])
	var push := numbers.to_byte_array()
	push.append_array(PackedInt32Array([row, size, 0]).to_byte_array())
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipeline)
	_rd.compute_list_bind_uniform_set(list, _sets[target], 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(size / 8.0), ceili(rows / 8.0), 1)
	_rd.compute_list_end()


func _exit_tree() -> void:
	_shown = false
	_front = -1
	_work = -1
	_blend = 1.0
	if not _declared or _owned.is_empty():
		return
	_publish()
	for texture in TEXTURES:
		_tell(texture, RID())
	_field_tex.texture_rd_rid = RID()
	_maps_tex.texture_rd_rid = RID()
	_far_tex.texture_rd_rid = RID()
	_ready_to_march = false
	# The list goes with the call: this node may be gone when the render thread runs it.
	RenderingServer.call_on_render_thread(_free_all.bind(_rd, _owned))
	_owned = []
	_sets = []


static func _free_all(rd: RenderingDevice, owned: Array[RID]) -> void:
	for rid in owned:
		if rid.is_valid():
			rd.free_rid(rid)
