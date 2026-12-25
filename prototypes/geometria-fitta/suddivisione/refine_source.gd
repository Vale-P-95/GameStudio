## PROTOTYPE - NOT FOR PRODUCTION
## Reads the triangles of a mesh once and works out, per triangle, all that the card needs to
## bend it: control points of the curve of every edge, crack-free push direction of every corner,
## owner of the UVs along a seam. What two triangles share is computed ONCE and copied verbatim
## into both records, so both sides read the same bits.
##
## The curve is a PN triangle (Vlachos 2001) with two changes:
## - the handle is L*2/(3(1+cos a)), a = angle between tangent and chord: the cubic that follows a
##   circle. The classic L*cos(a)/3 falls 11% short on the bulge of an octagon;
## - along a hard edge the tangent comes from the line of hard edges itself (circle through three
##   points), not from the normals: the rim of a barrel becomes round and stays sharp.
class_name RefineSource
extends RefCounted

## Corners nearer than this part of the mesh size are the same point.
const WELD := 1e-5
## Normals of two faces closer than this (cosine, about 8 degrees) make a smooth edge.
const SMOOTH := 0.99
## Between these angles (degrees) of tangent and chord the curve goes back to straight: a cube with
## soft normals (45) must not become a ball, a five-sided branch (36) must become round.
const BEND_FULL := 37.0
const BEND_NONE := 44.0
## A push along the corner of a box is lengthened at most this much.
const MITER_MOST := 2.0
const FLOATS := 16
const HALVES := 48
const SEAM_FLOATS := 20
const CONE_STEPS := 4

var count := 0
## Triangles whose three corners were not three points.
var dropped := 0
var points := PackedVector3Array()
var normals := PackedVector3Array()
var tangents := PackedFloat32Array()
var uvs := PackedVector2Array()
## Six a triangle: edge k has 2k (near its first end in canonical order) and 2k+1.
var bends := PackedVector3Array()
var pushes := PackedVector3Array()
var spacings := PackedFloat32Array()
var deviations := PackedFloat32Array()
var cones := PackedFloat32Array()
var bulges := PackedFloat32Array()
## How far the inside of a triangle goes from flat.
var depths := PackedFloat32Array()
var flips := PackedByteArray()
var seam_edges := PackedByteArray()
## Row in `seams` + 1, or 0.
var seam_rows := PackedInt32Array()
var seams := PackedFloat32Array()
var box := AABB()
var worst := 0.0
var longest := 0.0
var smooth_edges := 0
var hard_edges := 0


## Builds the records of all the surfaces of `mesh`. `top_level` is the finest patch.
static func of(mesh: Mesh, top_level: int) -> RefineSource:
	var source := RefineSource.new()
	source.box = mesh.get_aabb()
	var corners := PackedInt32Array()
	source._gather(mesh, corners)
	source._shape(corners, top_level)
	return source


func _gather(mesh: Mesh, corners: PackedInt32Array) -> void:
	var step := maxf(box.size.length() * WELD, 1e-7)
	var known: Dictionary[Vector3i, int] = {}
	var places := PackedVector3Array()
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var at: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var way: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var uv := PackedVector2Array()
		if arrays[Mesh.ARRAY_TEX_UV] != null:
			uv = arrays[Mesh.ARRAY_TEX_UV]
		uv.resize(at.size())
		var side := PackedFloat32Array()
		if arrays[Mesh.ARRAY_TANGENT] != null:
			side = arrays[Mesh.ARRAY_TANGENT]
		var order := PackedInt32Array()
		if arrays[Mesh.ARRAY_INDEX] != null:
			order = arrays[Mesh.ARRAY_INDEX]
		if order.is_empty():
			order = PackedInt32Array(range(at.size()))
		var weld := PackedInt32Array()
		weld.resize(at.size())
		for i in at.size():
			var key := Vector3i((at[i] / step).round())
			if not known.has(key):
				known[key] = places.size()
				places.append(at[i])
			weld[i] = known[key]
		for t in order.size() / 3:
			var a := weld[order[t * 3]]
			var b := weld[order[t * 3 + 1]]
			var c := weld[order[t * 3 + 2]]
			if a == b or b == c or a == c:
				dropped += 1
				continue
			for k in 3:
				var i := order[t * 3 + k]
				corners.append(weld[i])
				points.append(places[weld[i]])
				normals.append(way[i].normalized())
				uvs.append(uv[i])
				for slot in 4:
					var given: float = side[i * 4 + slot] if not side.is_empty() else [1, 0, 0, 1][slot]
					tangents.append(given)
	count = corners.size() / 3


func _shape(corners: PackedInt32Array, top_level: int) -> void:
	var places := 0
	for one in corners:
		places = maxi(places, one + 1)
	# Every edge once, with the triangles on it (triangle * 3 + side).
	var edges: Dictionary[Vector2i, PackedInt32Array] = {}
	for t in count:
		for k in 3:
			var a := corners[t * 3 + k]
			var b := corners[t * 3 + (k + 1) % 3]
			var key := Vector2i(mini(a, b), maxi(a, b))
			if not edges.has(key):
				edges[key] = PackedInt32Array()
			edges[key].append(t * 3 + k)
	var facing: Array[PackedVector3Array] = []
	facing.resize(places)
	var owner_uv := PackedVector2Array()
	owner_uv.resize(places)
	var mixed_uv := PackedByteArray()
	mixed_uv.resize(places)
	var room := PackedFloat32Array()
	room.resize(places)
	var place := PackedVector3Array()
	place.resize(places)
	for i in corners.size():
		var w := corners[i]
		if facing[w].is_empty():
			owner_uv[w] = uvs[i]
			place[w] = points[i]
		elif not owner_uv[w].is_equal_approx(uvs[i]):
			mixed_uv[w] = 1
		facing[w].append(normals[i])
	# Hard edges, and the lines they make.
	var hard: Dictionary[Vector2i, bool] = {}
	var lines: Array[PackedInt32Array] = []
	lines.resize(places)
	for key in edges:
		var sides := edges[key]
		var is_hard := sides.size() != 2
		if not is_hard:
			for w: int in [key.x, key.y]:
				if _normal_at(corners, sides[0], w).dot(_normal_at(corners, sides[1], w)) < SMOOTH:
					is_hard = true
		hard[key] = is_hard
		if is_hard:
			hard_edges += 1
			lines[key.x].append(key.y)
			lines[key.y].append(key.x)
		else:
			smooth_edges += 1
		var far := place[key.x].distance_to(place[key.y])
		longest = maxf(longest, far)
		var gap := far / (1 << top_level)
		room[key.x] = maxf(room[key.x], gap)
		room[key.y] = maxf(room[key.y], gap)
	var push := PackedVector3Array()
	push.resize(places)
	for w in places:
		push[w] = _miter(facing[w])
	bends.resize(count * 6)
	deviations.resize(count * 3)
	flips.resize(count)
	seam_edges.resize(count)
	seam_rows.resize(count)
	var edge_uv := PackedVector2Array()
	edge_uv.resize(count * 6)
	for key in edges:
		var sides := edges[key]
		var from := place[key.x]
		var to := place[key.y]
		var ways: Array[Vector3] = []
		for end in 2:
			var here: int = key.x if end == 0 else key.y
			var other: int = key.y if end == 0 else key.x
			var chord := (place[other] - place[here])
			if hard[key]:
				ways.append(_line_tangent(place, lines[here], here, other))
			else:
				var up := (
					_normal_at(corners, sides[0], here) + _normal_at(corners, sides[1], here)
				).normalized()
				ways.append(chord - up * chord.dot(up))
		var first := _bend(to - from, ways[0])
		var second := _bend(from - to, ways[1])
		var off := 0.0
		for i in range(1, 16):
			var t := i / 16.0
			off = maxf(off, (first * 3.0 * t * (1 - t) * (1 - t) + second * 3.0 * t * t * (1 - t)).length())
		worst = maxf(worst, off)
		var uv_a := _uv_at(corners, sides[0], key.x)
		var uv_b := _uv_at(corners, sides[0], key.y)
		var seam := false
		for side in sides:
			if not (
				_uv_at(corners, side, key.x).is_equal_approx(uv_a)
				and _uv_at(corners, side, key.y).is_equal_approx(uv_b)
			):
				seam = true
		for side in sides:
			var t := side / 3
			var k := side % 3
			bends[t * 6 + k * 2] = first
			bends[t * 6 + k * 2 + 1] = second
			deviations[side] = off
			edge_uv[t * 6 + k * 2] = uv_a
			edge_uv[t * 6 + k * 2 + 1] = uv_b
			if corners[side] != key.x:
				flips[t] |= 1 << k
			if seam:
				seam_edges[t] |= 1 << k
	for t in count:
		var special := seam_edges[t] != 0
		for k in 3:
			var w := corners[t * 3 + k]
			pushes.append(push[w])
			spacings.append(room[w])
			special = special or mixed_uv[w] != 0
		if special:
			seam_rows[t] = seams.size() / SEAM_FLOATS + 1
			for k in 3:
				var own := owner_uv[corners[t * 3 + k]]
				seams.append_array([own.x, own.y])
			for k in 6:
				seams.append_array([edge_uv[t * 6 + k].x, edge_uv[t * 6 + k].y])
			seams.append_array([0.0, 0.0])
		_bounds(t)


func _normal_at(corners: PackedInt32Array, side: int, w: int) -> Vector3:
	return normals[_corner_of(corners, side, w)]


func _uv_at(corners: PackedInt32Array, side: int, w: int) -> Vector2:
	return uvs[_corner_of(corners, side, w)]


func _corner_of(corners: PackedInt32Array, side: int, w: int) -> int:
	return side if corners[side] == w else side / 3 * 3 + (side % 3 + 1) % 3


## The direction that keeps a push of 1 along the normals of all the faces around a corner.
func _miter(facing: PackedVector3Array) -> Vector3:
	var sum := Vector3.ZERO
	var kinds := PackedVector3Array()
	for one in facing:
		var seen := false
		for other in kinds:
			seen = seen or one.dot(other) > SMOOTH
		if not seen:
			kinds.append(one)
			sum += one
	if sum.length_squared() < 1e-8:
		return facing[0]
	sum = sum.normalized()
	if kinds.size() == 1:
		return sum
	var least := 1.0
	for one in kinds:
		least = minf(least, sum.dot(one))
	return sum * minf(1.0 / maxf(least, 1e-3), MITER_MOST)


## Tangent at `here` towards `other` of the circle through the two neighbours on a hard line.
func _line_tangent(
	place: PackedVector3Array, line: PackedInt32Array, here: int, other: int
) -> Vector3:
	var chord := place[other] - place[here]
	if line.size() != 2:
		return chord
	var back := place[here] - place[line[0] if line[1] == other else line[1]]
	return chord / chord.length_squared() + back / back.length_squared()


## Control point near the start of `chord`, as a distance from its first third.
func _bend(chord: Vector3, tangent: Vector3) -> Vector3:
	if tangent.length_squared() < 1e-20:
		return Vector3.ZERO
	var way := tangent.normalized()
	var turn := clampf(way.dot(chord.normalized()), -1.0, 1.0)
	if turn <= 0.0:
		return Vector3.ZERO
	var kept := 1.0 - smoothstep(BEND_FULL, BEND_NONE, rad_to_deg(acos(turn)))
	return (way * chord.length() * 2.0 / (3.0 * (1.0 + turn)) - chord / 3.0) * kept


## A point of the bent triangle, before any height.
func point_at(t: int, b: Vector3) -> Vector3:
	var at := (
		points[t * 3] * b.x + points[t * 3 + 1] * b.y + points[t * 3 + 2] * b.z
	)
	var middle := Vector3.ZERO
	for k in 3:
		var flip := flips[t] >> k & 1
		var near := bends[t * 6 + k * 2 + flip]
		var far := bends[t * 6 + k * 2 + 1 - flip]
		var u := b[k]
		var v := b[(k + 1) % 3]
		at += near * (3.0 * u * u * v) + far * (3.0 * u * v * v)
		middle += near + far
	return at + middle * (1.5 * b.x * b.y * b.z)


func _bounds(t: int) -> void:
	var flat := _face(points[t * 3], points[t * 3 + 1], points[t * 3 + 2])
	var most := 0.0
	var middle := Vector3.ZERO
	for k in 6:
		most = maxf(most, bends[t * 6 + k].length())
		middle += bends[t * 6 + k]
	bulges.append(maxf(most, middle.length() * 0.25))
	var deepest := 0.0
	for i in range(1, CONE_STEPS * 2):
		for j in range(1, CONE_STEPS * 2 - i):
			var b := Vector3(CONE_STEPS * 2 - i - j, i, j) / (CONE_STEPS * 2.0)
			var level_at := (
				points[t * 3] * b.x + points[t * 3 + 1] * b.y + points[t * 3 + 2] * b.z
			)
			deepest = maxf(deepest, point_at(t, b).distance_to(level_at))
	depths.append(deepest)
	worst = maxf(worst, deepest)
	var least := 1.0
	for k in 3:
		least = minf(least, flat.dot(normals[t * 3 + k]))
	if most > 0.0:
		for i in CONE_STEPS:
			for j in CONE_STEPS - i:
				for up in 2:
					if up == 1 and i + j > CONE_STEPS - 2:
						continue
					var o := Vector2(i + up, j + up)
					var s := -1.0 if up == 1 else 1.0
					var a := _grid(t, o.x, o.y)
					var b := _grid(t, o.x + s, o.y)
					var c := _grid(t, o.x, o.y + s)
					least = minf(least, flat.dot(_face(a, b, c)))
	# A little wider: the cone was sampled.
	cones.append(maxf(least - 0.05, -1.0))


func _grid(t: int, i: float, j: float) -> Vector3:
	var n := float(CONE_STEPS)
	return point_at(t, Vector3(1.0 - (i + j) / n, i / n, j / n))


## Outwards normal of a triangle with the winding of Godot.
func _face(a: Vector3, b: Vector3, c: Vector3) -> Vector3:
	return (c - a).cross(b - a).normalized()


## Appends the floats and the half floats of the records, as the shaders read them. `seam_start`:
## rows already in the seam table.
func pack(floats: PackedFloat32Array, halves: PackedByteArray, seam_start: int) -> void:
	var at := floats.size()
	floats.resize(at + count * FLOATS)
	var to := halves.size()
	halves.resize(to + count * HALVES * 2)
	for t in count:
		var row := seam_rows[t] + seam_start if seam_rows[t] > 0 else 0
		var uv := [uvs[t * 3], uvs[t * 3 + 1], uvs[t * 3 + 2]]
		var fourth := [uv[0].x, uv[0].y, uv[1].x]
		for k in 3:
			for axis in 3:
				floats[at + k * 4 + axis] = points[t * 3 + k][axis]
			floats[at + k * 4 + 3] = fourth[k]
		floats[at + 12] = uv[1].y
		floats[at + 13] = uv[2].x
		floats[at + 14] = uv[2].y
		floats[at + 15] = flips[t] + seam_edges[t] * 8 + row * 64
		at += FLOATS
		var h := PackedFloat32Array()
		for k in 6:
			_add3(h, bends[t * 6 + k])
		for k in 3:
			_add2(h, _oct(normals[t * 3 + k]))
		for k in 3:
			_add3(h, pushes[t * 3 + k])
			h.append(spacings[t * 3 + k])
		for k in 3:
			var c := (t * 3 + k) * 4
			var way := _oct(Vector3(tangents[c], tangents[c + 1], tangents[c + 2]).normalized())
			way.y = maxf(way.y * 0.5 + 0.5, 0.001) * signf(tangents[c + 3])
			_add2(h, way)
		for k in 3:
			h.append(deviations[t * 3 + k])
		h.append(cones[t])
		h.append(bulges[t])
		h.append(depths[t])
		for value in h:
			halves.encode_half(to, value)
			to += 2


func _add3(list: PackedFloat32Array, v: Vector3) -> void:
	list.append(v.x)
	list.append(v.y)
	list.append(v.z)


func _add2(list: PackedFloat32Array, v: Vector2) -> void:
	list.append(v.x)
	list.append(v.y)


func _oct(n: Vector3) -> Vector2:
	var sum := absf(n.x) + absf(n.y) + absf(n.z)
	var flat := Vector2(n.x, n.y) / maxf(sum, 1e-9)
	if n.z < 0.0:
		var sx := 1.0 if flat.x >= 0.0 else -1.0
		var sy := 1.0 if flat.y >= 0.0 else -1.0
		flat = Vector2((1.0 - absf(flat.y)) * sx, (1.0 - absf(flat.x)) * sy)
	return flat


## The whole mesh with every triangle cut in 4^level, worked out here and not on the card: the
## reference the technique is compared with. `height` (uv, point, lod) may be an empty Callable.
func dense(level: int) -> ArrayMesh:
	var n := 1 << level
	var at := PackedVector3Array()
	var way := PackedVector3Array()
	var uv := PackedVector2Array()
	var order := PackedInt32Array()
	for t in count:
		var start := at.size()
		var row := PackedInt32Array()
		for j in n + 1:
			row.append(at.size() - start)
			for i in n + 1 - j:
				var b := Vector3(float(n - i - j) / n, float(i) / n, float(j) / n)
				at.append(point_at(t, b))
				way.append(
					(normals[t * 3] * b.x + normals[t * 3 + 1] * b.y + normals[t * 3 + 2] * b.z)
					. normalized()
				)
				uv.append(uvs[t * 3] * b.x + uvs[t * 3 + 1] * b.y + uvs[t * 3 + 2] * b.z)
		for j in n:
			for i in n - j:
				var a := start + row[j] + i
				var c := start + row[j + 1] + i
				order.append_array([a, a + 1, c])
				if i + j < n - 1:
					order.append_array([a + 1, c + 1, c])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at
	arrays[Mesh.ARRAY_NORMAL] = way
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## The pieces of `mesh` that close on themselves (every edge between an even number of
## triangles), one mesh each: only on these does a hole mean a crack.
static func closed_parts(mesh: Mesh) -> Array[ArrayMesh]:
	var source := RefineSource.new()
	source.box = mesh.get_aabb()
	var corners := PackedInt32Array()
	source._gather(mesh, corners)
	var group := PackedInt32Array(range(corners.size()))
	var sides: Dictionary[Vector2i, int] = {}
	for t in source.count:
		for k in 3:
			var a := corners[t * 3 + k]
			var b := corners[t * 3 + (k + 1) % 3]
			var key := Vector2i(mini(a, b), maxi(a, b))
			sides[key] = sides.get(key, 0) + 1
			group[_root(group, a)] = _root(group, b)
	var open: Dictionary[int, bool] = {}
	for key in sides:
		if sides[key] % 2 == 1:
			open[_root(group, key.x)] = true
	var lists: Dictionary[int, PackedInt32Array] = {}
	for i in corners.size():
		var root := _root(group, corners[i])
		if not open.has(root):
			lists[root] = lists.get(root, PackedInt32Array())
			lists[root].append(i)
	var parts: Array[ArrayMesh] = []
	for root in lists:
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in lists[root]:
			tool.set_normal(source.normals[i])
			tool.set_uv(source.uvs[i])
			tool.add_vertex(source.points[i])
		parts.append(tool.commit())
	return parts


static func _root(group: PackedInt32Array, one: int) -> int:
	while group[one] != one:
		one = group[one]
	return one
