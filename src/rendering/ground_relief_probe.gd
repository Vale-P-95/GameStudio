class_name GroundReliefProbe
extends RefCounted
## The relief of GroundRelief worked out by the CPU, for feet and objects: the same rules as
## relief_soil() and painted_relief() of ground_relief.gdshaderinc. What the control map says of a
## square of the land is kept, so a second read of the same metre costs a few microseconds.
## The joint that the shader cuts between two turns of the same slabs is left out: it is narrower
## than a foot.

## Squares of the land that are remembered; past this they are all forgotten.
const MOST_CELLS := 1024
## Squares around Wren that are read before a foot gets there.
const PREPARED := 2
## Cells of the grids from Wren to the border of each: their steps grow with the distance.
const CELLS_IN_SIGHT := GroundRelief.HALF / 2.0
## As in the vertex shader: the texel read is a little finer than the step of the grid.
const FINER := 0.785


## A square between four vertices of the land.
class Cell:
	## Heights and upward part of the normals of its corners: (0, 0), (1, 0), (0, 1), (1, 1).
	var heights := PackedFloat32Array()
	var ups := PackedFloat32Array()
	## The most relief that a corner has left by its slope, and what each has, 0 on steep ground.
	var strength := 0.0
	var firm := PackedFloat32Array()
	## True when a corner blends its textures by slope, so the blend changes inside the square.
	var by_slope := false
	## True when a road may pass here.
	var road := false
	## True when all of it is one texture with one turn: most of the land.
	var single := false
	## Up to two entries per corner: which corner, base or overlay, texture, place of the texture
	## among those of the square, whether it is read or only adds to the share of its texture, from
	## the world to the texture, first entry with the same map.
	var corner := PackedInt32Array()
	var overlay := PackedInt32Array()
	var id := PackedInt32Array()
	var share := PackedInt32Array()
	var read := PackedByteArray()
	var map: Array[Transform2D] = []
	var twin := PackedInt32Array()
	## Blend of each corner, 0 = base, 1 = overlay.
	var over := PackedFloat32Array()
	var by_slope_at := PackedInt32Array()


## Where the rings are centred.
var middle := Vector2.INF

var _coming: Array[Vector2i] = []
var _middle_cell := Vector2i.MAX
var _data: Terrain3DData
var _layers: GroundReliefLayers
var _spacing := 1.0
var _roads: Image
var _scales := PackedFloat32Array()
var _turns := PackedVector2Array()
var _gain := 1.0
var _rut := 0.1
var _swell := 0.0
var _fade := Vector2(14.0, 22.0)
var _march := Vector2(7.0, 12.0)
var _sharpness := 34.0
var _auto_slope := 1.0
## Below this upward part of the normal the terrain takes its textures from the side.
var _side_view := 0.84
var _auto_fall := 0.0
var _auto_control := 0
var _cells: Dictionary[Vector2i, Cell] = {}
var _last: Cell
var _last_at := Vector2i.MAX


## Reads what the shader reads. `values` by name: the settings of GroundRelief ("gain", ...) and the
## parameters of the terrain shader ("blend_sharpness", "_texture_uv_scale_array", ...).
func setup(
	data: Terrain3DData,
	spacing: float,
	layers: GroundReliefLayers,
	values: Dictionary,
	roads: Image
) -> void:
	_data = data
	_spacing = spacing
	_layers = layers
	_roads = roads
	_scales = values["_texture_uv_scale_array"]
	_turns = values["_texture_detile_array"]
	_gain = values.get("gain", 1.0)
	_rut = values.get("rut", 0.1)
	_fade = values.get("fade", Vector2(14.0, 22.0))
	_march = values.get("march", Vector2(7.0, 12.0))
	_swell = float(values.get("swell", 0.35)) * float(values.get("relief", 0.0))
	_sharpness = 60.0 * float(values.get("blend_sharpness", 0.5)) + 4.0
	_auto_slope = values.get("auto_slope", 1.0)
	_side_view = values.get("side_view", 0.84)
	_auto_fall = values.get("auto_height_reduction", 0.0)
	_auto_control = (
		(int(values.get("auto_base_texture", 0)) & 0x1F) << 27
		| (int(values.get("auto_overlay_texture", 1)) & 0x1F) << 22
	)
	forget()


## Moves the middle to Wren, and reads one square of the land around her that is still unknown: a
## new one costs more than all the feet of a frame.
func follow(spot: Vector2) -> void:
	middle = spot
	var here := Vector2i((spot / _spacing).floor())
	if here != _middle_cell:
		_middle_cell = here
		_coming.clear()
		for y in range(-PREPARED, PREPARED + 1):
			for x in range(-PREPARED, PREPARED + 1):
				if not _cells.has(here + Vector2i(x, y)):
					_coming.append(here + Vector2i(x, y))
	while not _coming.is_empty():
		var next: Vector2i = _coming.pop_back()
		if not _cells.has(next):
			_cells[next] = _read(next)
			return


## After a change of the maps of the land.
func forget() -> void:
	_cells.clear()
	_last = null
	_last_at = Vector2i.MAX
	_middle_cell = Vector2i.MAX


## Metres from the smooth ground to the drawn one, full strength and full detail.
func lift(at: Vector2) -> float:
	var cell := _cell_at(at)
	if cell.strength <= 0.0:
		return 0.0
	var soil := _soil(cell, at, 0.0)
	return (soil.x + _painted(cell, at, soil.y)) * _firm(cell, at)


## The same for something that rests on `spot` with a round pad of radius `size`: the highest of
## three points, since a sole lies on the stones and not in the joint between them. A straight
## joint narrower than 1.5 * `size` cannot hold all three. Fades and blurs away from Wren as the
## drawn relief does.
func rest(spot: Vector2, way: Vector2, size: float) -> float:
	var far := spot.distance_to(middle)
	if not far < _fade.y:
		return 0.0
	var cell := _cell_at(spot)
	if cell.strength <= 0.0:
		return 0.0
	var step := 0.0
	if far > _march.x:
		step = far / CELLS_IN_SIGHT * FINER * smoothstep(_march.x, _march.y, far)
	var ahead := way * size
	var back := spot - ahead * 0.5
	var aside := Vector2(-ahead.y, ahead.x) * 0.866
	var first := _soil(cell, spot + ahead, step)
	var second := _soil(_cell_at(back + aside), back + aside, step)
	var third := _soil(_cell_at(back - aside), back - aside, step)
	# The ruts and the hollows are wider than the pad.
	var painted := _painted(cell, spot, (first.y + second.y + third.y) / 3.0)
	var shown := _firm(cell, spot) * (1.0 - smoothstep(_fade.x, _fade.y, far))
	return (maxf(first.x, maxf(second.x, third.x)) + painted) * shown


## x: metres of relief of the textures, y: share of the painted hollows. `step`: metres that one
## read stands for, 0 for all the detail.
func _soil(cell: Cell, at: Vector2, step: float) -> Vector2:
	var count := cell.id.size()
	var ids := cell.id
	if count == 0:
		return Vector2.ZERO
	if cell.single:
		var only := ids[0]
		var there := _layers.height(only, cell.map[0] * at, step * _scales[only])
		return Vector2((there - _layers.level[only]) * _layers.depth[only], _layers.swell[only])
	var part := at / _spacing
	part -= part.floor()
	var weights := [
		(1.0 - part.x) * (1.0 - part.y),
		part.x * (1.0 - part.y),
		(1.0 - part.x) * part.y,
		part.x * part.y
	]
	var over := cell.over
	if cell.by_slope:
		over = _over_by_slope(cell, part)
	var corners := cell.corner
	var places := cell.share
	var shares := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	var parts := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	for i in count:
		var corner := corners[i]
		var blend: float = over[corner] if cell.overlay[i] else 1.0 - over[corner]
		parts[i] = blend
		shares[places[i]] += weights[corner] * blend
	var heights := [-1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0]
	var total := 0.0
	var metres := 0.0
	var swell := 0.0
	for i in count:
		var weight: float = weights[corners[i]]
		var share: float = shares[places[i]]
		if not cell.read[i] or parts[i] <= 0.0 or weight < 0.002 or share < 0.06:
			continue
		var id := ids[i]
		var twin := cell.twin[i]
		var height: float = heights[twin]
		if height < 0.0:
			height = _layers.height(id, cell.map[i] * at, step * _scales[id])
			heights[twin] = height
		var score := weight * pow(weight + share + height, _sharpness)
		total += score
		metres += score * (height - _layers.level[id]) * _layers.depth[id]
		swell += score * _layers.swell[id]
	return Vector2(metres, swell) / total if total > 0.0 else Vector2.ZERO


func _firm(cell: Cell, at: Vector2) -> float:
	return _blend(cell.firm, at / _spacing - (at / _spacing).floor())


func _over_by_slope(cell: Cell, part: Vector2) -> PackedFloat32Array:
	var up := _blend(cell.ups, part)
	var height := _blend(cell.heights, part)
	var blend := clampf(_auto_slope * 2.0 * (up - 1.0) + 1.0 - _auto_fall * 0.01 * height, 0.0, 1.0)
	blend = float(int(blend * 255.0 + 0.5)) / 255.0
	var over := cell.over.duplicate()
	for corner in cell.by_slope_at:
		over[corner] = blend
	return over


func _cell_at(at: Vector2) -> Cell:
	var corner := Vector2i((at / _spacing).floor())
	if corner == _last_at:
		return _last
	var cell: Cell = _cells.get(corner)
	if cell == null:
		if _cells.size() >= MOST_CELLS:
			_cells.clear()
		cell = _read(corner)
		_cells[corner] = cell
	_last = cell
	_last_at = corner
	return cell


func _read(corner: Vector2i) -> Cell:
	var cell := Cell.new()
	var controls := PackedInt64Array()
	for i in 4:
		var spot := Vector3(corner.x + (i & 1), 0.0, corner.y + (i >> 1)) * _spacing
		var height := _data.get_height(spot)
		var up := _data.get_normal(spot).y
		if not is_finite(height) or not is_finite(up):
			# A hole, or the end of the land.
			cell.heights = [NAN, NAN, NAN, NAN]
			cell.strength = 0.0
			return cell
		cell.heights.append(height)
		cell.ups.append(up)
		cell.firm.append(smoothstep(_side_view + 0.005, _side_view + 0.08, up) * _gain)
		cell.strength = maxf(cell.strength, cell.firm[i])
		controls.append(_data.get_control(spot))
	cell.road = _road_near(Vector2(corner) * _spacing)
	if cell.strength <= 0.0:
		return cell
	for i in 4:
		_read_corner(cell, i, corner, controls[i])
	# In a square of one texture each entry has the map of the first.
	cell.single = (
		not cell.id.is_empty() and cell.read[0] == 1 and cell.twin.count(0) == cell.id.size()
	)
	return cell


func _read_corner(cell: Cell, i: int, corner: Vector2i, control: int) -> void:
	var by_slope := control & 1 == 1
	if by_slope:
		cell.by_slope = true
		cell.by_slope_at.append(i)
		control = _auto_control
	var over := float(control >> 14 & 0xFF) / 255.0
	cell.over.append(over)
	var ids: Array[int] = [control >> 27 & 0x1F, control >> 22 & 0x1F]
	var hidden: Array[bool] = [over >= 1.0, over <= 0.0]
	var spot := Vector2(corner.x + (i & 1), corner.y + (i >> 1)) * _spacing
	for k in 2:
		var id := ids[k]
		if (hidden[k] and not by_slope) or id >= _layers.depth.size():
			continue
		var map := _map(spot, control, id)
		var twin := cell.id.size()
		for j in cell.id.size():
			if cell.id[j] == id and cell.map[j] == map:
				twin = j
				break
		var place := cell.id.find(id)
		cell.share.append(cell.id.size() if place < 0 else cell.share[place])
		cell.corner.append(i)
		cell.overlay.append(k)
		cell.id.append(id)
		cell.read.append(1 if k == 0 or id != ids[0] else 0)
		cell.map.append(map)
		cell.twin.append(twin)


## From the world to texture `id`, as the vertex at `corner` turns it.
func _map(corner: Vector2, control: int, id: int) -> Transform2D:
	var size := 0.9 - float(((control >> 7 & 7) + 3) % 8 + 1) * 0.1
	var angle := float(control >> 10 & 0xF) * TAU / 16.0
	# The shader turns by -angle with (cos, sin) and the sign of its rotate_vec2: the same as this.
	var here := Transform2D(angle, Vector2.ZERO).scaled(Vector2.ONE * size * _scales[id])
	if _turns[id] == Vector2.ZERO:
		# Whole tiles aside: every corner reads the same.
		return here.translated(Vector2(-0.5, -0.5))
	var centre := (here * corner + Vector2.ONE * GroundRelief.TILE_HALF).floor()
	var luck := GroundRelief.chance(centre) * 2.0 - 1.0
	var shift := luck * _turns[id].y * TAU - 0.5
	var own := Transform2D(-luck * _turns[id].x * TAU, centre + Vector2(shift, shift))
	return own * here.translated(-centre)


## painted_relief() of the shader: cart ruts, hollows and clods.
func _painted(cell: Cell, at: Vector2, swell: float) -> float:
	var rut := 0.0
	if cell.road:
		var road := _road(at) * 8.0
		if road.g > 1.5:
			var unsteady := noise(at * 0.21) * 0.7 - 0.5 + noise(at * 0.9) * 0.3
			var aside := (road.r - 0.80 + unsteady * 0.62) / 0.22
			rut = exp(-aside * aside) * smoothstep(1.5, 2.0, road.g)
			if rut > 0.001:
				rut *= 0.45 + 0.9 * noise(at * 0.8 + Vector2(3.0, 3.0))
	var hollows := 0.0
	if swell * _swell != 0.0:
		hollows = noise(at * 0.55) * 0.14 + noise(at * 2.3) * 0.045 - 0.0925
	return hollows * _swell * swell - rut * _rut


## The road map between its texels, as the filter of the card reads it.
func _road(at: Vector2) -> Color:
	var last := Vector2i(_roads.get_width() - 1, _roads.get_height() - 1)
	var spot := at + Vector2(_roads.get_width(), _roads.get_height()) * 0.5 - Vector2(0.5, 0.5)
	var from := Vector2i(spot.floor())
	var part := spot - spot.floor()
	var near := _roads.get_pixelv(from.clamp(Vector2i.ZERO, last)).lerp(
		_roads.get_pixelv((from + Vector2i.RIGHT).clamp(Vector2i.ZERO, last)), part.x
	)
	var far := _roads.get_pixelv((from + Vector2i.DOWN).clamp(Vector2i.ZERO, last)).lerp(
		_roads.get_pixelv((from + Vector2i.ONE).clamp(Vector2i.ZERO, last)), part.x
	)
	return near.lerp(far, part.y)


## Whether a texel that reaches the square of the land starting at `from` belongs to a road.
func _road_near(from: Vector2) -> bool:
	if _roads == null:
		return false
	var size := Vector2i(_roads.get_width(), _roads.get_height())
	var spot := from + Vector2(size) * 0.5 - Vector2(0.5, 0.5)
	var first := Vector2i(spot.floor())
	var last := Vector2i((spot + Vector2.ONE * _spacing).floor()) + Vector2i.ONE
	for y in range(first.y, last.y + 1):
		for x in range(first.x, last.x + 1):
			var texel := Vector2i(x, y).clamp(Vector2i.ZERO, size - Vector2i.ONE)
			if _roads.get_pixelv(texel).g * 8.0 > 1.5:
				return true
	return false


static func _blend(four: PackedFloat32Array, part: Vector2) -> float:
	return lerpf(lerpf(four[0], four[1], part.x), lerpf(four[2], four[3], part.x), part.y)


## patch_noise() of ground_patches.gdshaderinc.
static func noise(at: Vector2) -> float:
	var i := at.floor()
	var f := at - i
	f = f * f * (Vector2(3.0, 3.0) - 2.0 * f)
	return lerpf(
		lerpf(_hash(i), _hash(i + Vector2.RIGHT), f.x),
		lerpf(_hash(i + Vector2.DOWN), _hash(i + Vector2.ONE), f.x),
		f.y
	)


static func _hash(at: Vector2) -> float:
	var p := Vector3(at.x, at.y, at.x) * 0.1031
	p -= p.floor()
	var mixed := p.dot(Vector3(p.y, p.z, p.x) + Vector3.ONE * 33.33)
	p += Vector3.ONE * mixed
	return fposmod((p.x + p.y) * p.z, 1.0)
