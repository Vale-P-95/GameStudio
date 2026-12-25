# PROTOTYPE - NOT FOR PRODUCTION
## Joins the levels of detail of a model, one GLB per level, in a single mesh: the engine then
## picks the level by distance, and one node or one MultiMesh is enough.
class_name LodMesh
extends RefCounted

## World size of a pixel one metre away, for a 65 degree camera on a 1080 line screen.
const PIXEL_AT_ONE_METRE := 0.00118


## Adds to `joined` the surfaces of `levels` (finest first): the vertices of every level in one
## array, and one index list per level. `ends`: distance (m) where each level gives way to the
## next. `part` keeps only the surfaces whose material has that name; empty keeps them all.
static func join(joined: ArrayMesh, levels: Array[Mesh], ends: Array, part: String = "") -> void:
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var uvs := PackedVector2Array()
	var lists: Array[PackedInt32Array] = []
	for source in levels:
		var list := PackedInt32Array()
		for i in source.get_surface_count():
			var paint := source.surface_get_material(i)
			if part != "" and (paint == null or paint.resource_name != part):
				continue
			var arrays := source.surface_get_arrays(i)
			for index: int in arrays[Mesh.ARRAY_INDEX]:
				list.append(index + verts.size())
			verts.append_array(arrays[Mesh.ARRAY_VERTEX])
			normals.append_array(arrays[Mesh.ARRAY_NORMAL])
			if arrays[Mesh.ARRAY_COLOR] != null:
				colors.append_array(arrays[Mesh.ARRAY_COLOR])
			if arrays[Mesh.ARRAY_TEX_UV] != null:
				uvs.append_array(arrays[Mesh.ARRAY_TEX_UV])
		# A part that a far level drops becomes one triangle without area.
		lists.append(list if not list.is_empty() else PackedInt32Array([0, 0, 0]))
	if verts.is_empty():
		return
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	if colors.size() == verts.size():
		arrays[Mesh.ARRAY_COLOR] = colors
	if uvs.size() == verts.size():
		arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = lists[0]
	var lods := {}
	for i in ends.size():
		# The engine refuses a level that is not lighter than the finest one.
		if lists[i + 1].size() < lists[0].size():
			lods[float(ends[i]) * PIXEL_AT_ONE_METRE] = lists[i + 1]
	joined.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], lods)
