# PROTOTYPE - NOT FOR PRODUCTION
## Sows the roots of the elements on a mesh, in rows, once (at load or offline).
##
## 1. A scalar field `phase` is fitted on the mesh so that its slope follows the wanted direction
##    and grows by one every pitch (least squares over the edges, conjugate gradient).
## 2. The lines where the phase is a whole number are the rows, whatever the shape of the mesh.
## 3. Along each row the roots are spaced by the wanted width; each row starts half a step from the
##    one before, and keeps its count until the width drifts too much, so the tiling stays ordered.
##
## A root is a triangle, a place in it and a direction written along the two edges of the
## triangle: when the skin stretches, place, direction and stretch follow with no further data.
class_name AnchorSeeder
extends RefCounted

const ANCHOR_BYTES := 16
const VERTEX_BYTES := 32
const TRIANGLE_BITS := 24
const MOST_LIFT := 8.0
const SOLVER_STEPS := 400
const SOLVER_END := 1e-7
## A row changes its count when the width is off by more than this.
const COUNT_DRIFT := 0.14
const FEWEST_IN_RING := 5

var count := 0
var vertex_count := 0
var triangle_count := 0
var rows := 0
var solver_steps := 0
## What the card reads. A vertex: place, normal, uv, 4 bones, 4 weights.
var vertices := PackedByteArray()
var indices := PackedByteArray()
var anchors := PackedByteArray()
var uv_low := Vector2.ZERO
var uv_size := Vector2.ONE
## For the flat drawing of the map of the host, at rest: uv of the root, uv along, uv across.
var flat := PackedVector2Array()
## Aspect (width / length) and lift of each element.
var forms := PackedVector2Array()
var longest := 0.0
## Direction of the elements at each vertex of the mesh, unit.
var directions := PackedVector3Array()

var _places: PackedVector3Array
var _normals: PackedVector3Array
var _uvs: PackedVector2Array
var _tris: PackedInt32Array
var _same: PackedInt32Array
var _phase := PackedFloat64Array()
var _random := RandomNumberGenerator.new()
var _spec: ElementSpec
var _sizes: Callable
var _last_rings: Array[Dictionary] = []


## Sows `mesh` (surface 0). `guide(place, normal) -> Vector3` is the wanted direction from root to
## tip; `sizes(place, normal) -> Vector3` gives distance between rows (m), width of an element (m,
## 0 = bare skin) and lift (1 = as the shape says).
static func sow(
	mesh: ArrayMesh, spec: ElementSpec, guide: Callable, sizes: Callable, seed_value := 1
) -> AnchorSeeder:
	var one := AnchorSeeder.new()
	one._spec = spec
	one._sizes = sizes
	one._random.seed = seed_value
	var arrays := mesh.surface_get_arrays(0)
	one._places = arrays[Mesh.ARRAY_VERTEX]
	one._normals = arrays[Mesh.ARRAY_NORMAL]
	one._uvs = arrays[Mesh.ARRAY_TEX_UV]
	one._tris = arrays[Mesh.ARRAY_INDEX]
	one.vertex_count = one._places.size()
	one.triangle_count = one._tris.size() / 3
	one._weld()
	one._fit_phase(guide)
	one._pack_mesh(arrays)
	one._trace_rows()
	return one


## The mesh with the direction of the elements as its tangents (the host shader needs it).
func host_mesh(mesh: ArrayMesh) -> ArrayMesh:
	var arrays := mesh.surface_get_arrays(0)
	var tangents := PackedFloat32Array()
	for way in directions:
		tangents.append_array([way.x, way.y, way.z, 1.0])
	arrays[Mesh.ARRAY_TANGENT] = tangents
	var made := ArrayMesh.new()
	made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return made


## A number from 0 to 1 that depends only on `n`: the same as in select.glsl.
static func chance(n: int) -> float:
	n = (n ^ 61) ^ (n >> 16)
	n = (n * 9) & 0xffffffff
	n ^= n >> 4
	n = (n * 0x27d4eb2d) & 0xffffffff
	n ^= n >> 15
	return float(n & 0xffff) / 65535.0


## Vertices split along the seams of the uv count as one.
func _weld() -> void:
	var first: Dictionary[Vector3i, int] = {}
	_same.resize(vertex_count)
	for i in vertex_count:
		var key := Vector3i((_places[i] * 20000.0).round())
		_same[i] = first.get_or_add(key, i)


func _fit_phase(guide: Callable) -> void:
	var slopes := PackedVector3Array()
	slopes.resize(vertex_count)
	for i in vertex_count:
		var n := _normals[i]
		var way: Vector3 = guide.call(_places[i], n)
		way = (way - n * way.dot(n)).normalized()
		var size: Vector3 = _sizes.call(_places[i], n)
		slopes[i] = way / size.x
	# Edges once, with the climb each should have.
	var known: Dictionary[int, bool] = {}
	var from := PackedInt32Array()
	var to := PackedInt32Array()
	var climb := PackedFloat64Array()
	var weight := PackedFloat64Array()
	for t in range(0, _tris.size(), 3):
		for c in 3:
			var a := _same[_tris[t + c]]
			var b := _same[_tris[t + (c + 1) % 3]]
			if a == b:
				continue
			var key := mini(a, b) * vertex_count + maxi(a, b)
			if known.has(key):
				continue
			known[key] = true
			var edge := _places[b] - _places[a]
			from.append(a)
			to.append(b)
			climb.append((slopes[a] + slopes[b]).dot(edge) * 0.5)
			weight.append(1.0 / maxf(edge.length(), 1e-5))
	_phase = _first_guess(from, to, climb)
	_conjugate_gradient(from, to, climb, weight)
	for i in vertex_count:
		_phase[i] = _phase[_same[i]]
	_direct()


## Sums the climbs walking away from a vertex: nearly right already on simple shapes.
func _first_guess(
	from: PackedInt32Array, to: PackedInt32Array, climb: PackedFloat64Array
) -> PackedFloat64Array:
	var near: Array[PackedInt32Array] = []
	near.resize(vertex_count)
	for e in from.size():
		near[from[e]].append(e)
		near[to[e]].append(e)
	var guess := PackedFloat64Array()
	guess.resize(vertex_count)
	var seen := PackedByteArray()
	seen.resize(vertex_count)
	for start in vertex_count:
		if seen[start] == 1 or _same[start] != start:
			continue
		seen[start] = 1
		var queue := PackedInt32Array([start])
		var head := 0
		while head < queue.size():
			var at := queue[head]
			head += 1
			for e in near[at]:
				var next := to[e] if from[e] == at else from[e]
				if seen[next] == 1:
					continue
				seen[next] = 1
				guess[next] = guess[at] + (climb[e] if from[e] == at else -climb[e])
				queue.append(next)
	return guess


func _conjugate_gradient(
	from: PackedInt32Array, to: PackedInt32Array, climb: PackedFloat64Array, weight: PackedFloat64Array
) -> void:
	var rest := PackedFloat64Array()
	rest.resize(vertex_count)
	for e in from.size():
		var off := weight[e] * (climb[e] - (_phase[to[e]] - _phase[from[e]]))
		rest[to[e]] += off
		rest[from[e]] -= off
	var way := rest.duplicate()
	var size := 0.0
	for i in vertex_count:
		size += rest[i] * rest[i]
	var goal := maxf(size * SOLVER_END, 1e-12)
	for step in SOLVER_STEPS:
		if size < goal:
			break
		solver_steps = step + 1
		var pushed := PackedFloat64Array()
		pushed.resize(vertex_count)
		for e in from.size():
			var flow := weight[e] * (way[to[e]] - way[from[e]])
			pushed[to[e]] += flow
			pushed[from[e]] -= flow
		var along := 0.0
		for i in vertex_count:
			along += way[i] * pushed[i]
		if along <= 0.0:
			break
		var stride := size / along
		var next := 0.0
		for i in vertex_count:
			_phase[i] += stride * way[i]
			rest[i] -= stride * pushed[i]
			next += rest[i] * rest[i]
		var keep := next / size
		size = next
		for i in vertex_count:
			way[i] = rest[i] + keep * way[i]


## The slope of the phase, triangle by triangle, summed on the vertices.
func _direct() -> void:
	directions.resize(vertex_count)
	for t in triangle_count:
		var way := _slope_of(t)
		for c in 3:
			directions[_same[_tris[t * 3 + c]]] += way
	for i in vertex_count:
		var way := directions[_same[i]]
		var n := _normals[i]
		way -= n * way.dot(n)
		directions[i] = way.normalized() if way.length() > 1e-6 else n.cross(Vector3(0.3, 0.5, 0.8)).normalized()


func _slope_of(t: int) -> Vector3:
	var a := _tris[t * 3]
	var b := _tris[t * 3 + 1]
	var c := _tris[t * 3 + 2]
	var both := _along_edges(t, Vector3.ZERO, true, _phase[b] - _phase[a], _phase[c] - _phase[a])
	return (_places[b] - _places[a]) * both.x + (_places[c] - _places[a]) * both.y


## A direction of the plane of the triangle as amounts of its two edges; with `given`, the one
## whose products with the edges are `p` and `q`.
func _along_edges(t: int, way: Vector3, given := false, p := 0.0, q := 0.0) -> Vector2:
	var e1 := _places[_tris[t * 3 + 1]] - _places[_tris[t * 3]]
	var e2 := _places[_tris[t * 3 + 2]] - _places[_tris[t * 3]]
	var g11 := e1.dot(e1)
	var g12 := e1.dot(e2)
	var g22 := e2.dot(e2)
	var det := g11 * g22 - g12 * g12
	if det < 1e-16:
		return Vector2.ZERO
	if not given:
		p = way.dot(e1)
		q = way.dot(e2)
	return Vector2(p * g22 - q * g12, q * g11 - p * g12) / det


func _pack_mesh(arrays: Array) -> void:
	uv_low = _uvs[0]
	var high := _uvs[0]
	for uv in _uvs:
		uv_low = uv_low.min(uv)
		high = high.max(uv)
	uv_size = (high - uv_low).max(Vector2(1e-5, 1e-5))
	var skinned: bool = arrays[Mesh.ARRAY_BONES] != null
	vertices.resize(vertex_count * VERTEX_BYTES)
	for i in vertex_count:
		var at := i * VERTEX_BYTES
		for axis in 3:
			vertices.encode_float(at + axis * 4, _places[i][axis])
		var oct := _normals[i].octahedron_encode()
		vertices.encode_u16(at + 12, roundi(oct.x * 65535.0))
		vertices.encode_u16(at + 14, roundi(oct.y * 65535.0))
		var uv := (_uvs[i] - uv_low) / uv_size
		vertices.encode_u16(at + 16, roundi(uv.x * 65535.0))
		vertices.encode_u16(at + 18, roundi(uv.y * 65535.0))
		for k in 4:
			var bone: int = arrays[Mesh.ARRAY_BONES][i * 4 + k] if skinned else 0
			var share: float = arrays[Mesh.ARRAY_WEIGHTS][i * 4 + k] if skinned else float(k == 0)
			vertices.encode_u8(at + 20 + k, bone)
			vertices.encode_u16(at + 24 + k * 2, roundi(share * 65535.0))
	indices = _tris.to_byte_array()


func _trace_rows() -> void:
	# Pieces of each row: for every triangle crossed, its number and the two crossings.
	var pieces: Dictionary[int, Array] = {}
	for t in triangle_count:
		var f := Vector3(_phase[_tris[t * 3]], _phase[_tris[t * 3 + 1]], _phase[_tris[t * 3 + 2]])
		var low := minf(f.x, minf(f.y, f.z))
		var high := maxf(f.x, maxf(f.y, f.z))
		for k in range(ceili(low), floori(high) + 1):
			var ends: Array = []
			for c in 3:
				var d := (c + 1) % 3
				if (f[c] < k) == (f[d] < k):
					continue
				var part := (k - f[c]) / (f[d] - f[c])
				var inside := Vector3.ZERO
				inside[c] = 1.0 - part
				inside[d] = part
				var a := _same[_tris[t * 3 + c]]
				var b := _same[_tris[t * 3 + d]]
				ends.append([mini(a, b) * vertex_count + maxi(a, b), inside])
			if ends.size() == 2 and ends[0][0] != ends[1][0]:
				if not pieces.has(k):
					pieces[k] = []
				pieces[k].append([t, ends[0], ends[1]])
	var keys := pieces.keys()
	keys.sort()
	rows = keys.size()
	for k: int in keys:
		var rings: Array[Dictionary] = []
		for line: Array in _chains(pieces[k]):
			var ring := _sow_line(line, k)
			if not ring.is_empty():
				rings.append(ring)
		_last_rings = rings


## Joins the pieces of a row end to end: lines of [triangle, place in it at start, at end].
static func _chains(pieces: Array) -> Array:
	var at: Dictionary[int, Array] = {}
	for i in pieces.size():
		for side in [1, 2]:
			at.get_or_add(pieces[i][side][0], []).append(i)
	var used := PackedByteArray()
	used.resize(pieces.size())
	var starts: Array[int] = []
	for key in at:
		if at[key].size() == 1:
			starts.append(at[key][0])
	starts.append_array(range(pieces.size()))
	var lines: Array = []
	for start in starts:
		if used[start] == 1:
			continue
		var line: Array = []
		var here := start
		# A line with a loose end starts from it.
		var enter: int = pieces[start][1][0]
		if at[pieces[start][2][0]].size() == 1:
			enter = pieces[start][2][0]
		var first := enter
		while true:
			used[here] = 1
			var piece: Array = pieces[here]
			var turned: bool = piece[1][0] != enter
			var a: Array = piece[2] if turned else piece[1]
			var b: Array = piece[1] if turned else piece[2]
			line.append([piece[0], a[1], b[1]])
			enter = b[0]
			var next := -1
			for other: int in at[enter]:
				if used[other] == 0:
					next = other
			if next < 0:
				break
			here = next
		lines.append({"line": line, "closed": enter == first and line.size() > 2})
	return lines.map(func(one: Dictionary) -> Array: return [one.line, one.closed])


func _at(t: int, inside: Vector3) -> Vector3:
	return (
		_places[_tris[t * 3]] * inside.x
		+ _places[_tris[t * 3 + 1]] * inside.y
		+ _places[_tris[t * 3 + 2]] * inside.z
	)


func _normal_at(t: int, inside: Vector3) -> Vector3:
	return (
		(
			_normals[_tris[t * 3]] * inside.x
			+ _normals[_tris[t * 3 + 1]] * inside.y
			+ _normals[_tris[t * 3 + 2]] * inside.z
		)
		. normalized()
	)


func _sow_line(chain: Array, row: int) -> Dictionary:
	var line: Array = chain[0]
	var closed: bool = chain[1]
	# The ring of the row before that lies closest tells where to start.
	var here := _at(line[0][0], line[0][1])
	var before: Dictionary = {}
	for ring in _last_rings:
		if before.is_empty() or here.distance_to(ring.start) < here.distance_to(before.start):
			before = ring
	var side := _slope_of(line[0][0]).cross(_normal_at(line[0][0], line[0][1]))
	if (_at(line[0][0], line[0][2]) - here).dot(side) < 0.0:
		line.reverse()
		for piece: Array in line:
			var first: Vector3 = piece[1]
			piece[1] = piece[2]
			piece[2] = first
	if closed:
		var best := 0
		var nearest := INF
		for i in line.size():
			var place := _at(line[i][0], line[i][1])
			# The first ring starts from below, where a seam shows least.
			var off := place.y if before.is_empty() else place.distance_squared_to(before.start)
			if off < nearest:
				nearest = off
				best = i
		line = line.slice(best) + line.slice(0, best)
	# Steps along the row, in widths.
	var steps := PackedFloat64Array([0.0])
	for piece: Array in line:
		var a := _at(piece[0], piece[1])
		var b := _at(piece[0], piece[2])
		var size: Vector3 = _sizes.call((a + b) * 0.5, _normal_at(piece[0], piece[1]))
		steps.append(steps[-1] + (a.distance_to(b) / size.y if size.y > 0.0 else 0.0))
	var total := steps[-1]
	var start := _at(line[0][0], line[0][1])
	var number := roundi(total)
	var shift := 0.5 * posmod(row, 2)
	if closed and not before.is_empty() and absf(before.count - total) < before.count * COUNT_DRIFT:
		number = before.count
	if number < (FEWEST_IN_RING if closed else 1):
		return {}
	var slots := PackedVector2Array()
	if closed or shift == 0.0:
		for i in number:
			slots.append(Vector2((i + 0.25 + shift) / number, 1.0))
		if not closed:
			for i in number:
				slots[i].x = (i + 0.5) / number
	else:
		slots.append(Vector2(0.25 / number, 0.5))
		for i in range(1, number):
			slots.append(Vector2(float(i) / number, 1.0))
		slots.append(Vector2(1.0 - 0.25 / number, 0.5))
	var piece_at := 0
	for slot in slots:
		var goal := fposmod(slot.x, 1.0) * total
		if goal < steps[piece_at]:
			piece_at = 0
		while piece_at < line.size() - 1 and steps[piece_at + 1] < goal:
			piece_at += 1
		var part := inverse_lerp(steps[piece_at], maxf(steps[piece_at + 1], steps[piece_at] + 1e-9), goal)
		var piece: Array = line[piece_at]
		var inside := (piece[1] as Vector3).lerp(piece[2], clampf(part, 0.0, 1.0))
		_plant(piece[0], inside, slot.y * total / number)
	return {"start": start, "count": number}


func _plant(t: int, inside: Vector3, squeeze: float) -> void:
	var place := _at(t, inside)
	var normal := _normal_at(t, inside)
	var size: Vector3 = _sizes.call(place, normal)
	if size.y <= 0.0:
		return
	var slope := _slope_of(t)
	var flat_normal := (
		(_places[_tris[t * 3 + 1]] - _places[_tris[t * 3]])
		. cross(_places[_tris[t * 3 + 2]] - _places[_tris[t * 3]])
		. normalized()
	)
	var jitter := _spec.jitter
	var way := slope.normalized().rotated(flat_normal, _random.randfn(0.0, jitter.y))
	# The real distance between the rows here is what the fitted field gives.
	var length := _spec.overlap / slope.length()
	var width := size.y * squeeze * _spec.width_fill
	var lift := size.z * (1.0 + _random.randf_range(-jitter.z, jitter.z))
	var along := _along_edges(t, way)
	var record := PackedByteArray()
	record.resize(ANCHOR_BYTES)
	record.encode_u32(0, t | (clampi(roundi(lift / MOST_LIFT * 255.0), 0, 255) << TRIANGLE_BITS))
	record.encode_u16(4, clampi(roundi(inside.y * 65535.0), 0, 65535))
	record.encode_u16(6, clampi(roundi(inside.z * 65535.0), 0, 65535))
	record.encode_half(8, along.x)
	record.encode_half(10, along.y)
	record.encode_half(12, length)
	record.encode_half(14, width)
	anchors.append_array(record)
	# The card makes the same difference; it keeps the even length to choose by.
	length *= 1.0 + jitter.x * (chance(count) * 2.0 - 1.0)
	count += 1
	longest = maxf(longest, length)
	var uv0 := _uvs[_tris[t * 3]]
	var uv1 := _uvs[_tris[t * 3 + 1]] - uv0
	var uv2 := _uvs[_tris[t * 3 + 2]] - uv0
	var across := _along_edges(t, flat_normal.cross(way) * signf(flat_normal.dot(normal)))
	flat.append(uv0 + uv1 * inside.y + uv2 * inside.z)
	flat.append((uv1 * along.x + uv2 * along.y) * length)
	flat.append((uv1 * across.x + uv2 * across.y) * width)
	forms.append(Vector2(width / length, lift))
