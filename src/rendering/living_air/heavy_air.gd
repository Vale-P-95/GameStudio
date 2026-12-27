## Cold fog that flows: a thin heavy layer of air simulated on the graphics card in a square that
## follows the eye. It runs down the slopes, fills the hollows, goes round houses, stops behind a
## wall and spills over it. Two levels (2 m and 8 m a cell) and a fine wake for who walks in it.
##
## Everything here must be called on the render thread and is not thread-safe, except `drive`,
## which may be called from the game:
##
##     var air := HeavyAir.new()
##     RenderingServer.call_on_render_thread(func() -> void:
##         air.setup(RenderingServer.get_rendering_device())
##         air.set_ground(fine, fine_window, wide, wide_window))
##     # every frame:
##     air.drive(camera.global_position, delta, wind, night, bodies)
##     # when leaving:
##     RenderingServer.call_on_render_thread(air.release)
##
## Whoever draws binds the maps below and pastes aria_pesante.glslinc.
class_name HeavyAir
extends RefCounted

enum Level { NEAR, FAR }
enum Pass { FILL, SPEED, LIMIT, MASS, READ }

const Kit := preload("gpu_kit.gd")
const Numbers := preload("heavy_air_settings.gd")
const SIDE := 256
const CELL: Array[float] = [2.0, 8.0]
const STEP: Array[float] = [1.0 / 15.0, 4.0 / 15.0]
const WAKE_SIDE := 128
const WAKE_CELL := 0.5
const WAKE_STEP := 1.0 / 30.0
const NOISE_SIDE := 64
const MOST_BODIES := 16
## The windows move by this many cells, one group of the shader.
const JUMP := 8
const PUSH_BYTES := 80
const FLOATS := RenderingDevice.DATA_FORMAT_R32G32_SFLOAT
const HALVES := RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT

## Numbers of the layer. After changing one call `refresh_settings`.
var settings: Numbers = Numbers.new()
## False: no night, no sun, nothing appears or fades (for the tests).
var sources := true
## False: the near level is a closed box, without the wide one around it (for the tests).
var use_far := true
## Toward the sun (unit): banks turned to it dry first. ZERO = every place gets the same.
var sun := Vector3.ZERO
## Read these on the render thread. Linear, REPEAT: the place of a point is `xz / side`.
var near_map: RID
var far_map: RID
var near_ground: RID
var far_ground: RID
var noise_map: RID
## Grows whenever one of the maps above has changed.
var version := 0

var _rd: RenderingDevice
var _shader: RID
var _pipes: Array[RID] = []
var _levels: Array[Grid] = [Grid.new(), Grid.new()]
var _none: RID
var _smooth: RID
var _sharp: RID
var _numbers: RID
var _bodies: RID
var _body_count := 0
var _wake_shader: RID
var _wake_pipe: RID
var _wake: Array[RID] = []
var _wake_sets: Array[RID] = []
var _wake_side := 0
var _wake_origin := Vector2i.ZERO
var _wake_origin_before := Vector2i.ZERO
var _wake_empty := true
var _maps: Array[RID] = []
var _map_windows: Array[Vector4] = [Vector4(0, 0, 1, 1), Vector4(0, 0, 1, 1)]
var _wind := Vector2.ZERO
var _night := 0.0
var _reference := 0.0
var _placed := false
var _clock: Array[float] = [0.0, 0.0, 0.0]
var _push := PackedByteArray()
var _body_bytes := PackedByteArray()
var _made: Array[RID] = []


## Textures of one level. `now` says which of the two layers and speeds is the present.
class Grid:
	extends RefCounted
	var layer: Array[RID] = []
	var speed: Array[RID] = []
	var land: RID
	var flux: RID
	var limit: RID
	var result: RID
	var bare: RID
	var sets: Array[RID] = []
	var now := 0
	var origin := Vector2i.ZERO


## Makes shaders and textures on `rd`. Returns false when a shader does not compile.
func setup(rd: RenderingDevice) -> bool:
	_rd = rd
	_push.resize(PUSH_BYTES)
	_body_bytes.resize(MOST_BODIES * 32)
	_shader = _compile("heavy_flow.glslinc")
	_wake_shader = _compile("heavy_wake.glslinc")
	var noise_shader := _compile("heavy_noise.glslinc")
	if not (_shader.is_valid() and _wake_shader.is_valid() and noise_shader.is_valid()):
		return false
	for mode: int in Pass.values():
		var constant := RDPipelineSpecializationConstant.new()
		constant.constant_id = 0
		constant.value = mode
		_pipes.append(_keep(rd.compute_pipeline_create(_shader, [constant])))
	_wake_pipe = _keep(rd.compute_pipeline_create(_wake_shader))
	_smooth = _sampler(RenderingDevice.SAMPLER_FILTER_LINEAR)
	_sharp = _sampler(RenderingDevice.SAMPLER_FILTER_NEAREST)
	_numbers = _keep(rd.uniform_buffer_create(112))
	_bodies = _keep(rd.storage_buffer_create(MOST_BODIES * 32))
	_none = _texture(1, HALVES)
	for grid in _levels:
		for i in 2:
			grid.layer.append(_texture(SIDE, FLOATS))
			grid.speed.append(_texture(SIDE, FLOATS))
		grid.land = _texture(SIDE, RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT)
		grid.flux = _texture(SIDE, FLOATS)
		grid.limit = _texture(SIDE, RenderingDevice.DATA_FORMAT_R32_SFLOAT)
		grid.result = _texture(SIDE, HALVES)
		grid.bare = _texture(SIDE, RenderingDevice.DATA_FORMAT_R32_SFLOAT)
	near_map = _levels[Level.NEAR].result
	far_map = _levels[Level.FAR].result
	near_ground = _levels[Level.NEAR].bare
	far_ground = _levels[Level.FAR].bare
	_wake = [_texture(WAKE_SIDE, HALVES), _texture(WAKE_SIDE, HALVES)]
	for i in 2:
		var parts: Array[RDUniform] = [
			_sampled(0, _smooth, _wake[i]),
			_image(1, _wake[1 - i]),
			_sampled(2, _smooth, near_map),
			_buffer(3, _bodies, RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER),
		]
		_wake_sets.append(_keep(rd.uniform_set_create(parts, _wake_shader, 0)))
	_make_noise(noise_shader)
	_maps = [_none, _none]
	_make_sets()
	refresh_settings()
	return true


## The land under the layer: two textures (r = ground, g = top of the obstacle there or the same
## ground, b = extra drag of bushes; metres of the world). `fine` 0.5-1 m a texel around the eye,
## `wide` coarse and large: outside `fine` it is the only one. A window is (lowest x, lowest z,
## metres per texel, texels on a side). Call again when a window moves; `restart` lays everything
## out anew, without fog.
func set_ground(
	fine: RID, fine_window: Vector4, wide: RID, wide_window: Vector4, restart := false
) -> void:
	var same := _maps[0] == fine and _maps[1] == wide
	_maps = [fine, wide]
	_map_windows = [fine_window, wide_window]
	if not same:
		_make_sets()
	refresh_settings()
	if restart:
		_placed = false


## Sends the numbers of `settings` to the card.
func refresh_settings() -> void:
	var floats := settings.to_floats()
	for window in _map_windows:
		floats.append_array(PackedFloat32Array([window.x, window.y, window.z, window.w]))
	floats.append_array(settings.to_more_floats())
	_rd.buffer_update(_numbers, 0, floats.size() * 4, floats.to_byte_array())


## One frame from the game thread: `follow` and `step`, done on the render thread.
## `bodies` is copied, so it may be used again at once.
func drive(
	eye: Vector3, delta: float, wind: Vector2, night: float, bodies: PackedVector4Array
) -> void:
	RenderingServer.call_on_render_thread(_drive.bind(eye, delta, wind, night, bodies.duplicate()))


## Moves the windows with the eye. Cells that stay are not touched; new ones of the near level
## start from the wide one. A jump of more than a window lays the level out anew.
func follow(eye: Vector3) -> void:
	var at := Vector2(eye.x, eye.z)
	var anchor := snappedf(eye.y, 64.0)
	var shifted := not _placed or absf(eye.y - _reference) > 80.0
	if shifted:
		_reference = anchor
		if _placed:
			# New near cells start from the wide map: it must speak of the new reference first.
			_read(Level.FAR, true)
	for level: int in [Level.FAR, Level.NEAR]:
		_move(level, _origin_for(at, CELL[level], SIDE))
	_wake_origin = _origin_for(at, WAKE_CELL, WAKE_SIDE)
	if shifted and _placed:
		for level: int in [Level.FAR, Level.NEAR]:
			_read(level, true)
	_placed = true


## Goes on by `delta` seconds. `wind` in m/s along x and z, `night` 1 = the ground cools, 0 = the
## sun warms it, `bodies` two entries each: (x, y, z of the feet, radius), (speed x, speed z,
## height, 0). At most one level moves in a frame, unless the game is slower than 15 frames/s.
func step(delta: float, wind: Vector2, night: float, bodies: PackedVector4Array) -> void:
	if not _placed:
		return
	_wind = wind
	_night = clampf(night, 0.0, 1.0)
	_send_bodies(bodies)
	for i in 3:
		_clock[i] += delta
	if _clock[2] >= WAKE_STEP:
		_step_wake(minf(_clock[2], 0.1))
		_clock[2] = 0.0
	var late := _clock[Level.FAR] >= STEP[Level.FAR] * 2.0
	if _clock[Level.NEAR] >= STEP[Level.NEAR]:
		for i in 3:
			if _clock[Level.NEAR] >= STEP[Level.NEAR]:
				advance(Level.NEAR)
				_clock[Level.NEAR] -= STEP[Level.NEAR]
		# What a very slow frame could not do is dropped, or it would never catch up.
		_clock[Level.NEAR] = minf(_clock[Level.NEAR], STEP[Level.NEAR])
		if not late:
			return
	if use_far and _clock[Level.FAR] >= STEP[Level.FAR]:
		advance(Level.FAR)
		_clock[Level.FAR] = minf(_clock[Level.FAR] - STEP[Level.FAR], STEP[Level.FAR])


## Steps one level by hand (loading, tests) and makes its map once, at the end. `conditions` sets
## wind and night. Many hundreds in one frame are too much for a card: give them a few at a time.
func advance(level: Level, times := 1) -> void:
	for i in times:
		var list := _rd.compute_list_begin()
		for mode: int in [Pass.SPEED, Pass.LIMIT, Pass.MASS]:
			_run(list, level, mode, _levels[level].origin, Vector2i(32, 32), false)
			_rd.compute_list_add_barrier(list)
		_levels[level].now = 1 - _levels[level].now
		if i == times - 1:
			_run(list, level, Pass.READ, _levels[level].origin, Vector2i(32, 32), times > 1)
		_rd.compute_list_end()


## Wind (m/s) and night (0..1) that `advance` uses.
func conditions(wind: Vector2, night: float) -> void:
	_wind = wind
	_night = night


## near, far: (lowest x, lowest z, side, reference height); wake: (lowest x, lowest z, side, 0).
func windows() -> Dictionary:
	var out := {}
	for level: int in [Level.NEAR, Level.FAR]:
		var low := Vector2(_levels[level].origin) * CELL[level]
		var spec := Vector4(low.x, low.y, SIDE * CELL[level], _reference)
		out["near" if level == Level.NEAR else "far"] = spec
	var low_wake := Vector2(_wake_origin_before) * WAKE_CELL
	out["wake"] = Vector4(low_wake.x, low_wake.y, WAKE_SIDE * WAKE_CELL, 0.0)
	return out


## The wake as it is now: it changes at every step of the wake, ask for it every frame.
func wake_map() -> RID:
	return _wake[_wake_side]


## (h, q) of a level, one pair a texel; it stops the card, only for tests.
func get_layer(level: Level) -> PackedFloat32Array:
	var grid := _levels[level]
	return _rd.texture_get_data(grid.layer[grid.now], 0).to_float32_array()


## (floor, crest u, crest v, drag) of a level; it stops the card, only for tests.
func get_land(level: Level) -> PackedFloat32Array:
	return _rd.texture_get_data(_levels[level].land, 0).to_float32_array()


## Raw bytes of the speeds as two halves a texel; it stops the card, only for tests.
func get_speed(level: Level) -> PackedByteArray:
	var floats := get_speeds(level)
	var bytes := PackedByteArray()
	bytes.resize(floats.size() * 2)
	for i in floats.size():
		bytes.encode_half(i * 2, floats[i])
	return bytes


## (u, v) of a level, one pair a texel; it stops the card, only for tests.
func get_speeds(level: Level) -> PackedFloat32Array:
	var grid := _levels[level]
	return _rd.texture_get_data(grid.speed[grid.now], 0).to_float32_array()


## Puts (h, q) in every texel of a level and stops its air.
func set_layer(level: Level, layer: PackedFloat32Array) -> void:
	var grid := _levels[level]
	_rd.texture_update(grid.layer[grid.now], 0, layer.to_byte_array())
	_rd.texture_clear(grid.speed[grid.now], Color(0, 0, 0, 0), 0, 1, 0, 1)
	_read(level, true)


## Lowest cell of the window of a level. Cell I lives in texel I mod SIDE.
func origin(level: Level) -> Vector2i:
	return _levels[level].origin


## Frees everything made on the card.
func release() -> void:
	for i in range(_made.size() - 1, -1, -1):
		if _made[i].is_valid():
			_rd.free_rid(_made[i])
	_made.clear()
	_placed = false


func _drive(
	eye: Vector3, delta: float, wind: Vector2, night: float, bodies: PackedVector4Array
) -> void:
	if Kit.mark_time:
		_rd.capture_timestamp("aria flow begins")
	follow(eye)
	step(delta, wind, night, bodies)
	if Kit.mark_time:
		_rd.capture_timestamp("aria flow")


static func _origin_for(at: Vector2, cell: float, side: int) -> Vector2i:
	return Vector2i((at / (cell * JUMP)).round()) * JUMP - Vector2i.ONE * (side / 2)


func _move(level: int, to: Vector2i) -> void:
	var grid := _levels[level]
	var by := to - grid.origin
	if _placed and by == Vector2i.ZERO:
		return
	grid.origin = to
	if not _placed or absi(by.x) >= SIDE or absi(by.y) >= SIDE:
		_lay_out(level, to, Vector2i(32, 32))
		return
	# The new cells are an upright strip and a lying one.
	if by.x != 0:
		var x := to.x + SIDE - by.x if by.x > 0 else to.x
		_lay_out(level, Vector2i(x, to.y), Vector2i(absi(by.x) / JUMP, 32))
	if by.y != 0:
		var y := to.y + SIDE - by.y if by.y > 0 else to.y
		_lay_out(level, Vector2i(to.x, y), Vector2i(32, absi(by.y) / JUMP))


func _lay_out(level: int, from: Vector2i, groups: Vector2i) -> void:
	var list := _rd.compute_list_begin()
	_run(list, level, Pass.FILL, from, groups, true)
	_rd.compute_list_add_barrier(list)
	_run(list, level, Pass.READ, from, groups, true)
	_rd.compute_list_end()


func _read(level: int, fresh: bool) -> void:
	var list := _rd.compute_list_begin()
	_run(list, level, Pass.READ, _levels[level].origin, Vector2i(32, 32), fresh)
	_rd.compute_list_end()


func _run(list: int, level: int, mode: int, from: Vector2i, groups: Vector2i, fresh: bool) -> void:
	if mode == Pass.READ:
		version += 1
	var grid := _levels[level]
	var wide := level == Level.NEAR and use_far
	var far_low := Vector2(_levels[Level.FAR].origin) * CELL[Level.FAR]
	_push.encode_s32(0, grid.origin.x)
	_push.encode_s32(4, grid.origin.y)
	_push.encode_s32(8, from.x)
	_push.encode_s32(12, from.y)
	_push.encode_float(16, _wind.x)
	_push.encode_float(20, _wind.y)
	_push.encode_float(24, STEP[level])
	_push.encode_float(28, _night)
	_push.encode_float(32, CELL[level])
	_push.encode_float(36, _reference)
	_push.encode_float(40, 0.0 if not use_far else (0.25 if wide else -0.25))
	_push.encode_s32(44, _body_count)
	_push.encode_float(48, far_low.x)
	_push.encode_float(52, far_low.y)
	_push.encode_float(56, SIDE * CELL[Level.FAR])
	_push.encode_float(60, 1.0 if wide else 0.0)
	_push.encode_s32(64, 1 if fresh else 0)
	_push.encode_s32(68, 0 if sources else 1)
	_push.encode_float(72, sun.x / maxf(sun.y, 0.2))
	_push.encode_float(76, sun.z / maxf(sun.y, 0.2))
	_rd.compute_list_bind_compute_pipeline(list, _pipes[mode])
	_rd.compute_list_bind_uniform_set(list, grid.sets[grid.now], 0)
	_rd.compute_list_set_push_constant(list, _push, PUSH_BYTES)
	_rd.compute_list_dispatch(list, groups.x, groups.y, 1)


func _step_wake(seconds: float) -> void:
	var push := PackedInt32Array(
		[_wake_origin.x, _wake_origin.y, _wake_origin_before.x, _wake_origin_before.y]
	)
	var bytes := push.to_byte_array()
	var flow_side := SIDE * CELL[Level.NEAR]
	var numbers := PackedFloat32Array([seconds, WAKE_CELL, flow_side, settings.wake_time])
	bytes.append_array(numbers.to_byte_array())
	var counts := PackedInt32Array([_body_count, 1 if _wake_empty else 0, 0, 0])
	bytes.append_array(counts.to_byte_array())
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _wake_pipe)
	_rd.compute_list_bind_uniform_set(list, _wake_sets[_wake_side], 0)
	_rd.compute_list_set_push_constant(list, bytes, bytes.size())
	_rd.compute_list_dispatch(list, WAKE_SIDE / JUMP, WAKE_SIDE / JUMP, 1)
	_rd.compute_list_end()
	_wake_side = 1 - _wake_side
	_wake_origin_before = _wake_origin
	_wake_empty = false


func _send_bodies(bodies: PackedVector4Array) -> void:
	var count := mini(bodies.size() / 2, MOST_BODIES)
	if count == 0 and _body_count == 0:
		return
	_body_count = count
	for i in count * 2:
		var one := bodies[i]
		for axis in 4:
			_body_bytes.encode_float(i * 16 + axis * 4, one[axis])
	_rd.buffer_update(_bodies, 0, _body_bytes.size(), _body_bytes)


func _make_sets() -> void:
	for level: int in [Level.NEAR, Level.FAR]:
		var grid := _levels[level]
		for old in grid.sets:
			if _rd.uniform_set_is_valid(old):
				_rd.free_rid(old)
			_made.erase(old)
		grid.sets.clear()
		var wider := far_map if level == Level.NEAR else _none
		for now in 2:
			var parts: Array[RDUniform] = [
				_image(0, grid.layer[now]),
				_image(1, grid.layer[1 - now]),
				_image(2, grid.speed[now]),
				_image(3, grid.speed[1 - now]),
				_image(4, grid.land),
				_image(5, grid.flux),
				_image(6, grid.limit),
				_image(7, grid.result),
				_image(8, grid.bare),
				_sampled(9, _smooth, wider),
				_sampled(10, _sharp, _maps[0]),
				_sampled(11, _sharp, _maps[1]),
				_buffer(12, _numbers, RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER),
				_buffer(13, _bodies, RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER),
				_sampled(14, _smooth, noise_map),
			]
			grid.sets.append(_keep(_rd.uniform_set_create(parts, _shader, 0)))


func _make_noise(shader: RID) -> void:
	var form := _form(NOISE_SIDE, RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM)
	form.texture_type = RenderingDevice.TEXTURE_TYPE_3D
	form.depth = NOISE_SIDE
	noise_map = _keep(_rd.texture_create(form, RDTextureView.new()))
	var pipe := _rd.compute_pipeline_create(shader)
	var group := _rd.uniform_set_create([_image(0, noise_map)], shader, 0)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, pipe)
	_rd.compute_list_bind_uniform_set(list, group, 0)
	_rd.compute_list_dispatch(list, 8, 8, 8)
	_rd.compute_list_end()
	_rd.free_rid(group)
	_rd.free_rid(pipe)
	_rd.free_rid(shader)
	_made.erase(shader)


func _compile(file: String) -> RID:
	var folder := (get_script() as Script).resource_path.get_base_dir()
	var source := RDShaderSource.new()
	source.source_compute = "#version 450\n" + FileAccess.get_file_as_string(folder + "/" + file)
	var spirv := _rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error("%s: %s" % [file, spirv.compile_error_compute])
		return RID()
	return _keep(_rd.shader_create_from_spirv(spirv))


func _keep(made: RID) -> RID:
	_made.append(made)
	return made


func _sampler(filter: RenderingDevice.SamplerFilter) -> RID:
	var state := RDSamplerState.new()
	state.min_filter = filter
	state.mag_filter = filter
	state.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_w = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	return _keep(_rd.sampler_create(state))


static func _form(side: int, format: RenderingDevice.DataFormat) -> RDTextureFormat:
	var form := RDTextureFormat.new()
	form.width = side
	form.height = side
	form.format = format
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	)
	return form


func _texture(side: int, format: RenderingDevice.DataFormat) -> RID:
	var made := _keep(_rd.texture_create(_form(side, format), RDTextureView.new()))
	_rd.texture_clear(made, Color(0, 0, 0, 0), 0, 1, 0, 1)
	return made


static func _image(binding: int, texture: RID) -> RDUniform:
	return _buffer(binding, texture, RenderingDevice.UNIFORM_TYPE_IMAGE)


static func _sampled(binding: int, sampler: RID, texture: RID) -> RDUniform:
	var one := RDUniform.new()
	one.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	one.binding = binding
	one.add_id(sampler)
	one.add_id(texture)
	return one


static func _buffer(binding: int, id: RID, type: RenderingDevice.UniformType) -> RDUniform:
	var one := RDUniform.new()
	one.uniform_type = type
	one.binding = binding
	one.add_id(id)
	return one
