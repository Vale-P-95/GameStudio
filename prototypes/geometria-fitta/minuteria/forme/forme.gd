# PROTOTYPE - NOT FOR PRODUCTION
## The shapes of the small things: stones, clods, bark, leaves, twigs, clover.
##
## All the shapes of a family share one net of triangles, and each coarser mesh uses a part of
## the vertices of the finer one. So:
## - the shapes live in one texture (a row each) and one draw call covers all of them;
## - every vertex knows the point of the coarser mesh it must reach (halfway between its two
##   parents): a mesh bends into the next one before the swap, and the swap cannot be seen.
class_name FormeMinute
extends RefCounted

enum Famiglia { SASSI, FOGLIE, RAMETTI, TRIFOGLI, PAGLIA, STELI }

## Texels for a vertex: place and cavity, normal and u, place in the coarser mesh, its normal and v.
const TEXELS := 4
const DOME_SPLITS := 3
## How far below the waist the net of a stone goes (radians from the top).
const DOME_REACH := 2.02
const STEP := 0.004
const MOST_SWELL := 1.3

## Meshes from fine to coarse.
var meshes: Array[ArrayMesh] = []
## First vertex that the coarser mesh does not have, for each mesh.
var newest: PackedInt32Array = []
var shapes: ImageTexture
var triangles: PackedInt32Array = []
## Lowest point of the rim of each shape: how deep a stone may be laid without showing its edge.
var rims: PackedFloat32Array = []

## How much larger each mesh is drawn. A coarser mesh cuts the corners and covers fewer pixels;
## the mean outline of a convex body is a quarter of its surface (Cauchy), so the square root of
## the ratio of the surfaces gives it back.
var swells: PackedFloat32Array = []

var _params := PackedVector2Array()
var _parents: Array[Vector2i] = []
var _part := PackedInt32Array()
var _levels: Array[PackedInt32Array] = []


## Builds a family. `rows` is the number of shapes. The result depends only on the family.
static func crea(famiglia: Famiglia) -> FormeMinute:
	var made := FormeMinute.new()
	match famiglia:
		Famiglia.SASSI:
			made._net_dome()
			made._fill(FormeSassi.RIGHE, FormeSassi.punto, 14)
		Famiglia.FOGLIE:
			made._net_sheets([[16, 4, false, true, true]], [Vector2i(1, 1), Vector2i(2, 2), Vector2i(4, 2), Vector2i(8, 2)])
			made._fill(FormePiante.FOGLIE, FormePiante.foglia, 0)
		Famiglia.RAMETTI:
			made._net_sheets(
				[[8, 6, true, false, true], [4, 6, true, false, true], [4, 6, true, false, true]],
				[Vector2i(1, 1), Vector2i(2, 2), Vector2i(4, 2)]
			)
			made._fill(FormePiante.RAMETTI, FormePiante.rametto, 0)
		Famiglia.TRIFOGLI:
			var sheets := []
			for i in FormePiante.FOGLIOLINE:
				sheets.append([4, 4, false, true, false])
			for i in FormePiante.STELI:
				sheets.append([4, 2, false, false, true])
			made._net_sheets(sheets, [Vector2i(1, 1), Vector2i(2, 2), Vector2i(4, 4)])
			made._fill(FormePiante.TRIFOGLI, FormePiante.trifoglio, 0)
		Famiglia.PAGLIA:
			var stalks := []
			for i in FormePiante.GAMBI:
				stalks.append([4, 4, true, false, true])
			made._net_sheets(stalks, [Vector2i(1, 1), Vector2i(2, 2), Vector2i(4, 2)])
			made._fill(FormePiante.PAGLIE, FormePiante.paglia, 0)
		Famiglia.STELI:
			var parts := []
			for i in FormePiante.CANNE:
				parts.append([4, 4, true, false, true])
			for i in FormePiante.SPIGHE:
				parts.append([4, 4, true, false, true])
			for i in FormePiante.LAME:
				parts.append([4, 2, false, false, true])
			made._net_sheets(parts, [Vector2i(1, 1), Vector2i(2, 2), Vector2i(4, 2)])
			made._fill(FormePiante.CESPI, FormePiante.cespo, 0)
	return made


## Bytes on the card: shapes and meshes.
func bytes() -> int:
	var sum := shapes.get_width() * shapes.get_height() * 16
	for level in _levels.size():
		sum += _levels[level].size() * 2 + _params.size() * 12
	return sum


# Four triangles from the top to the waist, split in four again and again.
func _net_dome() -> void:
	_params = PackedVector2Array([Vector2.ZERO, Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0), Vector2(0, -1)])
	for i in 5:
		_parents.append(Vector2i(i, i))
		_part.append(0)
	var now := PackedInt32Array([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 1])
	var made: Array[PackedInt32Array] = [now]
	var firsts := PackedInt32Array([0])
	for split in DOME_SPLITS:
		var halves: Dictionary[Vector2i, int] = {}
		var next := PackedInt32Array()
		firsts.append(_params.size())
		for t in range(0, now.size(), 3):
			var m := PackedInt32Array()
			for e in 3:
				var a := now[t + e]
				var b := now[t + (e + 1) % 3]
				var key := Vector2i(mini(a, b), maxi(a, b))
				if not halves.has(key):
					halves[key] = _params.size()
					_params.append((_params[a] + _params[b]) * 0.5)
					_parents.append(key)
					_part.append(0)
				m.append(halves[key])
			next.append_array([now[t], m[0], m[2], m[0], now[t + 1], m[1], m[2], m[1], now[t + 2], m[0], m[1], m[2]])
		now = next
		made.append(now)
	made.reverse()
	firsts.reverse()
	_levels = made
	newest = firsts


# Sheets of `long` x `wide` squares; each is [long, wide, closed like a tube, start in one point,
# end in one point]. A coarser level takes one line every `steps`.
func _net_sheets(sheets: Array, steps: Array[Vector2i]) -> void:
	var ids: Dictionary[Vector3i, int] = {}
	for level in range(steps.size() - 1, -1, -1):
		newest.append(_params.size())
		for number in sheets.size():
			var sheet: Array = sheets[number]
			var step := steps[level].min(Vector2i(sheet[0], sheet[1]))
			for i in range(0, sheet[0] + 1, step.x):
				for j in range(0, sheet[1] + 1, step.y):
					var key := Vector3i(number, i, j)
					if ids.has(key):
						continue
					ids[key] = _params.size()
					_params.append(Vector2(float(i) / sheet[0], float(j) / sheet[1]))
					_part.append(number)
					var parents := Vector2i(ids[key], ids[key])
					if level < steps.size() - 1:
						var up := steps[level + 1].min(Vector2i(sheet[0], sheet[1]))
						var low := Vector2i(i - i % up.x, j - j % up.y)
						var high := Vector2i(i if i % up.x == 0 else low.x + up.x, j if j % up.y == 0 else low.y + up.y)
						parents = Vector2i(ids[Vector3i(number, low.x, low.y)], ids[Vector3i(number, high.x, high.y)])
					_parents.append(parents)
	newest.reverse()
	for wide in steps:
		var list := PackedInt32Array()
		for number in sheets.size():
			var sheet: Array = sheets[number]
			var step := wide.min(Vector2i(sheet[0], sheet[1]))
			for i in range(0, sheet[0], step.x):
				for j in range(0, sheet[1], step.y):
					var a := ids[Vector3i(number, i, j)]
					var b := ids[Vector3i(number, i, j + step.y)]
					var c := ids[Vector3i(number, i + step.x, j + step.y)]
					var d := ids[Vector3i(number, i + step.x, j)]
					if not (i == 0 and sheet[3]):
						list.append_array([a, c, b])
					if not (i + step.x == sheet[0] and sheet[4]):
						list.append_array([a, d, c])
		_levels.append(list)


# Computes every shape and packs the meshes. `gather` rounds move the vertices towards the edges
# of the shape, where the surface turns: few triangles on the flat faces, more on the corners.
func _fill(rows: int, point: Callable, gather: int) -> void:
	var count := _params.size()
	var image := Image.create_empty(count * TEXELS, rows, false, Image.FORMAT_RGBAF)
	var near := _neighbours()
	var areas := PackedFloat32Array()
	areas.resize(_levels.size())
	for row in rows:
		var params := _params.duplicate()
		for i in gather:
			params = _gather(params, near, row, point)
		var places := PackedVector3Array()
		var normals := PackedVector3Array()
		for v in count:
			places.append(point.call(row, _part[v], params[v]))
			normals.append(_normal(row, _part[v], params[v], point))
		for level in _levels.size():
			var list := _levels[level]
			for t in range(0, list.size(), 3):
				var a := places[list[t]]
				areas[level] += (places[list[t + 1]] - a).cross(places[list[t + 2]] - a).length()
		var rim := -INF
		for v in count:
			var hollow := 0.0
			for other in near[v]:
				var way := places[other] - places[v]
				hollow += way.dot(normals[v]) / maxf(way.length(), 1e-4)
			hollow /= maxf(near[v].size(), 1)
			var a := _parents[v].x
			var b := _parents[v].y
			var half := (places[a] + places[b]) * 0.5
			var half_normal := (normals[a] + normals[b]).normalized()
			image.set_pixel(v * TEXELS, row, Color(places[v].x, places[v].y, places[v].z, hollow))
			image.set_pixel(v * TEXELS + 1, row, Color(normals[v].x, normals[v].y, normals[v].z, params[v].x))
			image.set_pixel(v * TEXELS + 2, row, Color(half.x, half.y, half.z, hollow))
			image.set_pixel(v * TEXELS + 3, row, Color(half_normal.x, half_normal.y, half_normal.z, params[v].y))
			if gather > 0 and is_equal_approx(absf(_params[v].x) + absf(_params[v].y), 1.0):
				rim = maxf(rim, places[v].y)
		rims.append(rim)
	shapes = ImageTexture.create_from_image(image)
	for area in areas:
		swells.append(clampf(sqrt(areas[0] / area), 1.0, MOST_SWELL))
	for list in _levels:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		var flat := PackedVector3Array()
		flat.resize(count)
		for v in count:
			flat[v] = Vector3(_params[v].x, 0.0, _params[v].y)
		arrays[Mesh.ARRAY_VERTEX] = flat
		arrays[Mesh.ARRAY_INDEX] = list
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		meshes.append(mesh)
		triangles.append(list.size() / 3)


func _normal(row: int, part: int, at: Vector2, point: Callable) -> Vector3:
	var x: Vector3 = point.call(row, part, at + Vector2(STEP, 0)) - point.call(row, part, at - Vector2(STEP, 0))
	var y: Vector3 = point.call(row, part, at + Vector2(0, STEP)) - point.call(row, part, at - Vector2(0, STEP))
	var normal := y.cross(x)
	return normal.normalized() if normal.length() > 1e-9 else Vector3.UP


func _neighbours() -> Array[PackedInt32Array]:
	var near: Array[PackedInt32Array] = []
	for v in _params.size():
		near.append(PackedInt32Array())
	var list := _levels[0]
	for t in range(0, list.size(), 3):
		for e in 3:
			var a := list[t + e]
			for b: int in [list[t + (e + 1) % 3], list[t + (e + 2) % 3]]:
				if not near[a].has(b):
					near[a].append(b)
	return near


func _gather(params: PackedVector2Array, near: Array[PackedInt32Array], row: int, point: Callable) -> PackedVector2Array:
	var normals := PackedVector3Array()
	for v in params.size():
		normals.append(_normal(row, 0, params[v], point))
	var bend := PackedFloat32Array()
	for v in params.size():
		var sum := 0.0
		for other in near[v]:
			sum += 1.0 - normals[v].dot(normals[other])
		bend.append(0.12 + sum / near[v].size())
	var moved := params.duplicate()
	for v in range(1, params.size()):
		if absf(params[v].x) + absf(params[v].y) > 0.999:
			continue
		var sum := Vector2.ZERO
		var total := 0.0
		for other in near[v]:
			sum += params[other] * bend[other]
			total += bend[other]
		moved[v] = params[v].lerp(sum / total, 0.4)
	return moved
