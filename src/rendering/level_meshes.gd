## Takes a mesh that carries its levels of detail inside and gives one plain mesh per level, with
## the distance data the engine would use to choose between them. Drawing commands written by the
## graphics card need it: the engine picks one level for a whole MultiMesh, not one per instance.
class_name LevelMeshes
extends RefCounted

const MOST := 4
## What a surface must be told again when it is made from arrays: the kind of its custom channels
## and whether its vertices are packed.
const KEPT_FORMAT := (
	(Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	| (Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
	| (Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT)
	| (Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM3_SHIFT)
	| Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
)

## Finest first.
var meshes: Array[ArrayMesh] = []
## Distance data of each level (the engine's edge length); 0 for the finest.
var edges := PackedFloat32Array()


## Null when the mesh cannot be taken apart (no index, or a surface that cannot be made again).
static func of(mesh: Mesh) -> LevelMeshes:
	var found := LevelMeshes.new()
	var surfaces: Array[Dictionary] = []
	for i in mesh.get_surface_count():
		var surface := RenderingServer.mesh_get_surface(mesh.get_rid(), i)
		if int(surface.get("index_count", 0)) == 0:
			return null
		surfaces.append(surface)
	found.edges = _edges_of(surfaces)
	for level in found.edges.size():
		var plain := ArrayMesh.new()
		for i in surfaces.size():
			var index := _index_at(mesh, i, surfaces[i], found.edges[level])
			if _is_nothing(index):
				continue
			var made := plain.get_surface_count()
			plain.add_surface_from_arrays(
				Mesh.PRIMITIVE_TRIANGLES,
				_only_used(mesh.surface_get_arrays(i), index),
				[],
				{},
				int(surfaces[i]["format"]) & KEPT_FORMAT
			)
			if plain.get_surface_count() == made:
				return null
			plain.surface_set_material(made, mesh.surface_get_material(i))
		found.meshes.append(plain)
	return found


## Adds the levels of `farther` that come after the last one of this list.
func extend(farther: LevelMeshes) -> void:
	for i in farther.meshes.size():
		if meshes.size() < MOST and farther.edges[i] > edges[-1]:
			meshes.append(farther.meshes[i])
			edges.append(farther.edges[i])


## Every distance at which some surface changes, 0 first.
static func _edges_of(surfaces: Array[Dictionary]) -> PackedFloat32Array:
	var all := PackedFloat32Array([0.0])
	for surface in surfaces:
		for level: Dictionary in surface.get("lods", []):
			if not all.has(float(level["edge_length"])):
				all.append(float(level["edge_length"]))
	all.sort()
	return all.slice(0, MOST)


static func _index_at(mesh: Mesh, i: int, surface: Dictionary, edge: float) -> PackedInt32Array:
	var chosen := PackedByteArray()
	for level: Dictionary in surface.get("lods", []):
		if float(level["edge_length"]) <= edge:
			chosen = level["index_data"]
	if chosen.is_empty():
		return mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX]
	return read_index(surface, chosen)


## An index list as the renderer keeps it, `chosen`, for a surface as mesh_get_surface gives it.
static func read_index(surface: Dictionary, chosen: PackedByteArray) -> PackedInt32Array:
	if int(surface["vertex_count"]) > 65536:
		return chosen.to_int32_array()
	var index := PackedInt32Array()
	index.resize(chosen.size() / 2)
	for k in index.size():
		index[k] = chosen.decode_u16(k * 2)
	return index


## A part that a level does without is one triangle without area (LodMesh).
static func _is_nothing(index: PackedInt32Array) -> bool:
	return index.size() == 3 and index[0] == index[1] and index[1] == index[2]


## The arrays of a surface with only the vertices that `index` uses.
static func _only_used(arrays: Array, index: PackedInt32Array) -> Array:
	var total := (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var place := PackedInt32Array()
	place.resize(total)
	place.fill(-1)
	var kept := PackedInt32Array()
	var moved := PackedInt32Array()
	moved.resize(index.size())
	for k in index.size():
		var v := index[k]
		if place[v] < 0:
			place[v] = kept.size()
			kept.append(v)
		moved[k] = place[v]
	var fewer := []
	fewer.resize(Mesh.ARRAY_MAX)
	for slot in Mesh.ARRAY_INDEX:
		if arrays[slot] == null:
			continue
		var width: int = arrays[slot].size() / total
		var part: Variant = arrays[slot].duplicate()
		part.resize(kept.size() * width)
		for k in kept.size():
			for w in width:
				part[k * width + w] = arrays[slot][kept[k] * width + w]
		fewer[slot] = part
	fewer[Mesh.ARRAY_INDEX] = moved
	return fewer
