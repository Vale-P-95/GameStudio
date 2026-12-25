## PROTOTYPE - NOT FOR PRODUCTION
## Steam, low smoke and dust: keeps the puffs alive, picks the 64 that matter most and hands them
## to vapore.glslinc. `advance` belongs to the game thread, `update` to the drawing thread, before
## the pass that reads the air and outside any compute list.
##
## [codeblock]
## var air := LocalAir.new()
## air.add_source("pool_steam", Vector3(3, 0, 5))
## air.advance(delta, camera.global_position, wind, to_sun)
## RenderingServer.call_on_render_thread(air.update.bind(RenderingServer.get_rendering_device()))
## [/codeblock]
class_name LocalAir
extends RefCounted

## Also tells the folder of this script, wherever it is (inside a project or beside it).
const KINDS := preload("tipi.json")
## Puffs on the graphics card, bytes of each, cells of the grid.
const LIMIT := 64
const PUFF_BYTES := 64
const HEAD_BYTES := 64
const CELLS := 2048
## Seats left empty when there are too many puffs, so that some can fade in while others fade out.
const SPARE := 8
## Most puffs alive at once, drawn or not.
const POOL := 96
## Integral of (1 - r^2)^2 over the unit ball.
const BALL := 32.0 * PI / 105.0
## The largest move of local_curl in vapore.glslinc (m); half of it up or down.
const SLACK := 1.11

## Seconds to bring a puff in or out when it wins or loses its seat.
var swap_time := 0.4
## Everything thicker or thinner.
var gain := 1.0
## How fast the curls change shape (rad/s) and how much of the wind carries them.
var churn := 0.35
var curl_wind := 0.45

var _types: Dictionary = {}
var _sources: Dictionary[int, Source] = {}
var _next_source := 1
var _puffs: Array[Puff] = []
var _seated: Array[Puff] = []
var _rng := RandomNumberGenerator.new()
var _moved := Vector3.ZERO
var _phase := 0.0
var _data := PackedByteArray()
var _rd: RenderingDevice
var _buffer := RID()
var _cells := RID()
var _shader := RID()
var _pipe := RID()
var _set := RID()


## One puff. `shown` goes 0..1 while it takes or leaves its seat.
class Puff:
	extends RefCounted
	var kind: Dictionary
	var place := Vector3.ZERO
	var speed := Vector3.ZERO
	var age := 0.0
	var mass := 0.0
	var turn := 0.0
	var floor_y := -INF
	var shown := 0.0
	var score := 0.0
	## Half size of a room; zero for a puff.
	var room := Vector3.ZERO
	var leaving := false
	var seated := false
	var gone := false

	## Half axes (m): the square grows evenly with time, as anything that spreads by mixing.
	func radii() -> Vector3:
		if room != Vector3.ZERO:
			return room
		var from: Vector3 = kind.start
		var more: Vector3 = kind.spread * age
		return Vector3(
			sqrt(from.x * from.x + more.x),
			sqrt(from.y * from.y + more.y),
			sqrt(from.z * from.z + more.z)
		)

	## Extinction times volume (m2): constant but for birth and end.
	func mass_now() -> float:
		if room != Vector3.ZERO:
			return mass
		var part: float = age / kind.life
		return (
			mass
			* smoothstep(0.0, kind.fade_in, age)
			* (1.0 - smoothstep(1.0 - kind.fade_out, 1.0, part))
		)

	## Density at the centre (1/m).
	func peak() -> float:
		var r := radii()
		var solid := 8.0 if room != Vector3.ZERO else BALL
		return mass_now() / (solid * r.x * r.y * r.z)

	## Room (in radii) that the curls can take around the puff.
	func slack() -> float:
		if room != Vector3.ZERO:
			return 0.0
		var r := radii()
		return SLACK * maxf(1.0 / minf(r.x, r.z), 0.5 / r.y)


## Something that keeps making puffs.
class Source:
	extends RefCounted
	var kind: Dictionary
	var place := Vector3.ZERO
	var strength := 1.0
	var due := 0.0
	var on := true


func _init(random_seed := 1) -> void:
	_rng.seed = random_seed
	load_types(_folder().path_join("tipi.json"))
	_pack([], Vector3.UP)


## Reads the kinds of puff from a JSON file; false (and an error) if something is missing.
func load_types(path: String) -> bool:
	var read: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if read is not Dictionary:
		push_error("LocalAir: cannot read " + path)
		return false
	var found := {}
	for name: String in read:
		var kind: Dictionary = (read[name] as Dictionary).duplicate()
		for key: String in kind:
			if kind[key] is Array:
				kind[key] = Vector3(kind[key][0], kind[key][1], kind[key][2])
		if not kind.has("density") and (kind.life <= 0.0 or kind.fade_in <= 0.0):
			push_error("LocalAir: life and fade_in must be above zero in " + name)
			return false
		found[name] = kind
	_types = found
	return true


## Starts a steady source; `place.y` is the ground or the water under it. Returns its number.
func add_source(kind: String, place: Vector3, strength := 1.0) -> int:
	var one := Source.new()
	one.kind = _types[kind]
	one.place = place
	one.strength = strength
	_sources[_next_source] = one
	_next_source += 1
	return _next_source - 1


## Moves a source or changes its strength; strength 0 stops it, its puffs live on.
func set_source(source: int, place: Vector3, strength := 1.0) -> void:
	_sources[source].place = place
	_sources[source].strength = strength


## Removes a source; the puffs already out live on.
func remove_source(source: int) -> void:
	_sources.erase(source)


## One blow: a landing, a fallen stone. `strength` 1 = a person from three metres.
func burst(kind: String, place: Vector3, strength := 1.0) -> void:
	var type: Dictionary = _types[kind]
	var count: int = type.burst
	var from := _rng.randf() * TAU
	for i in count:
		_emit(type, place, strength, from + TAU * (i + _rng.randf_range(-0.3, 0.3)) / count)


## Hanging dust that fills a room (inner box, or halfway into the walls). Returns a handle for
## `remove_room`.
func add_room(box: AABB, kind := "room_dust", strength := 1.0) -> Puff:
	var one := Puff.new()
	one.kind = _types[kind]
	one.place = box.get_center()
	one.room = box.size * 0.5
	one.mass = one.kind.density * strength * box.get_volume()
	_puffs.append(one)
	return one


## Fades a room out, then forgets it.
func remove_room(room: Puff) -> void:
	room.leaving = true


## Moves everything by `delta` seconds and prepares the data for the graphics card.
func advance(delta: float, eye: Vector3, wind: Vector3, to_sun: Vector3) -> void:
	delta = maxf(delta, 0.0)
	_moved += wind * curl_wind * delta
	# 200 pi: every phase of the curls comes back to the same point, no jump.
	_phase = fposmod(_phase + churn * delta, 200.0 * PI)
	for source: Source in _sources.values():
		source.due += delta * source.kind.rate * source.strength
		# After a long pause make only what can still be alive.
		source.due = minf(source.due, POOL)
		while source.due >= 1.0:
			source.due -= 1.0
			_emit(source.kind, source.place, 1.0, _rng.randf() * TAU)
	var alive: Array[Puff] = []
	for puff in _puffs:
		_move(puff, delta, wind)
		var ended := puff.leaving and puff.shown <= 0.0
		if puff.room == Vector3.ZERO:
			ended = puff.age >= puff.kind.life
		puff.gone = ended
		if not ended:
			alive.append(puff)
	_puffs = alive
	_choose(delta, eye)
	_pack(_seated, to_sun)


## Puffs that are on the graphics card now.
func drawn() -> int:
	return _seated.size()


## Puffs alive, drawn or not.
func living() -> int:
	return _puffs.size()


## A copy of the puffs on the card, for checks: place, radii, peak, shown, mass, curl.
func snapshot() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for p in _seated:
		out.append(
			{
				"id": p.get_instance_id(),
				"place": p.place,
				"radii": p.radii(),
				"peak": p.peak(),
				"mass": p.mass_now(),
				"shown": p.shown,
				"part": p.shown * p.mass_now() / maxf(p.mass, 1e-6),
				"slack": p.slack()
			}
		)
	return out


static func _folder() -> String:
	return KINDS.resource_path.get_base_dir()


## GLSL to paste in the pass that reads the air.
static func code() -> String:
	return FileAccess.get_file_as_string(_folder().path_join("vapore.glslinc"))


## Drawing thread: sends the puffs and fills the grid.
func update(rd: RenderingDevice) -> void:
	if _rd == null:
		_create(rd)
	_rd.buffer_update(_buffer, 0, _data.size(), _data)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipe)
	_rd.compute_list_bind_uniform_set(list, _set, 0)
	_rd.compute_list_dispatch(list, CELLS / 64, 1, 1)
	_rd.compute_list_end()


## The two buffers, to put in the set of the pass that reads the air. After the first `update`.
func uniforms(binding := 8) -> Array[RDUniform]:
	var out: Array[RDUniform] = []
	for rid: RID in [_buffer, _cells]:
		var one := RDUniform.new()
		one.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
		one.binding = binding + out.size()
		one.add_id(rid)
		out.append(one)
	return out


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		# The pipeline and the set go with the shader and the buffers.
		for rid: RID in [_buffer, _cells, _shader]:
			if rid.is_valid():
				_rd.free_rid(rid)


func _emit(kind: Dictionary, place: Vector3, strength: float, angle: float) -> void:
	if _puffs.size() >= POOL:
		return
	var one := Puff.new()
	one.kind = kind
	one.floor_y = place.y
	var out := Vector3(cos(angle), 0.0, sin(angle))
	var far := sqrt(_rng.randf())
	var area: Vector3 = kind.area
	one.place = (
		place + out * area * far + Vector3.UP * (kind.floor * kind.start.y + area.y * _rng.randf())
	)
	var loose: float = kind.jitter
	one.speed = (
		out * (kind.ring * sqrt(strength) * _rng.randf_range(0.7, 1.15))
		+ Vector3.UP * kind.push * _rng.randf_range(0.5, 1.4)
		+ Vector3(_rng.randfn(), 0.4 * _rng.randfn(), _rng.randfn()) * loose
	)
	one.mass = kind.mass * strength * _rng.randf_range(0.55, 1.45)
	one.turn = _rng.randf() * TAU
	_puffs.append(one)


## Exact for a steady wind whatever the step: the speed falls toward the air's as exp(-drag t).
func _move(puff: Puff, delta: float, wind: Vector3) -> void:
	var kind := puff.kind
	puff.age += delta
	if puff.room != Vector3.ZERO:
		return
	var air: Vector3 = wind * kind.wind
	# Warm air rises less and less while it mixes: k/(k - 1/t) solves v' = k(rise e^(-age/t) - v).
	var slow: float = 1.0 / kind.rise_time
	var drag: float = maxf(kind.drag, slow * 1.01)
	var lift: float = kind.rise * exp(-(puff.age - delta) * slow) * drag / (drag - slow)
	var left := exp(-drag * delta)
	var cool := exp(-slow * delta)
	var extra := puff.speed - air - Vector3.UP * lift
	puff.place += (
		air * delta + extra * (1.0 - left) / drag + Vector3.UP * lift * (1.0 - cool) / slow
	)
	puff.speed = air + extra * left + Vector3.UP * lift * cool
	var low: float = puff.floor_y + kind.floor * puff.radii().y
	if puff.place.y < low:
		puff.place.y = low
		puff.speed.y = maxf(puff.speed.y, 0.0)


## Seats go to the puffs that cover most of the picture (mass over distance squared). A puff
## already seated must be clearly beaten, and leaves only when it has faded.
func _choose(delta: float, eye: Vector3) -> void:
	for puff in _puffs:
		var size := puff.radii().length()
		var gap := maxf(eye.distance_squared_to(puff.place), size * size)
		puff.score = puff.mass_now() / gap * (1.4 if puff.seated else 1.0)
		if puff.age < puff.kind.get("fade_in", 0.0):
			puff.score = puff.mass / gap
	var ranked := _puffs.duplicate()
	ranked.sort_custom(func(a: Puff, b: Puff) -> bool: return a.score > b.score)
	var room := LIMIT if ranked.size() <= LIMIT else LIMIT - SPARE
	var wanted: Dictionary[Puff, bool] = {}
	for i in mini(room, ranked.size()):
		if not ranked[i].leaving:
			wanted[ranked[i]] = true
	var step := delta / maxf(swap_time, 1e-3)
	var stay: Array[Puff] = []
	for puff in _seated:
		if puff.gone:
			continue
		puff.shown = clampf(puff.shown + (step if wanted.has(puff) else -step), 0.0, 1.0)
		if puff.shown > 0.0:
			stay.append(puff)
		else:
			puff.seated = false
	for puff: Puff in wanted:
		if stay.size() >= LIMIT:
			break
		if not puff.seated:
			puff.seated = true
			# Newborn puffs already come in on their own.
			puff.shown = 1.0 if puff.age <= delta else minf(step, 1.0)
			stay.append(puff)
	_seated = stay


func _pack(list: Array[Puff], to_sun: Vector3) -> void:
	var data := PackedByteArray()
	data.resize(HEAD_BYTES + LIMIT * PUFF_BYTES)
	var bounds := AABB()
	for i in list.size():
		var puff := list[i]
		var r := puff.radii()
		var place := puff.place
		var room := puff.room != Vector3.ZERO
		var slack := puff.slack()
		var at := HEAD_BYTES + i * PUFF_BYTES
		var turn := Basis.IDENTITY if room else Basis(Vector3.UP, puff.turn)
		_row(data, at, place, puff.peak() * puff.shown * gain)
		_row(data, at + 16, turn.x / r.x, 0.0)
		_row(data, at + 32, turn.y / r.y, slack)
		_row(data, at + 48, turn.z / r.z, puff.kind.get("veils", 0.0))
		var tint: Vector3 = puff.kind.tint * 255.0
		# 0x40 keeps the number away from denormals and NaN, 0x80 marks a room.
		var packed := roundi(tint.x) | roundi(tint.y) << 8 | roundi(tint.z) << 16 | 0x40000000
		data.encode_u32(at + 28, packed | (0x80000000 if room else 0))
		var half := r if room else Vector3.ONE * maxf(r.x, maxf(r.y, r.z)) * (1.0 + slack)
		var box := AABB(place - half, half * 2.0)
		bounds = box if i == 0 else bounds.merge(box)
	bounds = bounds.grow(0.05)
	_row(data, 0, bounds.position, list.size())
	_row(data, 16, Vector3(16, 8, 16) / bounds.size, 0.0)
	_row(data, 32, to_sun.normalized(), 0.0)
	_row(data, 48, _moved, _phase)
	_data = data


func _row(data: PackedByteArray, at: int, v: Vector3, w: float) -> void:
	data.encode_float(at, v.x)
	data.encode_float(at + 4, v.y)
	data.encode_float(at + 8, v.z)
	data.encode_float(at + 12, w)


func _create(rd: RenderingDevice) -> void:
	_rd = rd
	_buffer = rd.storage_buffer_create(HEAD_BYTES + LIMIT * PUFF_BYTES)
	_cells = rd.storage_buffer_create(CELLS * 16)
	var source := RDShaderSource.new()
	source.source_compute = (
		"#version 450\n#define LOCAL_SET 0\n#define LOCAL_WRITES_GRID\n"
		+ code()
		+ FileAccess.get_file_as_string(_folder().path_join("griglia.glslinc"))
	)
	var spirv := rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		push_error(spirv.compile_error_compute)
		return
	_shader = rd.shader_create_from_spirv(spirv)
	_pipe = rd.compute_pipeline_create(_shader)
	_set = rd.uniform_set_create(uniforms(), _shader, 0)
