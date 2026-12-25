## PROTOTYPE - NOT FOR PRODUCTION
## Gives an existing mesh what RELIEF_EDGE needs to cut its outline, without touching its shape:
##   CUSTOM0  metres to up to four sides of the flat face (1000 = side joined to something)
##   CUSTOM1  uv gradient of U, model space, per metre; w = metres under the outer face
##   CUSTOM2  the same for V; w = handedness of the mapping, doubled on the sides of a slab
## One distance to the NEAREST side would not do: it is 0 on every corner, so also in the middle of
## a face made of two triangles. The distance to each side is linear, so the hardware carries it.
## Load with preload("res://pixel/bordi.gd").
extends RefCounted

const FAR := 1000.0


## `tops`: outward normals of the faces that carry relief on a slab (roofs); the faces beside them
## then continue that relief instead of having their own. Empty: every face has its own (walls).
## `inflate`: metres the mesh grows, to keep the mean surface where it was.
static func build(mesh: Mesh, tops: Array = [], inflate: float = 0.0) -> ArrayMesh:
	var tool := MeshDataTool.new()
	var source := ArrayMesh.new()
	source.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mesh.surface_get_arrays(0))
	tool.create_from_surface(source, 0)
	var at: Array[PackedVector3Array] = []
	var uv: Array[PackedVector2Array] = []
	var normal: Array[Vector3] = []
	for f in tool.get_face_count():
		var p := PackedVector3Array()
		var t := PackedVector2Array()
		var n := Vector3.ZERO
		for k in 3:
			var v := tool.get_face_vertex(f, k)
			p.append(tool.get_vertex(v))
			t.append(tool.get_vertex_uv(v))
			n += tool.get_vertex_normal(v)
		var flat := (p[2] - p[0]).cross(p[1] - p[0]).normalized()
		at.append(p)
		uv.append(t)
		normal.append(flat if flat.dot(n) > 0.0 else -flat)
	if inflate > 0.0:
		_inflate(at, uv, normal, inflate)
	# triangles around every edge, by position
	var around := {}
	for f in at.size():
		for k in 3:
			var key := _edge_key(at[f][k], at[f][(k + 1) % 3])
			if not around.has(key):
				around[key] = []
			around[key].append(f)
	var group := PackedInt32Array()
	group.resize(at.size())
	group.fill(-1)
	var groups := 0
	for f in at.size():
		if group[f] >= 0:
			continue
		var todo := [f]
		group[f] = groups
		while not todo.is_empty():
			var g: int = todo.pop_back()
			for k in 3:
				for other in around[_edge_key(at[g][k], at[g][(k + 1) % 3])]:
					if group[other] < 0 and normal[other].dot(normal[g]) > 0.9995:
						group[other] = groups
						todo.append(other)
		groups += 1
	# free sides of every group, as planes that look inwards; and the owner of the slab sides
	var planes: Array[Array] = []
	var sample := PackedInt32Array()
	var owner := PackedInt32Array()
	for g in groups:
		planes.append([])
		sample.append(group.find(g))
		owner.append(g)
	for f in at.size():
		var own := group[f]
		var middle := (at[f][0] + at[f][1] + at[f][2]) / 3.0
		for k in 3:
			var a := at[f][k]
			var b := at[f][(k + 1) % 3]
			var open := true
			for other in around[_edge_key(a, b)]:
				if other == f:
					continue
				if group[other] == own:
					open = false
					continue
				var beyond := (at[other][0] + at[other][1] + at[other][2]) / 3.0
				if (beyond - a).dot(normal[f]) > 1e-4:
					open = false
				if _is_top(normal[f], tops) and not _is_top(normal[other], tops):
					owner[group[other]] = own
			if not open:
				continue
			var inward := normal[f].cross(b - a).normalized()
			if inward.dot(middle - a) < 0.0:
				inward = -inward
			var plane := Plane(inward, a)
			var known := false
			for p: Plane in planes[own]:
				known = known or p.is_equal_approx(plane)
			if not known:
				planes[own].append(plane)
	var out_at := PackedVector3Array()
	var out_n := PackedVector3Array()
	var out_uv := PackedVector2Array()
	var c0 := PackedFloat32Array()
	var c1 := PackedFloat32Array()
	var c2 := PackedFloat32Array()
	for f in at.size():
		var top := owner[group[f]]
		var side := top != group[f]
		var lead := sample[top]
		var grad := _gradients(at[lead], uv[lead], normal[lead])
		var hand := signf(grad[1].cross(grad[0]).dot(normal[lead]))
		var middle := (at[f][0] + at[f][1] + at[f][2]) / 3.0
		var near: Array = planes[top].duplicate()
		near.sort_custom(func(a: Plane, b: Plane) -> bool: return a.distance_to(middle) < b.distance_to(middle))
		for k in 3:
			var p := at[f][k]
			var under := maxf(0.0, (at[lead][0] - p).dot(normal[lead]))
			out_at.append(p)
			out_n.append(normal[f])
			var flat := p - at[lead][0]
			out_uv.append(uv[f][k] if not side else uv[lead][0] + Vector2(grad[0].dot(flat), grad[1].dot(flat)))
			for i in 4:
				c0.append(maxf(near[i].distance_to(p), 0.0) if i < near.size() else FAR)
			c1.append_array([grad[0].x, grad[0].y, grad[0].z, under if side else 0.0])
			c2.append_array([grad[1].x, grad[1].y, grad[1].z, hand * (2.0 if side else 1.0)])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = out_at
	arrays[Mesh.ARRAY_NORMAL] = out_n
	arrays[Mesh.ARRAY_TEX_UV] = out_uv
	arrays[Mesh.ARRAY_CUSTOM0] = c0
	arrays[Mesh.ARRAY_CUSTOM1] = c1
	arrays[Mesh.ARRAY_CUSTOM2] = c2
	var four := Mesh.ARRAY_CUSTOM_RGBA_FLOAT
	var flags := (four << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (four << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT) \
			| (four << Mesh.ARRAY_FORMAT_CUSTOM2_SHIFT)
	var result := ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
	return result


static func _is_top(n: Vector3, tops: Array) -> bool:
	for t: Vector3 in tops:
		if n.dot(t) > 0.99:
			return true
	return false


static func _key(p: Vector3) -> Vector3i:
	return Vector3i((p * 2000.0).round())


static func _edge_key(a: Vector3, b: Vector3) -> Array:
	var x := _key(a)
	var y := _key(b)
	return [x, y] if x < y else [y, x]


static func _gradients(p: PackedVector3Array, t: PackedVector2Array, n: Vector3) -> Array[Vector3]:
	var e1 := p[1] - p[0]
	var e2 := p[2] - p[0]
	var a := e2.cross(n)
	var b := n.cross(e1)
	var inv := 1.0 / e1.dot(a)
	var u1 := t[1] - t[0]
	var u2 := t[2] - t[0]
	return [(a * u1.x + b * u2.x) * inv, (a * u1.y + b * u2.y) * inv]


## Moves every corner so that each of its faces goes out by `by` metres.
static func _inflate(at: Array[PackedVector3Array], uv: Array[PackedVector2Array], normal: Array[Vector3], by: float) -> void:
	var faces := {}
	for f in at.size():
		for k in 3:
			var list: Array = faces.get_or_add(_key(at[f][k]), [])
			if not list.any(func(n: Vector3) -> bool: return n.dot(normal[f]) > 0.999):
				list.append(normal[f])
	for f in at.size():
		var grad := _gradients(at[f], uv[f], normal[f])
		var moved := PackedVector3Array()
		var moved_uv := PackedVector2Array()
		for k in 3:
			var move := Vector3.ZERO
			for turn in 40:
				for n: Vector3 in faces[_key(at[f][k])]:
					move += n * (by - move.dot(n))
			moved.append(at[f][k] + move)
			moved_uv.append(uv[f][k] + Vector2(grad[0].dot(move), grad[1].dot(move)))
		at[f] = moved
		uv[f] = moved_uv
