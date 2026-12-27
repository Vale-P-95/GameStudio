## PROTOTYPE - NOT FOR PRODUCTION
## Reads a piece of scolpisci.py (.bin) into an ArrayMesh with its levels, and the mesh for shadows.
extends RefCounted

## One level is drawn from the distance where its error covers this many pixels of screen width.
const PIXELS := 2.0


static func _head(file: FileAccess) -> Dictionary:
	return JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())


## {"mesh": ArrayMesh, "shadow": ArrayMesh, "info": Dictionary}
## `only` = 0..3 keeps a single level, for tests.
static func read(path: String, only := -1) -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	var head := _head(file)
	var start := file.get_position()
	var part := func(key: String) -> PackedByteArray:
		file.seek(start + int(head.blobs[key][0]))
		return file.get_buffer(int(head.blobs[key][1]))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _vec3(part.call("pos"))
	arrays[Mesh.ARRAY_NORMAL] = _vec3(part.call("nor"))
	arrays[Mesh.ARRAY_TANGENT] = _tangents(part.call("tan"))
	arrays[Mesh.ARRAY_TEX_UV] = _vec2(part.call("uv"))
	arrays[Mesh.ARRAY_COLOR] = _colors(part.call("col"))
	arrays[Mesh.ARRAY_INDEX] = part.call("tri%d" % clampi(only, 0, head.levels.size() - 1)).to_int32_array()
	var lods := {}
	for i in range(1, head.levels.size() if only < 0 else 0):
		lods[float(head.levels[i]) / PIXELS] = part.call("tri%d" % i).to_int32_array()
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], lods, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	# Positions only. NOT mesh.shadow_mesh: Forward+ draws that one in the depth pre-pass too, and
	# a coarser depth punches holes in the colour pass. It goes in a SHADOWS_ONLY node of its own.
	var shade := ArrayMesh.new()
	arrays = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _vec3(part.call("spos"))
	arrays[Mesh.ARRAY_INDEX] = part.call("stri").to_int32_array()
	shade.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return {"mesh": mesh, "shadow": shade, "info": head}


## Bytes of a mesh on the card: {"vertex", "index" (one entry per level), "total"}
static func weigh(mesh: ArrayMesh) -> Dictionary:
	var s := RenderingServer.mesh_get_surface(mesh.get_rid(), 0)
	var vertex: int = s.vertex_data.size() + (s.attribute_data.size() if s.has("attribute_data") else 0)
	var index := [s.index_data.size()]
	for lod in s.get("lods", []):
		index.append(lod.index_data.size())
	return {"vertex": vertex, "index": index, "total": vertex + index.reduce(func(a, b): return a + b, 0)}


static func _vec3(b: PackedByteArray) -> PackedVector3Array:
	return b.to_vector3_array()


static func _vec2(b: PackedByteArray) -> PackedVector2Array:
	return b.to_vector2_array()


static func _tangents(b: PackedByteArray) -> PackedFloat32Array:
	var v := b.to_float32_array()
	var out := PackedFloat32Array()
	out.resize(v.size() / 3 * 4)
	for i in v.size() / 3:
		out[i * 4] = v[i * 3]
		out[i * 4 + 1] = v[i * 3 + 1]
		out[i * 4 + 2] = v[i * 3 + 2]
		out[i * 4 + 3] = 1.0
	return out


static func _colors(b: PackedByteArray) -> PackedColorArray:
	var v := b.to_float32_array()
	var out := PackedColorArray()
	out.resize(v.size() / 3)
	for i in out.size():
		out[i] = Color(v[i * 3], v[i * 3 + 1], v[i * 3 + 2])
	return out
