## Footprints that stay on snow, mud and sand: the foot sinks, the edge rises, the track softens
## with time and can be followed. Every print keeps its shape (boot, paw, hoof, furrow), so a track
## tells who made it.
##
## The prints live in a list. A square map around the camera, two centimetres to a texel, shows the
## ones nearby: a small compute shader draws the squares of the map that changed, never the whole
## map. Coming back to a place draws its prints again, as old as they are by then.
##
## Usage: add the node, `dress(material)` for every ground whose shader includes
## `footprint_ground.gdshaderinc`, then `stamp(...)` for a foot that lands, or `follow(body, ...)`.
class_name FootprintField
extends Node

enum Kind { BOOT, PAW, HOOF, FURROW }
## Sand is given by how damp it is: 2 dry, 3 wet, and anything between.
enum Surface { SNOW, MUD, SAND, WET_SAND }

const SHADER := preload("res://src/rendering/footprint_field.glsl")
## Texels of a square of the map: the smallest piece drawn when the ground moves or grows old.
const TILE := 128
## Copies of the map, each half as wide, for the prints seen from afar.
const MIPS := 3
const FLOATS := 16
## Prints sent to the graphics card in one frame, at most.
const MOST_SENT := 1024
## Prints that one square of the map can hold, unless told otherwise. The oldest leave first.
const MOST_IN_A_TILE := 64
## Squares looked at in a frame to find one whose prints have grown old.
const LOOKED_AT := 16
## Seconds a print of sand is still moving after the foot left, and after water came over it.
const SLIDES := 1.5
const WASHES := 0.8
## Where a print keeps the moment the foot left, the moment the water came and the strength of the
## push (bytes).
const LIFTED_AT := 48
const WASHED_AT := 52
const PUSHED_AT := 56
## Written in place of a moment that has not come.
const NOT_YET := -1.0
## Metres around a print where its raised edge can still be seen.
const EDGE := 0.12
## The value of flat ground: whole bytes, so that nothing comes out as exactly nothing.
const UNTOUCHED := Color(128.0 / 255.0, 128.0 / 255.0, 128.0 / 255.0, 128.0 / 255.0)


## One mark on the ground, ready to be sent.
class Print:
	var at := Vector2.ZERO
	var reach := 0.0
	var born := 0.0
	var life := 0.0
	## The last moment it has to be drawn again at every frame.
	var moves_until := 0.0
	var bytes := PackedByteArray()


## Width of the ground that shows prints (m).
@export var span := 20.48
## Texels of the map along that width: a multiple of 128. Read once, when the node is added.
@export var side := 1024
## Seconds a print lasts on every surface, from sharp to gone.
@export var snow_life := 240.0
@export var mud_life := 480.0
## Seconds a foot takes to sink.
@export var press_seconds := 0.14
## Squares drawn again in one frame to let the prints grow old, at most.
@export var aging_tiles_per_frame := 1
## Prints remembered in the whole land, without the ones that last for ever.
@export var most_prints := 4096
## Speed of the clock of the prints: a snowfall can fill them sooner.
@export var haste := 1.0
## Metres and rise over run that fill a channel of the map: the smaller, the finer its steps.
@export var deepest := 0.25
@export var steepest := 2.5
## Prints that one square of the map can hold.
@export var most_in_a_tile := MOST_IN_A_TILE
## The start of the names the shader gives to its map, window and sun: two fields, one fine and one
## wide, can then share a ground.
@export var named := "footprint"

var _clock := 0.0
var _cells: Dictionary[Vector2i, Array] = {}
var _queue: Array[Print] = []
var _fresh: Array[Print] = []
var _walkers: Array[Dictionary] = []
var _grounds: Array[Object] = []
var _homes: Dictionary[Vector2i, Vector2i] = {}
var _drawn_at: Dictionary[Vector2i, float] = {}
var _next_slot := 0
## The window whose squares have all been drawn.
var _arrived := Rect2i()
## The squares of the map with a print in them, a bit each, and for which window they were found.
var _trodden := Vector2i.ZERO
var _trodden_in := Rect2i()
var _trodden_old := true
var _drawn_texels := 0
var _sun: DirectionalLight3D
var _picture := Texture2DRD.new()
var _shader := RID()
var _pipeline := RID()
var _map := RID()
var _prints := RID()
var _views: Array[RID] = []
var _sets: Array[RID] = []


func _ready() -> void:
	RenderingServer.call_on_render_thread(_prepare)


func _exit_tree() -> void:
	for ground in _grounds:
		if is_instance_valid(ground):
			_tell(ground, named + "_window", Vector4.ZERO)
	RenderingServer.call_on_render_thread(_release)


## Lets a ground read the prints: a ShaderMaterial, or the material of a Terrain3D.
func dress(ground: Object) -> void:
	_tell(ground, named + "_map", _picture)
	_grounds.append(ground)


## The light whose shadows fill the prints. Without it they are drawn by the normal alone.
func lit_by(sun: DirectionalLight3D) -> void:
	_sun = sun


## A foot lands at `at` with the toes along `way`. `size` is width and length, `depth` how much it
## sinks (m). `lasting` is its life in seconds: 0 for ever (the track of a quest), below zero as
## long as its surface keeps it.
func stamp(
	at: Vector3,
	way: Vector3,
	kind: Kind,
	size: Vector2,
	depth: float,
	surface: float = Surface.SNOW,
	left := false,
	lasting := -1.0
) -> Print:
	var flat := Vector2(way.x, way.z).normalized()
	if flat == Vector2.ZERO:
		flat = Vector2.UP
	var one := Print.new()
	one.at = Vector2(at.x, at.z)
	one.reach = size.length() * 0.5 + EDGE
	one.born = _clock
	one.life = lasting
	if lasting < 0.0:
		one.life = snow_life if int(surface) == Surface.SNOW else mud_life
	one.moves_until = _clock + press_seconds
	one.bytes = packed(one, flat, size, depth, kind, surface, left)
	_keep(one)
	return one


## The foot leaves a print of sand: its walls slide in. `push` (0..1) is how hard it pushed off.
func lift(one: Print, push := 0.0) -> void:
	one.bytes.encode_float(LIFTED_AT, _clock)
	one.bytes.encode_float(PUSHED_AT, push)
	_stir(one, SLIDES)


## Water has come over a print of sand: it is smoothed out and then forgotten.
func wash(one: Print) -> void:
	if is_washed(one):
		return
	one.bytes.encode_float(WASHED_AT, _clock)
	one.life = _clock - one.born + WASHES
	_stir(one, WASHES + 0.1)


static func is_washed(one: Print) -> bool:
	return one.bytes.decode_float(WASHED_AT) >= 0.0


func _stir(one: Print, seconds: float) -> void:
	one.moves_until = maxf(one.moves_until, _clock + seconds)
	if not _fresh.has(one):
		_fresh.append(one)


## A groove from one place to another: a dragged toe, a tail, a sled.
func furrow(
	from: Vector3, to: Vector3, width: float, depth: float, surface := Surface.SNOW
) -> void:
	var way := to - from
	var size := Vector2(width, Vector2(way.x, way.z).length() + width)
	stamp((from + to) * 0.5, way, Kind.FURROW, size, depth, surface)


## Leaves a print every `gait.stride` metres walked by `body`, left and right in turn. For who has
## no bones to listen to. `gait`: kind, size, depth, stride, side (metres from the middle of the
## way), drag (0..1, how much of a step the toes scrape). `surface_at` is a Callable(Vector3) that
## returns a Surface, or -1 where the ground is too hard for prints.
func follow(body: Node3D, gait: Dictionary, surface_at: Callable) -> void:
	_walkers.append(
		{
			"node": body,
			"gait": gait,
			"surface": surface_at,
			"at": body.global_position,
			"walked": 0.0,
			"left": false
		}
	)


func forget(body: Node3D) -> void:
	_walkers = _walkers.filter(func(walker: Dictionary) -> bool: return walker["node"] != body)


## Prints remembered in the cell of the ground around `at`, for who follows a track.
func count_near(at: Vector3) -> int:
	return _cells.get(cell_of(Vector2(at.x, at.z), _tile_metres()), []).size()


## Texels drawn since the start, copies included, to measure how much work walking makes.
func drawn_texels() -> int:
	return _drawn_texels


## The square of the ground that holds `at`.
static func cell_of(at: Vector2, metres: float) -> Vector2i:
	return Vector2i((at / metres).floor())


## The squares touched by a circle.
static func cells_around(at: Vector2, reach: float, metres: float) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	var from := cell_of(at - Vector2.ONE * reach, metres)
	var to := cell_of(at + Vector2.ONE * reach, metres)
	for y in range(from.y, to.y + 1):
		for x in range(from.x, to.x + 1):
			out.append(Vector2i(x, y))
	return out


## The place of a square in the map, which wraps around.
static func slot_of(cell: Vector2i, tiles: int) -> Vector2i:
	return Vector2i(posmod(cell.x, tiles), posmod(cell.y, tiles))


## Texels to draw for a circle: corner and size, on a grid that every smaller copy can halve.
static func texels_around(at: Vector2, reach: float, texel: float) -> Rect2i:
	var step := 1 << (MIPS - 1)
	var from := Vector2i(((at - Vector2.ONE * reach) / texel / step).floor()) * step
	var to := Vector2i(((at + Vector2.ONE * reach) / texel / step).ceil()) * step
	return Rect2i(from, to - from)


## Seconds before a square is worth drawing again: old prints change slowly.
static func patience(age: float) -> float:
	return clampf(age * 0.04, 0.1, 12.0)


## Bytes of the map on the graphics card, copies included.
static func bytes_of_map(texels: int) -> int:
	var out := 0
	for mip in MIPS:
		out += (texels >> mip) * (texels >> mip) * 4
	return out


## A print as the shader reads it.
static func packed(
	one: Print, way: Vector2, size: Vector2, depth: float, kind: int, surface: float, left: bool
) -> PackedByteArray:
	var seed_value := absf(fmod(sin(one.at.x * 12.9898 + one.at.y * 78.233) * 43758.5453, 1.0))
	return (
		PackedFloat32Array(
			[
				one.at.x,
				one.at.y,
				way.x,
				way.y,
				size.x,
				size.y,
				one.born,
				one.life,
				depth,
				-1.0 - kind if left else float(kind),
				surface,
				seed_value,
				NOT_YET,
				NOT_YET,
				0.0,
				0.0
			]
		)
		. to_byte_array()
	)


func _process(delta: float) -> void:
	_clock += delta * haste
	_walk()
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	# The map sits in front of the camera, where the ground is seen.
	var ahead := -camera.global_basis.z
	var middle := Vector2(camera.global_position.x, camera.global_position.z)
	middle += Vector2(ahead.x, ahead.z).limit_length(1.0) * span * 0.25
	var tiles := side / TILE
	var metres := _tile_metres()
	var corner := Vector2i((middle / metres).round()) - Vector2i.ONE * (tiles / 2)
	var window := Rect2i(corner, Vector2i.ONE * tiles)
	_publish(middle, (span - metres) * 0.5)
	_mark_trodden(window)

	var sent := PackedByteArray()
	var orders: Array[PackedInt32Array] = []
	_draw_arrivals(window, orders, sent)
	_draw_fresh(window, orders, sent)
	_draw_aging(window, orders, sent)
	if not orders.is_empty():
		RenderingServer.call_on_render_thread(
			_step.bind(orders, sent, span / side, _clock, press_seconds)
		)


func _walk() -> void:
	_walkers = _walkers.filter(func(w: Dictionary) -> bool: return is_instance_valid(w["node"]))
	for walker in _walkers:
		var at: Vector3 = walker["node"].global_position
		var way: Vector3 = at - walker["at"]
		way.y = 0.0
		var run := way.length()
		if run > 3.0:  # carried elsewhere, not walked
			walker["at"] = at
			continue
		if run < 0.001:
			continue
		walker["at"] = at
		walker["walked"] += run
		var gait: Dictionary = walker["gait"]
		var stride := float(gait["stride"])
		var body := walker["node"] as CharacterBody3D
		if walker["walked"] < stride or (body != null and not body.is_on_floor()):
			continue
		walker["walked"] = fmod(walker["walked"], stride)
		walker["left"] = not walker["left"]
		way /= run
		var side_way := Vector3(-way.z, 0.0, way.x) * (-1.0 if walker["left"] else 1.0)
		var foot := at + side_way * float(gait["side"])
		var surface: int = walker["surface"].call(foot)
		if surface < 0:
			continue
		var size: Vector2 = gait["size"]
		var depth := float(gait["depth"])
		var drag := float(gait.get("drag", 0.0))
		if drag > 0.0:
			var toes := foot + way * size.y * 0.35
			furrow(toes, toes + way * stride * drag, size.x * 0.4, depth * 0.35, surface)
		stamp(foot, way, gait["kind"], size, depth, surface, walker["left"])


func _keep(one: Print) -> void:
	for cell in cells_around(one.at, one.reach, _tile_metres()):
		_trodden_old = _trodden_old or not _cells.has(cell)
		var here: Array = _cells.get_or_add(cell, [])
		if here.size() >= most_in_a_tile:
			var passing := here.find_custom(func(old: Print) -> bool: return old.life > 0.0)
			here.remove_at(maxi(passing, 0))  # the track of a quest stays
		here.append(one)
	_fresh.append(one)
	if one.life <= 0.0:
		return
	_queue.append(one)
	if _queue.size() > most_prints:
		# A few at a time, so that a long walk does not move the whole list at every step.
		for old in _queue.slice(0, most_prints / 16):
			_drop(old)
		_queue = _queue.slice(most_prints / 16)


func _drop(one: Print) -> void:
	for cell in cells_around(one.at, one.reach, _tile_metres()):
		if _cells.has(cell):
			_cells[cell].erase(one)
			if _cells[cell].is_empty():
				_cells.erase(cell)
				_trodden_old = true


## Squares of ground that have just come into the map.
func _draw_arrivals(window: Rect2i, orders: Array[PackedInt32Array], sent: PackedByteArray) -> void:
	if window == _arrived:
		return
	var all := true
	for y in range(window.position.y, window.end.y):
		for x in range(window.position.x, window.end.x):
			var cell := Vector2i(x, y)
			var slot := slot_of(cell, window.size.x)
			if _homes.get(slot) == cell:
				continue
			if _draw_cell(cell, orders, sent):
				_homes[slot] = cell
			else:
				all = false
	if all:
		_arrived = window


## The feet that are sinking now: only the texels they touch.
func _draw_fresh(window: Rect2i, orders: Array[PackedInt32Array], sent: PackedByteArray) -> void:
	var texel := span / side
	var still: Array[Print] = []
	for one in _fresh:
		var here: Array[Print] = []
		var seen := false
		for cell in cells_around(one.at, one.reach, _tile_metres()):
			seen = seen or window.has_point(cell)
			for other: Print in _cells.get(cell, []):
				if other.at.distance_to(one.at) < other.reach + one.reach and not here.has(other):
					here.append(other)
		if not seen:
			continue
		if not _send(texels_around(one.at, one.reach, texel), here, orders, sent):
			still.append(one)
		elif _clock <= one.moves_until:
			still.append(one)
	_fresh = still


## A few squares in turn, so that their prints grow old.
func _draw_aging(window: Rect2i, orders: Array[PackedInt32Array], sent: PackedByteArray) -> void:
	var left := aging_tiles_per_frame
	var count := window.get_area()
	for i in mini(LOOKED_AT, count):
		if left <= 0:
			return
		_next_slot = (_next_slot + 1) % count
		var cell := (
			window.position + Vector2i(_next_slot % window.size.x, _next_slot / window.size.x)
		)
		if not _cells.has(cell):
			continue
		var youngest: Print = _cells[cell].back()
		if _clock - _drawn_at.get(cell, 0.0) < patience(_clock - youngest.born):
			continue
		if _draw_cell(cell, orders, sent):
			left -= 1


func _draw_cell(cell: Vector2i, orders: Array[PackedInt32Array], sent: PackedByteArray) -> bool:
	var here: Array = _cells.get(cell, [])
	# The ones that are gone are drawn once more as nothing and then forgotten.
	var alive := here.filter(
		func(one: Print) -> bool: return one.life <= 0.0 or _clock - one.born < one.life
	)
	if not _send(Rect2i(cell * TILE, Vector2i.ONE * TILE), alive, orders, sent):
		return false
	_drawn_at[cell] = _clock
	if alive.is_empty():
		_cells.erase(cell)
		_trodden_old = true
		_drawn_at.erase(cell)
	elif alive.size() < here.size():
		_cells[cell] = alive
	return true


func _send(
	place: Rect2i, here: Array, orders: Array[PackedInt32Array], sent: PackedByteArray
) -> bool:
	var first := sent.size() / (FLOATS * 4)
	if first + here.size() > MOST_SENT:
		return false  # the next frame will do
	for one: Print in here:
		sent.append_array(one.bytes)
	orders.append(
		PackedInt32Array(
			[place.position.x, place.position.y, place.size.x, place.size.y, first, here.size()]
		)
	)
	for mip in MIPS:
		_drawn_texels += (place.size.x >> mip) * (place.size.y >> mip)
	return true


## Tells the grounds which squares have prints, so that the others cost them nothing to draw.
func _mark_trodden(window: Rect2i) -> void:
	if not _trodden_old and window == _trodden_in:
		return
	_trodden_old = false
	_trodden_in = window
	var now := bits_of(_cells.keys(), window)
	if now == _trodden:
		return
	_trodden = now
	for ground in _grounds:
		_tell(ground, named + "_trodden", now)


## One bit for each square of a map of at most 8 x 8, set where `cells` fall inside the window.
static func bits_of(cells: Array, window: Rect2i) -> Vector2i:
	var words: Array[int] = [0, 0]
	for cell: Vector2i in cells:
		if window.has_point(cell):
			var slot := slot_of(cell, window.size.x)
			var bit := slot.y * window.size.x + slot.x
			if bit < 64:
				words[bit / 32] |= 1 << (bit % 32)
	# The shader reads 32 bits without a sign.
	return Vector2i(words[0], words[1])


func _tile_metres() -> float:
	return span * TILE / side


func _publish(middle: Vector2, reach: float) -> void:
	var towards := Vector3.ZERO
	if _sun != null and is_instance_valid(_sun) and _sun.is_visible_in_tree():
		towards = _sun.global_basis.z
	for ground in _grounds:
		_tell(ground, named + "_window", Vector4(middle.x, middle.y, reach, 1.0 / span))
		_tell(ground, named + "_sun", towards)


func _tell(ground: Object, input: String, value: Variant) -> void:
	if ground is ShaderMaterial:
		(ground as ShaderMaterial).set_shader_parameter(input, value)
	else:
		ground.call("set_shader_param", input, value)


# Everything below runs on the render thread.


func _prepare() -> void:
	var rd := RenderingServer.get_rendering_device()
	if rd == null:
		return
	_shader = rd.shader_create_from_spirv(SHADER.get_spirv())
	_pipeline = rd.compute_pipeline_create(_shader)
	var format := RDTextureFormat.new()
	format.width = side
	format.height = side
	format.mipmaps = MIPS
	format.format = RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM
	format.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	)
	_map = rd.texture_create(format, RDTextureView.new())
	rd.texture_clear(_map, UNTOUCHED, 0, MIPS, 0, 1)
	_prints = rd.storage_buffer_create(MOST_SENT * FLOATS * 4)
	for mip in MIPS:
		var view := rd.texture_create_shared_from_slice(RDTextureView.new(), _map, 0, mip)
		_views.append(view)
		(
			_sets
			. append(
				(
					rd
					. uniform_set_create(
						[
							_uniform(RenderingDevice.UNIFORM_TYPE_IMAGE, 0, view),
							_uniform(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 1, _prints),
						],
						_shader,
						0
					)
				)
			)
		)
	_picture.texture_rd_rid = _map


func _step(
	orders: Array[PackedInt32Array],
	sent: PackedByteArray,
	texel: float,
	now: float,
	pressing: float
) -> void:
	if _sets.is_empty():
		return
	var rd := RenderingServer.get_rendering_device()
	if not sent.is_empty():
		rd.buffer_update(_prints, 0, sent.size(), sent)
	rd.draw_command_begin_label("footprints", Color.SADDLE_BROWN)
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, _pipeline)
	for mip in MIPS:
		rd.compute_list_bind_uniform_set(list, _sets[mip], 0)
		for order in orders:
			var size := Vector2i(order[2] >> mip, order[3] >> mip)
			# Halving shifts the sign bit too, so the squares before zero stay in place.
			var bytes := (
				PackedInt32Array(
					[order[0] >> mip, order[1] >> mip, size.x, size.y, order[4], order[5]]
				)
				. to_byte_array()
			)
			bytes.append_array(
				(
					PackedFloat32Array(
						[texel * (1 << mip), now, pressing, deepest, steepest, WASHES]
					)
					. to_byte_array()
				)
			)
			rd.compute_list_set_push_constant(list, bytes, bytes.size())
			rd.compute_list_dispatch(list, ceili(size.x / 8.0), ceili(size.y / 8.0), 1)
	rd.compute_list_end()
	rd.draw_command_end_label()


func _release() -> void:
	_picture.texture_rd_rid = RID()
	var rd := RenderingServer.get_rendering_device()
	if rd == null:
		return
	for thing: RID in _sets + _views + [_prints, _map, _pipeline, _shader]:
		if thing.is_valid():
			rd.free_rid(thing)
	_sets.clear()
	_views.clear()


func _uniform(kind: RenderingDevice.UniformType, binding: int, thing: RID) -> RDUniform:
	var out := RDUniform.new()
	out.uniform_type = kind
	out.binding = binding
	out.add_id(thing)
	return out
