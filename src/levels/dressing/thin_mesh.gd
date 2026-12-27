## The farthest level of a tree, made from the one before it: one spray of leaves out of three,
## grown to cover the same share of the sky, and a trunk with fewer sides. From far away the
## crown keeps its outline and its density with a third of the triangles, and no new model.
class_name ThinMesh
extends RefCounted

## One spray in this many is kept.
const KEEP_ONE_IN := 3
## Growth of the sprays that stay: a little under the square root of KEEP_ONE_IN, because the
## sprays of a crown overlap.
const GROWTH := 1.6
## The trunk keeps at most this share of its triangles, when the engine can simplify it.
const TRUNK_SHARE := 0.45
## In a plant whose surfaces all count as leaves, a part wider than this share of the whole plant
## that fills more than SOLID of its square is a stone or a pot, not a leaf: it stays as it is.
const WIDE := 0.14
const SOLID := 0.15
## Two sprays wear the same picture of the atlas when the middles of their UV fall in the same
## cell, one of this many a side.
const PICTURES := 8.0
## In `matched` no spray grows by more than this.
const MOST_GROWN := 1.5
## Triangles under which no spray of the levels 1 and 2 is made simpler.
const SIMPLEST: Array[int] = [6, 4]
## A spray is flat when the sum of its faces, taken as vectors, is more than this share of its
## skin: these are enough for it at the levels 1 and 2.
const FLAT := 0.9
const SIMPLEST_FLAT: Array[int] = [2, 4]
## A spray this many times longer than wide grows across only: a plant does not get taller.
const SLENDER := 2.5
## A spray with more than this share of the skin of the plant is a trunk: it stays, and keeps at
## least TRUNK_FACES triangles.
const TRUNK_SKIN := 0.06
const TRUNK_FACES := 16
## A picture that no more sprays than these wear is the flower or the stem of the plant: they stay.
const FEW := 4
## Side of the squares used to tell how much of the view some sprays hide, as a share of the
## plant, and points dropped on their skin for each square of it.
const SQUARE := 0.03
const DROPS := 3.0
## A spray longer than this share of the plant is a stem.
const LONG := 0.3


## A lighter copy of `source`, a tree with its parts in surfaces named "leaves", "bark", "cut".
## `all_leaves`: every surface is made of leaves, whatever its name, but for its stones and pots.
static func of(source: Mesh, all_leaves := false) -> ArrayMesh:
	var thin := ArrayMesh.new()
	for i in source.get_surface_count():
		var paint := source.surface_get_material(i)
		var arrays := source.surface_get_arrays(i)
		if all_leaves or paint != null and paint.resource_name == "leaves":
			arrays = _fewer_sprays(
				arrays, source.get_aabb().size.length() * WIDE if all_leaves else INF
			)
		else:
			arrays[Mesh.ARRAY_INDEX] = _fewer_sides(arrays)
		var kept: int = source.surface_get_format(i) & LevelMeshes.KEPT_FORMAT
		thin.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, kept)
		thin.surface_set_material(i, paint)
	return thin


## A lighter copy of `source`, a small plant, with about as many triangles of leaves as `spoiled`,
## the level of the model it stands in for. Its leaves, stems and flowers get simpler shapes, and
## when that is not enough some go: each picture of the atlas loses the same share, so red tips
## and flowers stay, and those that are left grow by what the others covered. The bark is that of
## `spoiled`. `level`: 1 or 2. `good`: pictures (cells of PICTURES) that `spoiled` has well done:
## their sprays are its own.
static func matched(source: Mesh, spoiled: Mesh, level: int, good: Array = []) -> ArrayMesh:
	var budget := 0
	var thin := ArrayMesh.new()
	for i in spoiled.get_surface_count():
		var arrays := spoiled.surface_get_arrays(i)
		if _is_leaves(spoiled, i):
			budget += arrays[Mesh.ARRAY_INDEX].size() / 3
			var pictures := _by_picture(arrays)
			var kept := PackedInt32Array()
			for picture: Vector2i in good:
				for spray: PackedInt32Array in pictures.get(picture, []):
					kept.append_array(spray)
			budget -= kept.size() / 3
			arrays[Mesh.ARRAY_INDEX] = kept
		if not arrays[Mesh.ARRAY_INDEX].is_empty():
			_add(thin, spoiled, i, arrays)
	for i in source.get_surface_count():
		if not _is_leaves(source, i):
			continue
		var arrays := source.surface_get_arrays(i)
		var pictures := _by_picture(arrays)
		for picture: Vector2i in good:
			pictures.erase(picture)
		if not pictures.is_empty():
			_add(thin, source, i, _within(arrays, pictures, budget, level))
	return thin


static func _is_leaves(mesh: Mesh, surface: int) -> bool:
	var paint := mesh.surface_get_material(surface)
	return paint != null and paint.resource_name == "leaves"


static func _add(thin: ArrayMesh, from: Mesh, surface: int, arrays: Array) -> void:
	var kept: int = from.surface_get_format(surface) & LevelMeshes.KEPT_FORMAT
	thin.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, kept)
	thin.surface_set_material(thin.get_surface_count() - 1, from.surface_get_material(surface))


static func _within(
	arrays: Array, pictures: Dictionary[Vector2i, Array], budget: int, level: int
) -> Array:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var room := AABB(points[arrays[Mesh.ARRAY_INDEX][0]], Vector3.ZERO)
	for v: int in arrays[Mesh.ARRAY_INDEX]:
		room = room.expand(points[v])
	var kept := PackedInt32Array()
	var shapes: Dictionary[int, PackedInt32Array] = {}
	var weights := PackedVector2Array()
	var few := PackedVector2Array()
	var trunk_skin := GradualLevels.area(arrays) * TRUNK_SKIN
	for picture in pictures:
		var sprays: Array = pictures[picture]
		for spray: PackedInt32Array in sprays.duplicate():
			if _skin(points, spray) > trunk_skin:
				kept.append_array(_simpler(points, spray, TRUNK_FACES, shapes))
				sprays.erase(spray)
		for spray: PackedInt32Array in sprays:
			(weights if sprays.size() > FEW else few).append(_weight(points, spray, level))
	budget -= kept.size() / 3
	# Share of its triangles that every spray keeps; past the least they can have, some go.
	var share := 1.0
	while share > 0.02 and _sum(weights, share) + _sum(few, share) > budget:
		share -= 0.02
	budget = maxi(budget - _sum(few, share), 0)
	var stays := minf(float(budget) / maxi(_sum(weights, share), 1), 1.0)
	var groups: Array[Array] = []
	# The same sprays as the eye counts them: what a flat one loses is the empty rim of its picture.
	var views: Array[Array] = []
	var growths := PackedFloat32Array()
	for picture in pictures:
		var stay: Array[PackedInt32Array] = []
		var view: Array[PackedInt32Array] = []
		var best := PackedInt32Array()
		var best_skin := 0.0
		var turn := 0.5
		for spray: PackedInt32Array in pictures[picture]:
			# Out of the neighbours that wear one picture the largest stays.
			var skin := _skin(points, spray)
			turn += stays if pictures[picture].size() > FEW else 1.0
			if skin > best_skin:
				best = spray
				best_skin = skin
			if turn >= 1.0:
				var faces := _least(_weight(points, best, level), share)
				stay.append(_simpler(points, best, faces, shapes))
				view.append(best if _is_flat(points, best) else stay[-1])
				turn -= 1.0
				best_skin = 0.0
		var hidden := _hidden(points, [pictures[picture]], [1.0], room)
		var growth := 1.0
		while growth < MOST_GROWN and _hidden(points, [view], [growth], room) < hidden:
			growth += 0.05
		groups.append(stay)
		views.append(view)
		growths.append(growth)
	# The pictures hide one another: all together they must not hide more than before.
	var whole := _hidden(points, pictures.values(), [], room)
	while Array(growths).max() > 1.0 and _hidden(points, views, growths, room) > whole:
		for i in growths.size():
			growths[i] = maxf(growths[i] - 0.05, 1.0)
	for i in groups.size():
		for spray: PackedInt32Array in groups[i]:
			var move := _growth_of(points, spray, growths[i], room)
			var corners: Dictionary[int, bool] = {}
			for v in spray:
				corners[v] = true
			for v in corners:
				points[v] = move * points[v]
			kept.append_array(spray)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = kept
	return arrays


## The sprays of a surface by the picture of the atlas they wear.
static func _by_picture(arrays: Array) -> Dictionary[Vector2i, Array]:
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var pictures: Dictionary[Vector2i, Array] = {}
	for spray in blades(arrays):
		var low := Vector2.INF
		var high := -Vector2.INF
		for v in spray:
			low = low.min(uvs[v])
			high = high.max(uvs[v])
		var picture := Vector2i(((low + high) * 0.5 * PICTURES).round())
		if not pictures.has(picture):
			pictures[picture] = []
		pictures[picture].append(spray)
	return pictures


## Triangles of a spray, and the least it can have.
static func _weight(points: PackedVector3Array, spray: PackedInt32Array, level: int) -> Vector2:
	var least := SIMPLEST_FLAT if _is_flat(points, spray) else SIMPLEST
	return Vector2(spray.size() / 3, mini(spray.size() / 3, least[level - 1]))


static func _is_flat(points: PackedVector3Array, spray: PackedInt32Array) -> bool:
	var sum := Vector3.ZERO
	for t in range(0, spray.size(), 3):
		var a := points[spray[t]]
		sum += (points[spray[t + 1]] - a).cross(points[spray[t + 2]] - a) * 0.5
	return sum.length() > FLAT * _skin(points, spray)


## Triangles left to a spray.
static func _least(weight: Vector2, share: float) -> int:
	return maxi(roundi(weight.x * share), int(weight.y))


static func _sum(weights: PackedVector2Array, share: float) -> int:
	var sum := 0
	for weight in weights:
		sum += _least(weight, share)
	return sum


## A spray with at most `most` triangles: its corners slide along an edge onto their neighbours,
## where that changes the shape least. The sprays of a plant are copies of a few shapes, bent and
## turned: each shape is worked out once (`shapes`).
static func _simpler(
	points: PackedVector3Array,
	spray: PackedInt32Array,
	most: int,
	shapes: Dictionary[int, PackedInt32Array]
) -> PackedInt32Array:
	if spray.size() <= most * 3:
		return spray
	var own: Dictionary[int, int] = {}
	var list := PackedInt32Array()
	for v in spray:
		if not own.has(v):
			own[v] = own.size()
		list.append(own[v])
	var corners := own.keys()
	var key := hash([list, most])
	if not shapes.has(key):
		var bent := PackedVector3Array()
		for v: int in corners:
			bent.append(points[v])
		var ends := _ends(bent, list)
		while list.size() > most * 3:
			list = _without_a_corner(bent, list, ends)
		shapes[key] = list
	var found := PackedInt32Array()
	for i in shapes[key]:
		found.append(corners[i])
	return found


static func _without_a_corner(
	points: PackedVector3Array, list: PackedInt32Array, ends: PackedInt32Array
) -> PackedInt32Array:
	var fans: Dictionary[int, PackedInt32Array] = {}
	for t in range(0, list.size(), 3):
		for side in 3:
			if not fans.has(list[t + side]):
				fans[list[t + side]] = PackedInt32Array()
			fans[list[t + side]].append(t)
	var least := INF
	var from := list[0]
	var to := list[1]
	for i in list.size():
		if list[i] in ends:
			continue
		for turn: int in [1, 2]:
			var a := list[i]
			var b := list[i - i % 3 + (i + turn) % 3]
			var cost := _harm(points, list, fans[a], a, b)
			if cost < least:
				least = cost
				from = a
				to = b
	var left := PackedInt32Array()
	for t in range(0, list.size(), 3):
		var face := list.slice(t, t + 3)
		if from in face and to in face:
			continue
		for v in face:
			left.append(to if v == from else v)
	return left


## The two corners farthest from one another: a leaf keeps its tip and its foot.
static func _ends(points: PackedVector3Array, spray: PackedInt32Array) -> PackedInt32Array:
	var ends := PackedInt32Array([spray[0], spray[0]])
	for turn in 2:
		for v in spray:
			var far := points[ends[1 - turn]]
			if points[v].distance_to(far) > points[ends[turn]].distance_to(far):
				ends[turn] = v
	return ends


## How much a shape changes when corner `a` slides onto `b`: the volume it sweeps, and the skin
## it loses at the edges.
static func _harm(
	points: PackedVector3Array, list: PackedInt32Array, fan: PackedInt32Array, a: int, b: int
) -> float:
	var way := points[b] - points[a]
	var swept := 0.0
	var before := Vector3.ZERO
	var after := Vector3.ZERO
	for t in fan:
		var p := points[list[t]]
		var q := points[list[t + 1]]
		var r := points[list[t + 2]]
		var face := (q - p).cross(r - p)
		swept += absf(face.dot(way))
		before += face
		p = points[b] if list[t] == a else p
		q = points[b] if list[t + 1] == a else q
		r = points[b] if list[t + 2] == a else r
		after += (q - p).cross(r - p)
	return swept + (after - before).length() * way.length()


## A long stem never grows: it would stand out of the plant. The others stay inside its box.
static func _growth_of(
	points: PackedVector3Array, spray: PackedInt32Array, growth: float, room: AABB
) -> Transform3D:
	var box := AABB(points[spray[0]], Vector3.ZERO)
	for v in spray:
		box = box.expand(points[v])
	if growth == 1.0 or box.size.length() > LONG * room.size.length():
		return Transform3D.IDENTITY
	var ends := _ends(points, spray)
	var long := points[ends[1]] - points[ends[0]]
	var middle := box.get_center()
	if long.length_squared() > SLENDER * _skin(points, spray):
		var axis := long.normalized()
		var across := Basis(
			Vector3.RIGHT * growth + axis * axis.x * (1.0 - growth),
			Vector3.UP * growth + axis * axis.y * (1.0 - growth),
			Vector3.BACK * growth + axis * axis.z * (1.0 - growth)
		)
		return Transform3D(across, middle - across * middle)
	var half := (box.size * growth * 0.5).min(room.size * 0.5)
	var to := middle.clamp(room.position + half, room.end - half)
	return Transform3D(Basis.from_scale(Vector3.ONE * growth), to - middle * growth)


## Squares of the view that groups of sprays hide, each grown by its share of `growths`, seen from
## two sides. A layer of skin lets a third of the view through: most pictures have holes.
static func _hidden(
	points: PackedVector3Array, groups: Array, growths: PackedFloat32Array, room: AABB
) -> float:
	var side := room.size.length() * SQUARE
	var seen: Dictionary[Vector3i, int] = {}
	var drops := 0
	for i in groups.size():
		var growth := growths[i] if not growths.is_empty() else 1.0
		for spray: PackedInt32Array in groups[i]:
			var move := _growth_of(points, spray, growth, room)
			for t in range(0, spray.size(), 3):
				var a := move * points[spray[t]]
				var ab := move * points[spray[t + 1]] - a
				var ac := move * points[spray[t + 2]] - a
				for drop in ceili(ab.cross(ac).length() * 0.5 / (side * side) * DROPS):
					drops += 1
					var u := fposmod(drops * 0.754878, 1.0)
					var v := fposmod(drops * 0.569840, 1.0)
					if u + v > 1.0:
						u = 1.0 - u
						v = 1.0 - v
					var at := (a + ab * u + ac * v - room.position) / side
					var front := Vector3i(int(at.x), int(at.y), -1)
					var flank := Vector3i(-1, int(at.y), int(at.z))
					seen[front] = seen.get(front, 0) + 1
					seen[flank] = seen.get(flank, 0) + 1
	var hidden := 0.0
	for layers: int in seen.values():
		hidden += 1.0 - exp(-layers / DROPS)
	return hidden


static func _skin(points: PackedVector3Array, spray: PackedInt32Array) -> float:
	var skin := 0.0
	for t in range(0, spray.size(), 3):
		var a := points[spray[t]]
		skin += (points[spray[t + 1]] - a).cross(points[spray[t + 2]] - a).length() * 0.5
	return skin


## The blades or sprays of a surface, as index lists: a spray is a group of triangles that share
## vertices.
static func blades(arrays: Array) -> Array[PackedInt32Array]:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var boss := PackedInt32Array(range(points.size()))
	for t in range(0, index.size(), 3):
		var a := _root(boss, index[t])
		boss[_root(boss, index[t + 1])] = a
		boss[_root(boss, index[t + 2])] = _root(boss, a)
	var sprays: Dictionary[int, PackedInt32Array] = {}
	for t in range(0, index.size(), 3):
		var spray := _root(boss, index[t])
		if not sprays.has(spray):
			sprays[spray] = PackedInt32Array()
		sprays[spray].append_array(index.slice(t, t + 3))
	var found: Array[PackedInt32Array] = []
	found.assign(sprays.values())
	return found


static func _fewer_sprays(arrays: Array, wide: float) -> Array:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var kept := PackedInt32Array()
	var turn := 0
	for spray in blades(arrays):
		if _is_solid(points, spray, wide):
			kept.append_array(spray)
			continue
		turn += 1
		if turn % KEEP_ONE_IN != 1:
			continue
		var members: Dictionary[int, bool] = {}
		for v in spray:
			members[v] = true
		var middle := Vector3.ZERO
		for v in members:
			middle += points[v] / members.size()
		for v in members:
			points[v] = middle + (points[v] - middle) * GROWTH
		kept.append_array(spray)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = kept
	return arrays


static func _is_solid(points: PackedVector3Array, spray: PackedInt32Array, wide: float) -> bool:
	var box := AABB(points[spray[0]], Vector3.ZERO)
	var skin := 0.0
	for t in range(0, spray.size(), 3):
		var a := points[spray[t]]
		var b := points[spray[t + 1]]
		var c := points[spray[t + 2]]
		box = box.expand(a).expand(b).expand(c)
		skin += (b - a).cross(c - a).length() * 0.5
	var across := box.size.length()
	return across > wide and skin > SOLID * across * across


static func _root(boss: PackedInt32Array, v: int) -> int:
	while boss[v] != v:
		v = boss[v]
	return v


static func _fewer_sides(arrays: Array) -> PackedInt32Array:
	var whole: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var tool := ImporterMesh.new()
	tool.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	tool.generate_lods(60.0, 25.0, [])
	for i in tool.get_surface_lod_count(0):
		var lighter := tool.get_surface_lod_indices(0, i)
		if not lighter.is_empty() and lighter.size() <= whole.size() * TRUNK_SHARE:
			return lighter
	return whole


## TRIAL, not for the main: the thinner patches as they are today.
static func of_patch(source: Mesh, keep_one_in: int, growth: float) -> ArrayMesh:
	var thin := ArrayMesh.new()
	for i in source.get_surface_count():
		var arrays := _fewer_sprays_today(
			source.surface_get_arrays(i), keep_one_in, Vector3(growth, 1.0, growth)
		)
		thin.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return thin


static func _fewer_sprays_today(
	arrays: Array, keep_one_in := 2, growth := Vector3.ONE * 1.4
) -> Array:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var boss := PackedInt32Array(range(points.size()))
	for t in range(0, index.size(), 3):
		var a := _root(boss, index[t])
		boss[_root(boss, index[t + 1])] = a
		boss[_root(boss, index[t + 2])] = _root(boss, a)
	var sprays: Dictionary[int, PackedInt32Array] = {}
	for t in range(0, index.size(), 3):
		var spray := _root(boss, index[t])
		if not sprays.has(spray):
			sprays[spray] = PackedInt32Array()
		sprays[spray].append_array(index.slice(t, t + 3))
	var kept := PackedInt32Array()
	var turn := 0
	for spray in sprays:
		turn += 1
		if turn % keep_one_in != 1:
			continue
		var members: Dictionary[int, bool] = {}
		for v in sprays[spray]:
			members[v] = true
		var middle := Vector3.ZERO
		for v in members:
			middle += points[v] / members.size()
		for v in members:
			points[v] = middle + (points[v] - middle) * growth
		kept.append_array(sprays[spray])
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_INDEX] = kept
	return arrays
