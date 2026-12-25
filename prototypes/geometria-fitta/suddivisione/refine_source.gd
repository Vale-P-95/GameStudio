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
## Two faces that turn more than this (degrees) make a hard edge even if their normals are merged.
const CREASE := 80.0
## Hard lines between flat faces and open borders of flat cards: an octagon (22.5 between tangent
## and chord) becomes round, a hexagon (30) was drawn as a hexagon.
const LINE_FULL := 24.0
const LINE_NONE := 29.0
## The normals at the ends of a hard line part by more than this (cosine, 5 degrees): the face at
## its side is round, so the line is too, up to the wider limits above.
const ROUND_SIDE := 0.9962
## The turn at a corner belongs to the shorter of the two pieces that meet there: a face much
## longer than the bevel at its side is flat. Curvature (or length) of one over the other.
const SHARE_NONE := 0.2
const SHARE_FULL := 0.45
## The same between flat faces, where only the outline speaks: it must be nearly regular.
const EVEN_NONE := 0.6
const EVEN_FULL := 0.85
## At the end of a strip nothing lies beyond to compare with: the turn there may be this many
## times that of the other end. Else the lid of a beam, felt in its normals, bends the whole beam.
const END_MOST := 2.0
## What lies beyond a corner counts as the same skin, even across a hard edge, when its normal is
## within 60 degrees (cosine): a bevel does, the lid of a barrel does not.
const NEXT_FACE := 0.5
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
var colours := PackedColorArray()
var second_uvs := PackedVector2Array()
var has_colours := false
var has_second_uvs := false
## First triangle of every surface, and the end.
var surface_starts := PackedInt32Array()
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
		surface_starts.append(corners.size() / 3)
		if mesh.surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		var arrays := mesh.surface_get_arrays(surface)
		var at: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var way: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var uv := PackedVector2Array()
		if arrays[Mesh.ARRAY_TEX_UV] != null:
			uv = arrays[Mesh.ARRAY_TEX_UV]
		uv.resize(at.size())
		var tone := PackedColorArray()
		if arrays[Mesh.ARRAY_COLOR] != null:
			tone = arrays[Mesh.ARRAY_COLOR]
			has_colours = true
		var uv2 := PackedVector2Array()
		if arrays[Mesh.ARRAY_TEX_UV2] != null:
			uv2 = arrays[Mesh.ARRAY_TEX_UV2]
			has_second_uvs = true
		uv2.resize(at.size())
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
				colours.append(tone[i] if not tone.is_empty() else Color.WHITE)
				second_uvs.append(uv2[i])
				for slot in 4:
					var given: float = side[i * 4 + slot] if not side.is_empty() else [1, 0, 0, 1][slot]
					tangents.append(given)
	count = corners.size() / 3
	surface_starts.append(count)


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
	var faces := PackedVector3Array()
	for t in count:
		faces.append(_face(points[t * 3], points[t * 3 + 1], points[t * 3 + 2]))
	var facing: Array[PackedVector3Array] = []
	facing.resize(places)
	# Corners (triangle * 3 + k) that meet at each place.
	var fans: Array[PackedInt32Array] = []
	fans.resize(places)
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
		fans[w].append(i)
	# Hard edges, and the lines they make.
	var hard: Dictionary[Vector2i, bool] = {}
	var lines: Array[PackedInt32Array] = []
	lines.resize(places)
	for key in edges:
		var sides := edges[key]
		var is_hard := sides.size() != 2
		if not is_hard:
			is_hard = faces[sides[0] / 3].dot(faces[sides[1] / 3]) < cos(deg_to_rad(CREASE))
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
	# Corners of one place that are the same skin: joined by smooth edges.
	var skin := PackedInt32Array(range(corners.size()))
	for key in edges:
		if not hard[key]:
			for w: int in [key.x, key.y]:
				var one := _root(skin, _corner_of(corners, edges[key][0], w))
				skin[one] = _root(skin, _corner_of(corners, edges[key][1], w))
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
		var full := BEND_FULL
		var none := BEND_NONE
		if hard[key]:
			if not _round_side(corners, sides, key):
				full = LINE_FULL
				none = LINE_NONE
			var shares := Vector2.ONE
			for end in 2:
				var here: int = key.x if end == 0 else key.y
				var other: int = key.y if end == 0 else key.x
				ways.append(_line_tangent(place, lines[here], here, other))
				shares[end] = _line_share(place, lines[here], here, other, full == LINE_FULL)
			if full == LINE_FULL:
				shares = Vector2.ONE * minf(shares.x, shares.y)
			ways[0] = ways[0].normalized() * shares.x
			ways[1] = ways[1].normalized() * shares.y
		else:
			var chord := to - from
			var near := _lean(corners, faces, fans[key.x], skin, sides, key.x, chord)
			var far := _lean(corners, faces, fans[key.y], skin, sides, key.y, -chord)
			ways.append(_smooth_tangent(chord, near, far, not lines[key.x].is_empty()))
			ways.append(_smooth_tangent(-chord, far, near, not lines[key.y].is_empty()))
		var first := _bend(to - from, ways[0], full, none)
		var second := _bend(from - to, ways[1], full, none)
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


## True when a face beside the hard edge has normals that turn along it.
func _round_side(corners: PackedInt32Array, sides: PackedInt32Array, key: Vector2i) -> bool:
	for side in sides:
		if _normal_at(corners, side, key.x).dot(_normal_at(corners, side, key.y)) < ROUND_SIDE:
			return true
	return false


## Tangent at `here` towards `other` of the circle through the two neighbours on a hard line.
func _line_tangent(
	place: PackedVector3Array, line: PackedInt32Array, here: int, other: int
) -> Vector3:
	var chord := place[other] - place[here]
	if line.size() != 2:
		return chord
	var back := place[here] - place[line[0] if line[1] == other else line[1]]
	return chord / chord.length_squared() + back / back.length_squared()


## How much of the turn at `here` belongs to the piece towards `other`, from the lengths of the two.
func _line_share(
	place: PackedVector3Array, line: PackedInt32Array, here: int, other: int, flat: bool
) -> float:
	if line.size() != 2:
		return 0.0
	var long := place[other].distance_to(place[here])
	var back := place[here].distance_to(place[line[0] if line[1] == other else line[1]])
	if flat:
		return smoothstep(EVEN_NONE, EVEN_FULL, minf(back, long) / maxf(back, long))
	return smoothstep(SHARE_NONE, SHARE_FULL, back / long)


## How the surface leans at one end of an edge.
class Lean:
	extends RefCounted
	var up := Vector3.ZERO
	## Sine of the angle between chord and tangent: from the normals of the artist, and as much of
	## it as the faces confirm (a flat card lit as a ball is flat).
	var claimed := 0.0
	var sure := 0.0
	## Part of the turn that belongs to this side and not to a bevel beyond the corner.
	var share := 1.0


## Tangent along `chord` on a smooth surface; its length says how much of the turn is to be used.
## Past a border the faces lean to their side and confirm nothing. But an arc leans at both ends:
## there the normals are believed up to END_MOST times the lean of the other end. Else the lid of
## a beam, felt in its normals, bends the whole beam.
func _smooth_tangent(chord: Vector3, here: Lean, there: Lean, border: bool) -> Vector3:
	var lean := here.sure
	if border:
		var most := there.sure * there.share * END_MOST
		lean = clampf(here.claimed, minf(minf(lean, most), 0.0), maxf(maxf(lean, most), 0.0))
	if is_zero_approx(lean):
		return Vector3.ZERO
	var on := chord.normalized()
	var side := (here.up - on * here.up.dot(on)).normalized()
	return (on * sqrt(1.0 - lean * lean) - side * lean) * here.share


func _lean(
	corners: PackedInt32Array,
	faces: PackedVector3Array,
	fan: PackedInt32Array,
	skin: PackedInt32Array,
	sides: PackedInt32Array,
	here: int,
	chord: Vector3
) -> Lean:
	var one := Lean.new()
	var on := chord.normalized()
	one.up = (_normal_at(corners, sides[0], here) + _normal_at(corners, sides[1], here)).normalized()
	one.claimed = one.up.dot(on)
	var built := _true_normal(faces, fan, skin, _corner_of(corners, sides[0], here)).dot(on)
	if one.claimed * built > 0.0:
		one.sure = signf(built) * minf(absf(one.claimed), absf(built))
	# The piece on the other side of the corner, straight on: is the turn its own?
	var back := (one.up * one.claimed - on).normalized()
	var side := back.cross(one.up)
	for corner in fan:
		if normals[corner].dot(one.up) < NEXT_FACE:
			continue
		var p := points[corner / 3 * 3 + (corner % 3 + 1) % 3] - points[corner]
		var q := points[corner / 3 * 3 + (corner % 3 + 2) % 3] - points[corner]
		var p_off := p.dot(side)
		var q_off := q.dot(side)
		if p_off * q_off > 0.0 or is_equal_approx(p_off, q_off):
			continue
		var hit := p.lerp(q, p_off / (p_off - q_off))
		if hit.dot(back) <= 0.0:
			continue
		var beyond := hit.dot(one.up) / hit.length_squared()
		var own := one.claimed / chord.length()
		if own * beyond > 0.0:
			one.share = smoothstep(SHARE_NONE, SHARE_FULL, own / beyond)
		break
	return one


## Mean of the faces of the same skin as `own` around a corner, weighted by their angle.
func _true_normal(
	faces: PackedVector3Array, fan: PackedInt32Array, skin: PackedInt32Array, own: int
) -> Vector3:
	var sum := Vector3.ZERO
	var root := _root(skin, own)
	for corner in fan:
		if _root(skin, corner) == root:
			var t := corner / 3
			var p := points[t * 3 + (corner % 3 + 1) % 3] - points[corner]
			var q := points[t * 3 + (corner % 3 + 2) % 3] - points[corner]
			sum += faces[t] * p.angle_to(q)
	return sum.normalized()


## Control point near the start of `chord`, as a distance from its first third. The length of
## `tangent` is the part of it to keep.
func _bend(chord: Vector3, tangent: Vector3, full: float, none: float) -> Vector3:
	if tangent.length_squared() < 1e-20:
		return Vector3.ZERO
	var way := tangent.normalized()
	var turn := clampf(way.dot(chord.normalized()), -1.0, 1.0)
	if turn <= 0.0:
		return Vector3.ZERO
	var kept := tangent.length() * (1.0 - smoothstep(full, none, rad_to_deg(acos(turn))))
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
	if most == 0.0:
		depths.append(0.0)
		cones.append(_least_turn(t, flat) - 0.05)
		return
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
	var least := _least_turn(t, flat)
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


func _least_turn(t: int, flat: Vector3) -> float:
	var least := 1.0
	for k in 3:
		least = minf(least, flat.dot(normals[t * 3 + k]))
	return least


func _grid(t: int, i: float, j: float) -> Vector3:
	var n := float(CONE_STEPS)
	return point_at(t, Vector3(1.0 - (i + j) / n, i / n, j / n))


## Outwards normal of a triangle with the winding of Godot.
func _face(a: Vector3, b: Vector3, c: Vector3) -> Vector3:
	return (c - a).cross(b - a).normalized()


## Fills the floats and the half floats of the records, as the shaders read them.
func pack(floats: PackedFloat32Array, halves: PackedByteArray) -> void:
	var at := 0
	floats.resize(count * FLOATS)
	var to := 0
	halves.resize(count * HALVES * 2)
	for t in count:
		var uv := [uvs[t * 3], uvs[t * 3 + 1], uvs[t * 3 + 2]]
		var fourth := [uv[0].x, uv[0].y, uv[1].x]
		for k in 3:
			for axis in 3:
				floats[at + k * 4 + axis] = points[t * 3 + k][axis]
			floats[at + k * 4 + 3] = fourth[k]
		floats[at + 12] = uv[1].y
		floats[at + 13] = uv[2].x
		floats[at + 14] = uv[2].y
		floats[at + 15] = flips[t] + seam_edges[t] * 8 + seam_rows[t] * 64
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
## reference the technique is compared with. No height.
func dense(level: int) -> ArrayMesh:
	var n := 1 << level
	var at := PackedVector3Array()
	var way := PackedVector3Array()
	var uv := PackedVector2Array()
	var tone := PackedColorArray()
	var side := PackedFloat32Array()
	var order := PackedInt32Array()
	var mesh := ArrayMesh.new()
	for t in count + 1:
		if t in surface_starts and t > 0 and not order.is_empty():
			var arrays := []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = at
			arrays[Mesh.ARRAY_NORMAL] = way
			arrays[Mesh.ARRAY_TEX_UV] = uv
			arrays[Mesh.ARRAY_TANGENT] = side
			if has_colours:
				arrays[Mesh.ARRAY_COLOR] = tone
			arrays[Mesh.ARRAY_INDEX] = order
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			at = PackedVector3Array()
			way = PackedVector3Array()
			uv = PackedVector2Array()
			tone = PackedColorArray()
			side = PackedFloat32Array()
			order = PackedInt32Array()
		if t == count:
			break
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
				tone.append(
					colours[t * 3] * b.x + colours[t * 3 + 1] * b.y + colours[t * 3 + 2] * b.z
				)
				for slot in 4:
					side.append(
						tangents[t * 12 + slot] * b.x
						+ tangents[t * 12 + 4 + slot] * b.y
						+ tangents[t * 12 + 8 + slot] * b.z
					)
		for j in n:
			for i in n - j:
				var a := start + row[j] + i
				var c := start + row[j + 1] + i
				order.append_array([a, a + 1, c])
				if i + j < n - 1:
					order.append_array([a + 1, c + 1, c])
	return mesh


## The pieces of `mesh` that close on themselves (every edge between an even number of
## triangles), in one mesh: only on these does a hole mean a crack. Null when there is none.
static func closed_parts(mesh: Mesh) -> ArrayMesh:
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
	if lists.is_empty():
		return null
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for root in lists:
		for i in lists[root]:
			tool.set_normal(source.normals[i])
			tool.set_uv(source.uvs[i])
			tool.add_vertex(source.points[i])
	return tool.commit()


static func _root(group: PackedInt32Array, one: int) -> int:
	while group[one] != one:
		one = group[one]
	return one
