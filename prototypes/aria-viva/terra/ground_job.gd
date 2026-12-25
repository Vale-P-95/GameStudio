## Works out, away from the main thread, where the air of a land rests: height of the ground (or of
## the water over it), top of what blocks the wind, friction of trunks and crowns, on a grid of
## square cells. It touches no node and no server: only copies of the data, so it can run on a
## worker thread and in a test.
##
## A cell can hold a piece that starts well above the ground: a bridge, an eave, a platform. Air
## runs under it, so it does not count, unless walls or ground close it all around: then it is the
## roof of a house, and the house is full.
extends RefCounted

## What the four bytes of the friction map say.
enum Mark { ROUGH, CROWN, WATER, SPAN }

const NONE := -1.0e9
const NEIGHBOURS: Array[Vector2i] = [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]
## Copies of the terrain: vertices by row from north to south, `columns` in each row.
var heights: PackedFloat32Array
var columns := 0
var spacing := 1.0
## North-west corner of the terrain (x, z), in metres.
var corner := Vector2.ZERO
## Solids: [faces or points of a shape, its place in the world, true for faces].
var solids: Array[Array] = []
## Trunks: x, z, radius, height of the top.
var trunks: Array[Vector4] = []
## Soft plants: x, z, radius of the crown, height of the top.
var plants: Array[Vector4] = []
## Still water: centre x, centre z, half sides, level. An infinite one covers the whole land.
var pools: Array[Dictionary] = []
## Running water: {"points": PackedVector2Array, "width": m, "depth": m}.
var streams: Array[Dictionary] = []
var rules: Dictionary = {}

## Results. The images cover the land and half a window more on every side, so that any window
## is a plain cut of them. `origins` is the north-west corner of each image (x, z).
var near_heights: Image
var near_marks: Image
var far_heights: Image
var far_marks: Image
## The same with the drag of the plants, as HeavyAir wants it: (ground, top, drag, 0), RGBA32F.
var near_flow: Image
var far_flow: Image
var near_origin := Vector2.ZERO
var far_origin := Vector2.ZERO
## Side of the grid of the land in near cells, and what it holds.
var size := Vector2i.ZERO
var ground: PackedFloat32Array
var top: PackedFloat32Array
var done_ms := 0
var closed_cells := 0
var open_cells := 0
## Cells of the brink of a cliff.
var brinks := 0

var _cell := 2.0
var _span_low: PackedFloat32Array
var _span_high: PackedFloat32Array
var _rough: PackedFloat32Array
var _crown: PackedByteArray
var _water: PackedByteArray


## Does all the work. Once back, the results can be read.
func run() -> void:
	var started := Time.get_ticks_msec()
	_cell = float(rules["near"]["cell_m"])
	var rows := heights.size() / columns
	size = Vector2i((Vector2(columns, rows) * spacing / _cell).ceil())
	_lay_ground()
	_fill_water()
	top = ground.duplicate()
	_span_low = _filled(INF)
	_span_high = _filled(NONE)
	_rough = _filled(0.0)
	_crown.resize(ground.size())
	for solid in solids:
		_add_solid(solid[0], solid[1], solid[2])
	_close_roofs()
	_add_trees()
	_pack()
	done_ms = Time.get_ticks_msec() - started


## Height of the drawn ground at a place, blended between the four vertices around it.
func height_at(x: float, z: float) -> float:
	var at := (Vector2(x, z) - corner) / spacing
	var rows := heights.size() / columns
	var ix := clampi(floori(at.x), 0, columns - 2)
	var iz := clampi(floori(at.y), 0, rows - 2)
	var tx := clampf(at.x - ix, 0.0, 1.0)
	var tz := clampf(at.y - iz, 0.0, 1.0)
	var i := iz * columns + ix
	return lerpf(
		lerpf(heights[i], heights[i + 1], tx),
		lerpf(heights[i + columns], heights[i + columns + 1], tx),
		tz
	)


## Index of the cell of a place, or -1 out of the land.
func cell_of(x: float, z: float) -> int:
	var at := Vector2i(((Vector2(x, z) - corner) / _cell).floor())
	if at.x < 0 or at.y < 0 or at.x >= size.x or at.y >= size.y:
		return -1
	return at.y * size.x + at.x


## Friction (frontal area of the trunks per cubic metre of air, 1/m) in a cell.
func rough_at(cell: int) -> float:
	return _rough[cell]


func _filled(value: float) -> PackedFloat32Array:
	var grid := PackedFloat32Array()
	grid.resize(size.x * size.y)
	grid.fill(value)
	return grid


func _lay_ground() -> void:
	ground = _filled(0.0)
	var last := 0.0
	for j in size.y:
		var z := corner.y + (j + 0.5) * _cell
		for i in size.x:
			var height := height_at(corner.x + (i + 0.5) * _cell, z)
			# A hole in the terrain has no height: it takes the one beside it.
			if is_finite(height):
				last = height
			ground[j * size.x + i] = last


func _fill_water() -> void:
	_water.resize(ground.size())
	for pool in pools:
		var level := float(pool["level"])
		var centre: Vector2 = pool["centre"]
		var half: Vector2 = pool["half"]
		for j in size.y:
			for i in size.x:
				var at := corner + Vector2(i + 0.5, j + 0.5) * _cell
				if ((at - centre) / half).length_squared() < 1.0:
					_wet(j * size.x + i, level)
	for stream in streams:
		var line: PackedVector2Array = stream["points"]
		var level := INF
		for k in line.size() - 1:
			var steps := maxi(ceili(line[k].distance_to(line[k + 1]) / (_cell * 0.5)), 1)
			var side := (line[k + 1] - line[k]).normalized().orthogonal()
			for s in steps:
				var at := line[k].lerp(line[k + 1], float(s) / steps)
				# The water of a brook never climbs.
				level = minf(level, height_at(at.x, at.y) + float(stream["depth"]))
				var reach := float(stream["width"]) * 0.5
				var out := -reach
				while out <= reach:
					var spot := at + side * out
					var cell := cell_of(spot.x, spot.y)
					if cell >= 0:
						_wet(cell, level)
					out += _cell * 0.5


func _wet(cell: int, level: float) -> void:
	if ground[cell] < level:
		ground[cell] = level
		_water[cell] = 255


func _add_solid(points: PackedVector3Array, place: Transform3D, faces: bool) -> void:
	var world := place * points
	var low: Dictionary[int, float] = {}
	var high: Dictionary[int, float] = {}
	if faces:
		for i in range(0, world.size() - 2, 3):
			_mark_face(world[i], world[i + 1], world[i + 2], low, high)
	else:
		_mark_hull(world, low, high)
	var min_height := float(rules["obstacles"]["min_height_m"])
	var clearance := float(rules["obstacles"]["clearance_m"])
	for cell in high:
		var up := high[cell]
		if up < ground[cell] + min_height:
			continue
		if low[cell] <= ground[cell] + clearance:
			top[cell] = maxf(top[cell], up)
		else:
			_span_low[cell] = minf(_span_low[cell], low[cell])
			_span_high[cell] = maxf(_span_high[cell], up)


func _mark_face(
	a: Vector3, b: Vector3, c: Vector3, low: Dictionary[int, float], high: Dictionary[int, float]
) -> void:
	var wide := maxf(
		maxf(maxf(a.x, b.x), c.x) - minf(minf(a.x, b.x), c.x),
		maxf(maxf(a.z, b.z), c.z) - minf(minf(a.z, b.z), c.z)
	)
	if wide <= _cell:
		_mark(a, low, high)
		_mark(b, low, high)
		_mark(c, low, high)
		return
	var steps := ceili(wide / (_cell * 0.7))
	for i in steps + 1:
		for j in steps + 1 - i:
			_mark(a + (b - a) * (float(i) / steps) + (c - a) * (float(j) / steps), low, high)


## A convex hull gives its points only: each is joined to the middle, which fills the inside.
func _mark_hull(
	world: PackedVector3Array, low: Dictionary[int, float], high: Dictionary[int, float]
) -> void:
	if world.is_empty():
		return
	var middle := Vector3.ZERO
	var least := INF
	var most := -INF
	for point in world:
		middle += point / world.size()
		least = minf(least, point.y)
		most = maxf(most, point.y)
	for point in world:
		_mark(point, low, high)
		var steps := ceili(Vector2(point.x - middle.x, point.z - middle.z).length() / _cell)
		for i in steps:
			var inside := middle.lerp(point, float(i) / steps)
			_mark(Vector3(inside.x, least, inside.z), low, high)
			_mark(Vector3(inside.x, most, inside.z), low, high)


func _mark(at: Vector3, low: Dictionary[int, float], high: Dictionary[int, float]) -> void:
	var i := floori((at.x - corner.x) / _cell)
	var j := floori((at.z - corner.y) / _cell)
	if i < 0 or j < 0 or i >= size.x or j >= size.y:
		return
	var cell := j * size.x + i
	if not high.has(cell):
		low[cell] = at.y
		high[cell] = at.y
		return
	if at.y < low[cell]:
		low[cell] = at.y
	if at.y > high[cell]:
		high[cell] = at.y


## Raised pieces closed all around are roofs, the others are bridges and eaves.
func _close_roofs() -> void:
	var seen: Dictionary[int, bool] = {}
	var share := float(rules["obstacles"]["closed_share"])
	for first in _span_high.size():
		if _span_high[first] == NONE or seen.has(first):
			continue
		var group: Array[int] = [first]
		seen[first] = true
		var edges := 0
		var shut := 0
		var next := 0
		while next < group.size():
			var cell := group[next]
			next += 1
			var at := Vector2i(cell % size.x, cell / size.x)
			for step in NEIGHBOURS:
				var to := at + step
				if to.x < 0 or to.y < 0 or to.x >= size.x or to.y >= size.y:
					continue
				var beside := to.y * size.x + to.x
				# A wall or a bank that reaches the raised piece leaves no way in.
				if top[beside] >= _span_low[cell] - _cell * 0.5:
					edges += 1
					shut += 1
				elif _span_high[beside] == NONE:
					edges += 1
				elif not seen.has(beside):
					seen[beside] = true
					group.append(beside)
		var closed := edges > 0 and float(shut) / edges >= share
		for cell in group:
			if closed:
				top[cell] = maxf(top[cell], _span_high[cell])
				_span_high[cell] = NONE
		if closed:
			closed_cells += group.size()
		else:
			open_cells += group.size()


## Trunks slow the wind as much as they face it; crowns only tell where leaves are overhead.
func _add_trees() -> void:
	var trees: Dictionary = rules["trees"]
	for trunk in trunks:
		_spread(trunk, trunk.z, 2.0 * trunk.z / (_cell * _cell), false)
		var crown := clampf(
			trunk.z * float(trees["crown_per_trunk"]),
			float(trees["crown_min_m"]),
			float(trees["crown_max_m"])
		)
		_spread(trunk, crown, 0.0, true)
	for plant in plants:
		_spread(plant, plant.z, float(trees["soft_rough_per_m"]), true)


func _spread(at: Vector4, radius: float, rough: float, crown: bool) -> void:
	var cells: Array[int] = []
	var middle := Vector2(at.x, at.y)
	var reach := ceili(radius / _cell)
	for j in range(-reach, reach + 1):
		for i in range(-reach, reach + 1):
			var spot := middle + Vector2(i, j) * _cell
			if spot.distance_to(middle) > radius and (i != 0 or j != 0):
				continue
			var cell := cell_of(spot.x, spot.y)
			# A tree under the land or under a roof stands in no wind.
			if cell >= 0 and at.w > ground[cell]:
				cells.append(cell)
	for cell in cells:
		if crown:
			_crown[cell] = 255
			_rough[cell] = maxf(_rough[cell], rough)
		else:
			_rough[cell] += rough / cells.size()


func _pack() -> void:
	var near: Dictionary = rules["near"]
	var far: Dictionary = rules["far"]
	var pad := int(near["cells"]) / 2
	var wide := size + Vector2i.ONE * pad * 2
	near_origin = corner - Vector2.ONE * pad * _cell
	var pairs := PackedFloat32Array()
	pairs.resize(wide.x * wide.y * 2)
	var marks := PackedByteArray()
	marks.resize(wide.x * wide.y * 4)
	var full := float(rules["rough_full_per_m"])
	for j in wide.y:
		var row := clampi(j - pad, 0, size.y - 1) * size.x
		var inside := j >= pad and j < pad + size.y
		for i in wide.x:
			var cell := row + clampi(i - pad, 0, size.x - 1)
			var to := j * wide.x + i
			# Past the edge the land goes on flat, with nothing on it.
			pairs[to * 2] = ground[cell]
			if not inside or i < pad or i >= pad + size.x:
				pairs[to * 2 + 1] = ground[cell]
				continue
			pairs[to * 2 + 1] = top[cell]
			marks[to * 4 + Mark.ROUGH] = clampi(int(_rough[cell] / full * 255.0), 0, 255)
			marks[to * 4 + Mark.CROWN] = _crown[cell]
			marks[to * 4 + Mark.WATER] = _water[cell]
			marks[to * 4 + Mark.SPAN] = 255 if _span_high[cell] != NONE else 0
	near_heights = Image.create_from_data(
		wide.x, wide.y, false, Image.FORMAT_RGF, pairs.to_byte_array()
	)
	near_marks = Image.create_from_data(wide.x, wide.y, false, Image.FORMAT_RGBA8, marks)
	near_flow = _with_drag(_with_berms(pairs, wide), marks, wide, full)
	_pack_far(int(far["cells"]) / 2, roundi(float(far["cell_m"]) / _cell), full)


## The far grid: the mean of the near cells in each far one. A house in a wide cell lifts the top
## by its share of the cell, so it slows the air and does not wall it off.
func _pack_far(pad: int, ratio: int, full: float) -> void:
	var side := _cell * ratio
	var count := Vector2i((Vector2(size) / ratio).ceil())
	var wide := count + Vector2i.ONE * pad * 2
	far_origin = corner - Vector2.ONE * pad * side
	var means := PackedFloat32Array()
	means.resize(count.x * count.y * 6)
	for j in size.y:
		for i in size.x:
			var cell := j * size.x + i
			var to := (j / ratio * count.x + i / ratio) * 6
			means[to] += ground[cell]
			means[to + 1] += top[cell]
			means[to + 2] += minf(_rough[cell] / full, 1.0) * 255.0
			means[to + 3] += _crown[cell]
			means[to + 4] += _water[cell]
			means[to + 5] += 1.0
	var pairs := PackedFloat32Array()
	pairs.resize(wide.x * wide.y * 2)
	var marks := PackedByteArray()
	marks.resize(wide.x * wide.y * 4)
	for j in wide.y:
		var row := clampi(j - pad, 0, count.y - 1) * count.x
		var inside := j >= pad and j < pad + count.y
		for i in wide.x:
			var from := (row + clampi(i - pad, 0, count.x - 1)) * 6
			var to := j * wide.x + i
			var share := 1.0 / maxf(means[from + 5], 1.0)
			pairs[to * 2] = means[from] * share
			if not inside or i < pad or i >= pad + count.x:
				pairs[to * 2 + 1] = pairs[to * 2]
				continue
			pairs[to * 2 + 1] = means[from + 1] * share
			for k in 3:
				marks[to * 4 + k] = int(means[from + 2 + k] * share)
	far_heights = Image.create_from_data(
		wide.x, wide.y, false, Image.FORMAT_RGF, pairs.to_byte_array()
	)
	far_marks = Image.create_from_data(wide.x, wide.y, false, Image.FORMAT_RGBA8, marks)
	far_flow = _with_drag(pairs, marks, wide, full)


## A cliff is one cell wide on this grid and becomes a steep ramp in the drawing: the fog of the
## plateau that ran down it hung in mid air before the rock. A low bank on the brink holds it.
func _with_berms(pairs: PackedFloat32Array, wide: Vector2i) -> PackedFloat32Array:
	var out := pairs.duplicate()
	var drop := float(rules["cliffs"]["drop_m"])
	var bank := float(rules["cliffs"]["bank_m"])
	for j in range(1, wide.y - 1):
		for i in range(1, wide.x - 1):
			var at := (j * wide.x + i) * 2
			var least := minf(pairs[at - 2], pairs[at + 2])
			least = minf(least, minf(pairs[at - wide.x * 2], pairs[at + wide.x * 2]))
			if pairs[at] - least > drop:
				out[at] += bank
				out[at + 1] += bank
				brinks += 1
	return out


func _with_drag(
	pairs: PackedFloat32Array, marks: PackedByteArray, wide: Vector2i, full: float
) -> Image:
	var out := PackedFloat32Array()
	out.resize(pairs.size() * 2)
	var drag := float(rules["drag_per_rough"]) * full / 255.0
	for i in wide.x * wide.y:
		out[i * 4] = pairs[i * 2]
		out[i * 4 + 1] = pairs[i * 2 + 1]
		out[i * 4 + 2] = marks[i * 4 + Mark.ROUGH] * drag
	return Image.create_from_data(wide.x, wide.y, false, Image.FORMAT_RGBAF, out.to_byte_array())
