## Lightens the tufts of fescue when their library is imported: a blade is as thin as half a dot of
## the screen a few steps away, and its many sections were drawn all the same. As many blades as
## before, each bent in fewer places. Those of the middle level are a little wider, to cover the
## ground of the nearest level, which has three times as many.
extends RefCounted

const FESCUE := "festuca"
## The strip of the sheet of the leaves where the blades lie (u up to, v from).
const STRIP := Vector2(0.0236, 0.5)
## Sections left of a blade in the nearest and in the middle level, by the corners it has, and how
## much wider it becomes.
const LEVELS: Array[Dictionary] = [
	{"corners": 12, "kept": [0, 2, 4, 5], "wider": 1.0},
	{"corners": 8, "kept": [0, 2, 3], "wider": 1.3},
]


## The mesh called `title` with lighter blades, or itself if it is not of these.
static func lighten(mesh: ArrayMesh, title: String) -> ArrayMesh:
	var level := title.right(1).to_int()
	if not title.begins_with(FESCUE) or level >= LEVELS.size():
		return mesh
	var made := ArrayMesh.new()
	for i in mesh.get_surface_count():
		var arrays := _lighter(mesh.surface_get_arrays(i), LEVELS[level])
		var pressed := mesh.surface_get_format(i) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, pressed)
		made.surface_set_material(i, mesh.surface_get_material(i))
		made.surface_set_name(i, mesh.surface_get_name(i))
	made.resource_name = mesh.resource_name
	return made


static func _lighter(arrays: Array, how: Dictionary) -> Array:
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var places: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var left := PackedInt32Array()
	var side := 0.0
	# The importer mixes the triangles of all the blades: those that share corners are one blade.
	var head := PackedInt32Array(range(uvs.size()))
	var of_blades := {}
	for i in range(0, order.size(), 3):
		# The heads of seed lie beside the blades on the sheet, and share their edge.
		if not range(i, i + 3).all(func(k: int) -> bool: return _on_blade(uvs[order[k]])):
			left.append_array(order.slice(i, i + 3))
			continue
		if side == 0.0:
			side = _side(uvs, order[i], order[i + 1], order[i + 2])
		for k in 3:
			of_blades[order[i + k]] = true
			head[_head(head, order[i + k])] = _head(head, order[i])
	var blades: Dictionary[int, Array] = {}
	for corner: int in of_blades:
		(blades.get_or_add(_head(head, corner), []) as Array).append(corner)
	for blade: Array in blades.values():
		if blade.size() != int(how["corners"]):
			push_error("Fescue blade of %d corners: left out" % blade.size())
			continue
		blade.sort_custom(
			func(a: int, b: int) -> bool:
				if absf(uvs[a].y - uvs[b].y) > 0.001:
					return uvs[a].y < uvs[b].y
				return uvs[a].x < uvs[b].x
		)
		for row: int in how["kept"]:
			var one: int = blade[row * 2]
			var other: int = blade[row * 2 + 1]
			var middle := (places[one] + places[other]) * 0.5
			places[one] = middle + (places[one] - middle) * float(how["wider"])
			places[other] = middle + (places[other] - middle) * float(how["wider"])
		for k in how["kept"].size() - 1:
			var low: int = how["kept"][k] * 2
			var high: int = how["kept"][k + 1] * 2
			var made: Array = [blade[low], blade[low + 1], blade[high + 1]]
			made.append_array([blade[low], blade[high + 1], blade[high]])
			# The front of a blade stays its front.
			if _side(uvs, made[0], made[1], made[2]) != side:
				made.reverse()
			left.append_array(made)
	arrays[Mesh.ARRAY_VERTEX] = places
	arrays[Mesh.ARRAY_INDEX] = left
	return arrays


static func _on_blade(uv: Vector2) -> bool:
	return uv.x <= STRIP.x and uv.y >= STRIP.y


static func _head(head: PackedInt32Array, corner: int) -> int:
	while head[corner] != corner:
		corner = head[corner]
	return corner


## Which way a triangle goes around on the sheet: 1 or -1.
static func _side(uvs: PackedVector2Array, a: int, b: int, c: int) -> float:
	return signf((uvs[b] - uvs[a]).cross(uvs[c] - uvs[a]))
