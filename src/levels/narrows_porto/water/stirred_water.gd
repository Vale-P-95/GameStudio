## The waves that Wren, the boat and what floats make in the water near who plays, worked out on the
## graphics card (stirred_water.glsl) and handed to the sea shader as one small picture. It follows
## who plays by whole cells; where nothing has moved for a while it stops.
class_name StirredWater
extends Node

const SHADER := "res://src/levels/narrows_porto/water/stirred_water.glsl"
## Cells on a side of the square, and their side (m): 20 metres in all.
const SIDE := 256
const CELL := 0.08
const MOST := 16
## Passes that share the push of a wave with what is around it: the more, the more the long waves
## outrun the short ones.
const SOLVES := 7
## Seconds without anything moving before it stops.
const RESTS := 8.0
const THING_BYTES := 64

var sea: HarbourSea
var paint: ShaderMaterial
var centre := Vector3.ZERO

var _device: RenderingDevice
var _shader: RID
var _pipeline: RID
var _set: RID
var _buffer: RID
var _textures: Array[RID] = []
var _sampler: RID
var _maps: Array[RID] = []
var _picture := Texture2DRD.new()
var _cell := Vector2i.MAX
var _bytes := PackedFloat32Array()
var _count := 0
var _before: Dictionary[int, Vector4] = {}
var _deep: Dictionary[int, float] = {}
var _pokes: Array[Vector4] = []
var _quiet := RESTS
var _chart: Image


## Null where there is no graphics card to work it out (tests, servers).
static func make(for_sea: HarbourSea, on: ShaderMaterial) -> StirredWater:
	if RenderingServer.get_rendering_device() == null:
		return null
	var made := StirredWater.new()
	made.name = "StirredWater"
	made.sea = for_sea
	made.paint = on
	return made


func _ready() -> void:
	_bytes.resize(MOST * 16)
	# After all who move in the water.
	process_physics_priority = 100
	var edges := HarbourSea.read_edges(sea.edges_path)
	_chart = sea.map
	RenderingServer.call_on_render_thread(_prepare.bind(_chart.get_data(), edges.get_data()))


func _exit_tree() -> void:
	paint.set_shader_parameter(&"stirred_side", 0.0)
	_picture.texture_rd_rid = RID()
	RenderingServer.call_on_render_thread(_release)


## Something `id` is in the water at `at`, turned by `yaw`: half its length and width, and how deep
## it goes (m). To be called every tick; `flow` is how the water moves there by itself.
func press(
	id: int, at: Vector3, yaw: float, half_size: Vector2, deep: float, flow: Vector3
) -> void:
	if _count >= MOST:
		return
	var place := Vector4(at.x, at.z, cos(yaw), -sin(yaw))
	var was: Vector4 = _before.get(id, place)
	var was_deep: float = _deep.get(id, deep)
	_before[id] = place
	_deep[id] = deep
	var delta := get_physics_process_delta_time()
	var moved := Vector2(place.x - was.x, place.y - was.y) - Vector2(flow.x, flow.z) * delta
	if moved.length() > 0.5:
		moved = Vector2.ZERO
	var speed := moved.length() / delta
	var start := _count * 16
	var said: Array[float] = [
		place.x,
		place.y,
		place.z,
		place.w,
		place.x - moved.x,
		place.y - moved.y,
		was.z,
		was.w,
		maxf(half_size.x, CELL * 1.6),
		maxf(half_size.y, CELL * 1.6),
		deep,
		was_deep,
		0.65 * smoothstep(0.7, 2.6, speed) * smoothstep(0.1, 0.4, deep),
		0.0,
		0.0,
		0.0,
	]
	for i in 16:
		_bytes[start + i] = said[i]
	_count += 1
	if speed > 0.04 or absf(deep - was_deep) > 0.0006:
		_quiet = 0.0


## It is out of the water.
func leave(id: int) -> void:
	_before.erase(id)
	_deep.erase(id)


## A blow on the surface: a foot, a cask that falls.
func poke(at: Vector3, strength: float) -> void:
	_pokes.append(Vector4(at.x, at.z, strength, 0.0))
	_quiet = 0.0


func _physics_process(delta: float) -> void:
	for blow in _pokes:
		if _count >= MOST:
			break
		var start := _count * 16
		var deep := 0.05 * blow.z
		var said: Array[float] = [
			blow.x,
			blow.y,
			1.0,
			0.0,
			blow.x,
			blow.y,
			1.0,
			0.0,
			0.14 + 0.05 * blow.z,
			0.14 + 0.05 * blow.z,
			0.0,
			deep,
			0.45 * minf(blow.z, 1.3),
			0.0,
			0.0,
			0.0,
		]
		for i in 16:
			_bytes[start + i] = said[i]
		_count += 1
	_pokes.clear()
	_quiet += delta
	if _quiet > RESTS:
		if _cell != Vector2i.MAX:
			_cell = Vector2i.MAX
			paint.set_shader_parameter(&"stirred_side", 0.0)
		_count = 0
		return
	var cell := Vector2i((Vector2(centre.x, centre.z) / CELL).round()) - Vector2i.ONE * (SIDE / 2)
	# From nothing, or from too far: the old waves are not here.
	var shift := cell - _cell if _cell != Vector2i.MAX else Vector2i.ONE * SIDE
	_cell = cell
	if sea.map != _chart:
		_chart = sea.map
		RenderingServer.call_on_render_thread(_chart_again.bind(_chart.get_data()))
	var corner := Vector2(cell) * CELL
	var said := _bytes.slice(0, _count * 16).to_byte_array()
	RenderingServer.call_on_render_thread(
		_work.bind(corner, shift.clampi(-SIDE, SIDE), sea.level, delta, _count, said)
	)
	paint.set_shader_parameter(&"stirred", _picture)
	paint.set_shader_parameter(&"stirred_corner", corner)
	paint.set_shader_parameter(&"stirred_side", SIDE * CELL)
	_count = 0


func _prepare(chart: PackedByteArray, edges: PackedByteArray) -> void:
	_device = RenderingServer.get_rendering_device()
	var file: RDShaderFile = load(SHADER)
	_shader = _device.shader_create_from_spirv(file.get_spirv())
	_pipeline = _device.compute_pipeline_create(_shader)
	const FULL := RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT
	const ONE := RenderingDevice.DATA_FORMAT_R32_SFLOAT
	const HALF := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	for format: RenderingDevice.DataFormat in [FULL, FULL, ONE, ONE, HALF]:
		var made := _texture(format, SIDE, RenderingDevice.TEXTURE_USAGE_STORAGE_BIT, [])
		_device.texture_clear(made, Color(0.0, 0.0, 0.0, 0.0), 0, 1, 0, 1)
		_textures.append(made)
	_maps.append(_texture(HALF, HarbourSea.SIDE, 0, [chart]))
	_maps.append(
		_texture(RenderingDevice.DATA_FORMAT_R16_SFLOAT, HarbourSea.EDGE_CELLS, 0, [edges])
	)
	var smooth := RDSamplerState.new()
	smooth.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	smooth.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_sampler = _device.sampler_create(smooth)
	_buffer = _device.storage_buffer_create(MOST * THING_BYTES)
	var given: Array[RDUniform] = []
	for i in _textures.size():
		given.append(_uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, i, [_textures[i]]))
	for i in _maps.size():
		given.append(
			_uniform(RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE, 5 + i, [_sampler, _maps[i]])
		)
	given.append(_uniform(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 7, [_buffer]))
	_set = _device.uniform_set_create(given, _shader, 0)
	_picture.set_deferred(&"texture_rd_rid", _textures[4])


func _texture(
	format: RenderingDevice.DataFormat, side: int, usage: int, data: Array[PackedByteArray]
) -> RID:
	var shape := RDTextureFormat.new()
	shape.format = format
	shape.width = side
	shape.height = side
	shape.usage_bits = (
		usage
		| RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	)
	return _device.texture_create(shape, RDTextureView.new(), data)


func _uniform(type: RenderingDevice.UniformType, binding: int, ids: Array[RID]) -> RDUniform:
	var made := RDUniform.new()
	made.uniform_type = type
	made.binding = binding
	for id in ids:
		made.add_id(id)
	return made


func _chart_again(chart: PackedByteArray) -> void:
	_device.texture_update(_maps[0], 0, chart)


func _work(
	corner: Vector2, shift: Vector2i, level: float, delta: float, count: int, said: PackedByteArray
) -> void:
	if not _set.is_valid():
		return
	if count > 0:
		_device.buffer_update(_buffer, 0, said.size(), said)
	var groups := SIDE / 8
	var list := _device.compute_list_begin()
	_device.compute_list_bind_compute_pipeline(list, _pipeline)
	_device.compute_list_bind_uniform_set(list, _set, 0)
	for turn in SOLVES + 2:
		var what := 0 if turn == 0 else (2 if turn == SOLVES + 1 else 1)
		# The first solve has nothing to share yet.
		var things := -1 if turn == 1 else count
		var told := PackedFloat32Array([corner.x, corner.y]).to_byte_array()
		told.append_array(PackedInt32Array([shift.x, shift.y]).to_byte_array())
		(
			told
			. append_array(
				(
					PackedFloat32Array(
						[
							HarbourSea.CORNER.x,
							HarbourSea.CORNER.y,
							HarbourSea.SIDE,
							HarbourSea.EDGE_SIDE,
							HarbourSea.EDGE_CORNER.x,
							HarbourSea.EDGE_CORNER.y,
							level,
							CELL,
							delta,
						]
					)
					. to_byte_array()
				)
			)
		)
		told.append_array(PackedInt32Array([what, things, (turn + 1) % 2]).to_byte_array())
		_device.compute_list_set_push_constant(list, told, told.size())
		_device.compute_list_dispatch(list, groups, groups, 1)
		_device.compute_list_add_barrier(list)
	_device.compute_list_end()


func _release() -> void:
	if _device == null:
		return
	for id: RID in [_set, _pipeline, _shader, _buffer, _sampler] + _textures + _maps:
		if id.is_valid():
			_device.free_rid(id)
	_set = RID()
