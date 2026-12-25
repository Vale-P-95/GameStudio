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
