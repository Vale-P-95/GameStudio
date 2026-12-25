# PROTOTYPE - NOT FOR PRODUCTION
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


## A lighter copy of `source`, a tree with its parts in surfaces named "leaves", "bark", "cut".
static func of(source: Mesh) -> ArrayMesh:
	var thin := ArrayMesh.new()
	for i in source.get_surface_count():
		var paint := source.surface_get_material(i)
		var arrays := source.surface_get_arrays(i)
		if paint != null and paint.resource_name == "leaves":
			arrays = _fewer_sprays(arrays)
		else:
			arrays[Mesh.ARRAY_INDEX] = _fewer_sides(arrays)
		thin.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		thin.surface_set_material(i, paint)
	return thin


## A lighter patch of grass, leaves or flowers: one blade in `keep_one_in`, wider by `growth` but
## no taller. The blades that stay are those of `source`, so nothing moves at the switch.
static func of_patch(source: Mesh, keep_one_in: int, growth: float) -> ArrayMesh:
	var thin := ArrayMesh.new()
	for i in source.get_surface_count():
		var arrays := _fewer_sprays(
			source.surface_get_arrays(i), keep_one_in, Vector3(growth, 1.0, growth)
		)
		thin.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return thin


## A spray is a group of triangles that share vertices.
static func _fewer_sprays(
	arrays: Array, keep_one_in := KEEP_ONE_IN, growth := Vector3.ONE * GROWTH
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
