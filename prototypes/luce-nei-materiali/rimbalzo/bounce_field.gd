# PROTOTYPE - NOT FOR PRODUCTION
## Near things pass their colour to each other: red earth under a white shirt, an ochre wall beside
## it, green light under a crown. PROTOTYPE, not wired to the game.
##
## A map of the land seen from above follows the camera, 64 m wide, a texel every 25 cm: ground,
## walls and roofs, crowns of leaves. From it a compute shader works out, for columns of points
## 50 cm apart and eight heights over the ground, the light that comes back from every direction,
## with walls and roofs in the way. Materials read it with `shaders/bounce_light.gdshaderinc`.
##
## Everything is kept in the world, against a sun of strength 1: turning the camera changes
## nothing, the colour of the sun comes from the light itself and at night there is none.
class_name BounceField
extends Node

const CODE := preload("res://bounce_field.glsl")
## Texels of the map and columns of the field, along one side. Powers of two: they wrap around.
const SIDE := 256
const COLUMNS := 128
const SLICES := 8
## Squares along one side of the map: the smallest piece redone in a frame.
const TILES := 8
const TILE := SIDE / TILES
const COLUMN_TILE := COLUMNS / TILES
const MOST_THINGS := 512
const THING_FLOATS := 16
## Metres from the middle where the field is whole, and where it has given way to the far land.
const FADE_FROM := 0.68
const FADE_TO := 0.9

enum Kind { BOX, CROWN }


class Thing:
	var bounds: Rect2
	var top := 0.0
	var data := PackedFloat32Array()


## Width of the ground that the field covers (m).
@export var span := 64.0
## Squares worked out again in every frame. 64 of them are the whole field.
@export_range(1, 64) var tiles_per_frame := 2
## Directions looked at around each column, and how far (m).
@export var directions := 16
@export var reach := 18.0
## Light of the open sky as the storybook paints it, against the sun: what the ground in the shade
## sends back. Zero for the pure bounce of the sun.
@export var sky_fill := Color(0.32, 0.27, 0.51)
## Surfaces pass on the light the storybook paints them with, not the bare cosine of the sun.
@export var as_painted := true
## Share of it that is left under a roof.
@export_range(0.0, 1.0) var under_roof := 0.25
## Mean colour of the land, for what lies beyond the map (linear).
@export var far_paint := Color(0.17, 0.18, 0.08)
@export var strength := 1.0

var sun: DirectionalLight3D
var around := Texture3DRD.new()
var below := Texture3DRD.new()
var ground := Texture2DRD.new()
## Dispatches, texels of map and columns done since the start: the work it makes.
var work := {"dispatches": 0, "texels": 0, "columns": 0}

var _things: Array[Thing] = []
var _homes: Dictionary[Vector2i, Vector2i] = {}
var _stale: Array[Vector2i] = []
var _next := 0
var _highest := 0.0
var _land_corner := Vector2.ZERO
var _land_metres := 1.0
var _middle := Vector2i(1 << 20, 0)
var _rd: RenderingDevice
var _shaders: Dictionary[StringName, RID] = {}
var _pipelines: Dictionary[StringName, RID] = {}
var _maps: Dictionary[StringName, RID] = {}
var _sets: Dictionary[StringName, RID] = {}
var _frame := RID()
var _buffer := RID()
var _soft := RID()
var _round := RID()
var _hard := RID()


func _init() -> void:
	RenderingServer.call_on_render_thread(_prepare)


func _exit_tree() -> void:
	RenderingServer.global_shader_parameter_set(&"bounce_window", Vector4.ZERO)
	RenderingServer.call_on_render_thread(_release)


## The land: heights (FORMAT_RF, metres) and linear colours (FORMAT_RGBAH), one texel every
## `metres`, from `corner`.
func set_land(heights: Image, colours: Image, corner: Vector2, metres: float) -> void:
	_land_corner = corner
	_land_metres = metres
	RenderingServer.call_on_render_thread(_load_land.bind(heights, colours))


## A wall, a roof, a rock: a box turned by `turn` around the vertical, with its mean linear colour.
func add_box(middle: Vector2, half: Vector2, turn: float, bottom: float, top: float, c: Color) -> void:
	var one := Thing.new()
	one.bounds = _bounds(middle, half, turn)
	one.top = top
	one.data = PackedFloat32Array(
		[
			middle.x, middle.y, half.x, half.y, cos(turn), sin(turn), Kind.BOX, 0.0,
			bottom, top, 0.0, 0.0, c.r, c.g, c.b, 1.0
		]
	)
	_things.append(one)
	_highest = maxf(_highest, top)


## A crown of leaves: an ellipsoid with `density` optical depths per metre (half the area of leaf
## in a cubic metre) and the share of light a leaf sends on, reflected plus let through (linear).
func add_crown(middle: Vector3, radii: Vector3, density: float, leaf: Color) -> void:
	var one := Thing.new()
	var flat := Vector2(middle.x, middle.z)
	one.bounds = _bounds(flat, Vector2(radii.x, radii.z), 0.0)
	one.top = middle.y + radii.y
	one.data = PackedFloat32Array(
		[
			flat.x, flat.y, radii.x, radii.z, 1.0, 0.0, Kind.CROWN, density,
			middle.y - radii.y, one.top, 0.0, 0.0, leaf.r, leaf.g, leaf.b, 1.0
		]
	)
	_things.append(one)
	_highest = maxf(_highest, one.top)


## A thing appeared, moved or fell: its squares are drawn again, first of all.
func touch(place: Rect2) -> void:
	for slot: Vector2i in _homes.keys():
		var square := Rect2(Vector2(_homes[slot]) * _tile_metres(), Vector2.ONE * _tile_metres())
		if square.intersects(place):
			_homes.erase(slot)


## Works out everything at once, `rounds` times: the second adds the light that bounces twice.
func refresh(middle: Vector3, rounds := 2) -> void:
	_homes.clear()
	_place(middle)
	for i in rounds:
		_step(TILES * TILES)


## Takes the map from pictures made by cameras above the land, in place of the list of things.
func adopt(pictures: Array[RID], middle: Vector3, rounds := 2) -> void:
	_place(middle)
	for y in TILES:
		for x in TILES:
			_homes[Vector2i(x, y)] = _cell_in(Vector2i(x, y))
	RenderingServer.call_on_render_thread(_adopt.bind(pictures))
	for i in rounds:
		_step(TILES * TILES)


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or not _maps.has(&"land_height"):
		return
	_place(camera.global_position)
	_step(tiles_per_frame)


## Moves the window by whole squares, so what stays in sight keeps its texels.
func _place(at: Vector3) -> void:
	var metres := _tile_metres()
	var here := Vector2i((Vector2(at.x, at.z) / metres).round()) - Vector2i.ONE * TILES / 2
	if here != _middle:
		_middle = here
	# The fade follows the middle of the window; half a square is kept for its steps.
	var centre := Vector2(at.x, at.z)
	RenderingServer.global_shader_parameter_set(
		&"bounce_window", Vector4(centre.x, centre.y, span * 0.5 - metres * 0.5, 1.0 / span)
	)
	var towards := _to_sun()
	# With the last light of the day the flat shade comes back as it is today.
	var power := strength * (smoothstep(0.0, 0.3, sun.light_energy) if sun != null else 0.0)
	RenderingServer.global_shader_parameter_set(
		&"bounce_sun", Vector4(towards.x, towards.y, towards.z, power)
	)
	RenderingServer.global_shader_parameter_set(&"bounce_far", _far_glow())
	RenderingServer.global_shader_parameter_set(&"bounce_around", around)
	RenderingServer.global_shader_parameter_set(&"bounce_below", below)
	RenderingServer.global_shader_parameter_set(&"bounce_ground", ground)


func _step(squares: int) -> void:
	var sent := PackedFloat32Array()
	var draws: Array[PackedInt32Array] = []
	for y in TILES:
		for x in TILES:
			var slot := Vector2i(x, y)
			var cell := _cell_in(slot)
			if _homes.get(slot) != cell:
				_homes[slot] = cell
				_draw_square(cell, draws, sent)
				_stale.append(slot)
	# New squares first, then all of them in turn: the sun moves slowly.
	var turns: Array[Vector2i] = []
	while turns.size() < squares and not _stale.is_empty():
		turns.append(_stale.pop_front())
	while turns.size() < squares:
		turns.append(Vector2i(_next % TILES, _next / TILES))
		_next = (_next + 1) % (TILES * TILES)
	var cells: Array[Vector2i] = []
	for slot in turns:
		cells.append(_cell_in(slot))
	RenderingServer.call_on_render_thread(_run.bind(_frame_bytes(), sent, draws, cells))


func _draw_square(
	cell: Vector2i, draws: Array[PackedInt32Array], sent: PackedFloat32Array
) -> void:
	var place := Rect2(Vector2(cell) * _tile_metres(), Vector2.ONE * _tile_metres()).grow(0.5)
	var first := sent.size() / THING_FLOATS
	for one in _things:
		if one.bounds.intersects(place) and sent.size() / THING_FLOATS < MOST_THINGS:
			sent.append_array(one.data)
	draws.append(PackedInt32Array([cell.x * TILE, cell.y * TILE, TILE, first,
		sent.size() / THING_FLOATS - first, 0, 0, 0]))


## The square of the land shown by a place of the picture, which wraps around.
func _cell_in(slot: Vector2i) -> Vector2i:
	return _middle + Vector2i(posmod(slot.x - _middle.x, TILES), posmod(slot.y - _middle.y, TILES))


func _tile_metres() -> float:
	return span / TILES


func _to_sun() -> Vector3:
	if sun == null or not sun.is_visible_in_tree() or sun.light_energy <= 0.0:
		return Vector3.ZERO
	return sun.global_basis.z


func _far_glow() -> Color:
	var up := _to_sun().y
	if up <= 0.0:
		return Color.BLACK
	var got := Color(up, up, up) + sky_fill
	if as_painted:
		var level := up * 0.72 + 0.28
		got = sky_fill.lerp(Color(0.955, 0.888, 0.787), smoothstep(0.10, 0.32, level))
		got = got.lerp(Color(1.36, 1.27, 1.10), smoothstep(0.48, 0.78, level))
	return far_paint * got


func _frame_bytes() -> PackedByteArray:
	var towards := _to_sun()
	var lit := 1.0 if towards != Vector3.ZERO else 0.0
	var far := _far_glow()
	var bytes := (
		PackedFloat32Array(
			[
				towards.x, towards.y, towards.z, lit,
				sky_fill.r, sky_fill.g, sky_fill.b, under_roof,
				far.r, far.g, far.b, 1.0 if as_painted else 0.0,
				_land_corner.x, _land_corner.y, _land_metres, _highest,
				span / SIDE, span / COLUMNS, 96.0, reach
			]
		)
		. to_byte_array()
	)
	bytes.append_array(
		PackedInt32Array([_middle.x * TILE, _middle.y * TILE, SIDE, directions]).to_byte_array()
	)
	return bytes


static func _bounds(middle: Vector2, half: Vector2, turn: float) -> Rect2:
	var c := absf(cos(turn))
	var s := absf(sin(turn))
	var wide := Vector2(half.x * c + half.y * s, half.x * s + half.y * c)
	return Rect2(middle - wide, wide * 2.0)


# Everything below runs on the render thread.


func _prepare() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	for name: StringName in [&"draw", &"adopt", &"sun", &"gather"]:
		_shaders[name] = _rd.shader_create_from_spirv(CODE.get_spirv(name))
		_pipelines[name] = _rd.compute_pipeline_create(_shaders[name])
	_hard = _rd.sampler_create(RDSamplerState.new())
	var state := RDSamplerState.new()
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	_soft = _rd.sampler_create(state)
	state.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	_round = _rd.sampler_create(state)
	_frame = _rd.uniform_buffer_create(96)
	_buffer = _rd.storage_buffer_create(MOST_THINGS * THING_FLOATS * 4)
	_maps[&"solids"] = _map(RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT)
	for name: StringName in [&"ground_paint", &"slab_paint", &"crown_paint", &"top_paint"]:
		_maps[name] = _map(RenderingDevice.DATA_FORMAT_R8G8B8A8_UNORM)
	for name: StringName in [&"crowns", &"lit"]:
		_maps[name] = _map(RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT)
	for name: StringName in [&"around", &"below", &"old_around", &"old_below"]:
		_maps[name] = _map(RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, true)
	around.texture_rd_rid = _maps[&"around"]
	below.texture_rd_rid = _maps[&"below"]
	ground.texture_rd_rid = _maps[&"solids"]
	_sets[&"sun"] = _bind_set(&"sun", [_seen(&"solids"), _seen(&"crowns"), _made(&"lit")])
	_sets[&"gather"] = _bind_set(
		&"gather",
		[
			_seen(&"solids"), _seen(&"crowns"), _seen(&"ground_paint"), _seen(&"slab_paint"),
			_seen(&"crown_paint"), _seen(&"lit"), _seen(&"old_around", _round),
			_seen(&"old_below", _round), _made(&"around"), _made(&"below"), _seen(&"top_paint")
		]
	)


func _map(form: RenderingDevice.DataFormat, tall := false) -> RID:
	var format := RDTextureFormat.new()
	format.format = form
	format.width = COLUMNS if tall else SIDE
	format.height = format.width
	if tall:
		format.texture_type = RenderingDevice.TEXTURE_TYPE_3D
		format.depth = SLICES
	format.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
		| RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		| RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	)
	var out := _rd.texture_create(format, RDTextureView.new())
	_rd.texture_clear(out, Color(0, 0, 0, 0), 0, 1, 0, 1)
	return out


func _load_land(heights: Image, colours: Image) -> void:
	if _rd == null:
		return
	for pair: Array in [[&"land_height", heights], [&"land_paint", colours]]:
		var image: Image = pair[1]
		var format := RDTextureFormat.new()
		format.width = image.get_width()
		format.height = image.get_height()
		format.format = (
			RenderingDevice.DATA_FORMAT_R32_SFLOAT
			if image.get_format() == Image.FORMAT_RF
			else RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
		)
		format.usage_bits = (
			RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
		)
		if _maps.has(pair[0]):
			_rd.free_rid(_maps[pair[0]])
		_maps[pair[0]] = _rd.texture_create(format, RDTextureView.new(), [image.get_data()])
	_sets[&"draw"] = _bind_set(
		&"draw",
		[
			_seen(&"land_height", _soft), _seen(&"land_paint", _soft),
			_plain(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, [_buffer]), _made(&"solids"),
			_made(&"ground_paint"), _made(&"slab_paint"), _made(&"crowns"), _made(&"crown_paint"),
			_made(&"top_paint")
		]
	)


func _run(
	frame: PackedByteArray,
	sent: PackedFloat32Array,
	draws: Array[PackedInt32Array],
	cells: Array[Vector2i]
) -> void:
	if _rd == null or not _sets.has(&"draw"):
		return
	_rd.buffer_update(_frame, 0, frame.size(), frame)
	if not sent.is_empty():
		_rd.buffer_update(_buffer, 0, sent.size() * 4, sent.to_byte_array())
	_rd.draw_command_begin_label("bounce", Color.ORANGE)
	if not draws.is_empty():
		var list := _begin(&"draw")
		for order in draws:
			_square(list, order)
		_rd.compute_list_end()
	for pass_name: StringName in [&"sun", &"gather"]:
		var side := TILE if pass_name == &"sun" else COLUMN_TILE
		var list := _begin(pass_name)
		for cell in cells:
			_square(list, PackedInt32Array([cell.x * side, cell.y * side, side, 0, 0, 0, 0, 0]))
		_rd.compute_list_end()
	# The light of this round feeds the next one: it is copied, as a picture cannot be read while
	# it is written. Small: 1 MB each.
	var whole := Vector3(COLUMNS, COLUMNS, SLICES)
	for name: String in ["around", "below"]:
		_rd.texture_copy(
			_maps[StringName(name)], _maps[StringName("old_" + name)], Vector3.ZERO, Vector3.ZERO,
			whole, 0, 0, 0, 0
		)
	_rd.draw_command_end_label()
	work["texels"] += (draws.size() + cells.size()) * TILE * TILE
	work["columns"] += cells.size() * COLUMN_TILE * COLUMN_TILE


func _adopt(pictures: Array[RID]) -> void:
	var uniforms: Array[RDUniform] = []
	for picture in pictures:
		uniforms.append(
			_plain(
				RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE,
				[_hard, RenderingServer.texture_get_rd_texture(picture)]
			)
		)
	uniforms.append_array(
		[_made(&"solids"), _made(&"ground_paint"), _made(&"slab_paint"), _made(&"crowns"), _made(&"top_paint")]
	)
	var uniform_set := _bind_set(&"adopt", uniforms)
	var frame := _frame_bytes()
	_rd.buffer_update(_frame, 0, frame.size(), frame)
	_sets[&"adopt"] = uniform_set
	var list := _begin(&"adopt")
	_square(list, PackedInt32Array([0, 0, SIDE, 0, 0, 0, 0, 0]))
	_rd.compute_list_end()
	_rd.free_rid(uniform_set)
	_sets.erase(&"adopt")


func _begin(pass_name: StringName) -> int:
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, _pipelines[pass_name])
	_rd.compute_list_bind_uniform_set(list, _sets[pass_name], 0)
	return list


func _square(list: int, order: PackedInt32Array) -> void:
	var bytes := order.to_byte_array()
	_rd.compute_list_set_push_constant(list, bytes, bytes.size())
	var groups := ceili(order[2] / 8.0)
	_rd.compute_list_dispatch(list, groups, groups, 1)
	work["dispatches"] += 1


func _seen(name: StringName, sampler := RID()) -> RDUniform:
	return _plain(
		RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE,
		[sampler if sampler.is_valid() else _hard, _maps[name]]
	)


func _made(name: StringName) -> RDUniform:
	return _plain(RenderingDevice.UNIFORM_TYPE_IMAGE, [_maps[name]])


func _plain(kind: RenderingDevice.UniformType, ids: Array) -> RDUniform:
	var out := RDUniform.new()
	out.uniform_type = kind
	for id: RID in ids:
		out.add_id(id)
	return out


## The frame is always the first, the others follow in the order of the shader.
func _bind_set(pass_name: StringName, uniforms: Array) -> RID:
	var all: Array[RDUniform] = [_plain(RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER, [_frame])]
	all.append_array(uniforms)
	for i in all.size():
		all[i].binding = i
	return _rd.uniform_set_create(all, _shaders[pass_name], 0)


## The field as numbers, for the tests: two volumes of four halves each.
func read_back() -> Array[PackedByteArray]:
	var out: Array[PackedByteArray] = []
	for name: StringName in [&"around", &"below"]:
		out.append(_rd.texture_get_data(_maps[name], 0))
	return out


func read_map(name: StringName) -> PackedByteArray:
	return _rd.texture_get_data(_maps[name], 0)


## Bytes on the graphics card.
static func bytes_on_card() -> int:
	return SIDE * SIDE * (16 + 4 * 4 + 2 * 8) + 4 * COLUMNS * COLUMNS * SLICES * 8


func _release() -> void:
	for picture: Variant in [around, below, ground]:
		picture.texture_rd_rid = RID()
	if _rd == null:
		return
	for thing: RID in _sets.values() + _maps.values() + _shaders.values() + [
		_frame, _buffer, _soft, _round, _hard
	]:
		if thing.is_valid():
			_rd.free_rid(thing)
	_sets.clear()
	_maps.clear()
