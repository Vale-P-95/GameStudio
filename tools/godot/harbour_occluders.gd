## Builds occluders for a place out of the simple solid shapes it already has, so that occlusion
## culling can be tried without touching the level. Used only by the trial: nothing in the game
## loads it.
extends RefCounted

## Triangles one occluder may have: the processor draws each of them at every frame.
const HEAVIEST := 1500
## And all of them together.
const ALL := 40000


## One OccluderInstance3D under `holder` for each of `meshes`, where it stands, made simpler when it
## is heavy. The largest come first; what goes past ALL is left out, and so is what cannot be made
## simple enough. Returns how many were made, their triangles and how many were left out.
static func add(holder: Node3D, meshes: Array) -> Dictionary:
	var made := 0
	var triangles := 0
	var left_out := 0
	var largest := meshes.filter(func(drawn: MeshInstance3D) -> bool: return drawn.mesh != null)
	largest.sort_custom(
		func(a: MeshInstance3D, b: MeshInstance3D) -> bool: return _size_of(a) > _size_of(b)
	)
	for drawn: MeshInstance3D in largest:
		var shape := simple(drawn.mesh.get_faces(), HEAVIEST)
		var count := 0
		if shape != null:
			@warning_ignore("integer_division")
			count = shape.indices.size() / 3
		if count == 0 or triangles + count > ALL:
			left_out += 1
			continue
		var occluder := OccluderInstance3D.new()
		occluder.occluder = shape
		holder.add_child(occluder)
		occluder.global_transform = drawn.global_transform
		made += 1
		triangles += count
	return {"occlusori": made, "triangoli": triangles, "lasciati_fuori": left_out}


## The triangles of `faces` as an occluder of no more than `most`, or null if it cannot be had.
static func simple(faces: PackedVector3Array, most: int) -> ArrayOccluder3D:
	if faces.is_empty():
		return null
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for at in faces:
		tool.add_vertex(at)
	# Corners in the same place become one, or nothing could be taken away.
	tool.index()
	var arrays := tool.commit_to_arrays()
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	@warning_ignore("integer_division")
	if indices.size() / 3 > most:
		indices = _fewer(arrays, most)
	if indices.is_empty():
		return null
	var shape := ArrayOccluder3D.new()
	shape.set_arrays(points, indices)
	return shape


## The finest of the levels of detail of the engine that has no more than `most` triangles.
static func _fewer(arrays: Array, most: int) -> PackedInt32Array:
	var mesh := ImporterMesh.new()
	mesh.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	mesh.generate_lods(60.0, 60.0, [])
	for level in mesh.get_surface_lod_count(0):
		var indices := mesh.get_surface_lod_indices(0, level)
		@warning_ignore("integer_division")
		if indices.size() / 3 <= most:
			return indices
	return PackedInt32Array()


static func _size_of(drawn: MeshInstance3D) -> float:
	var box := drawn.global_transform * drawn.get_aabb()
	return box.size.length_squared()


## Points of `a` and `b`, of the same size, that differ by more than `by` in any colour (0-255).
static func different(a: Image, b: Image, by := 8) -> int:
	var left := a.duplicate() as Image
	var right := b.duplicate() as Image
	left.convert(Image.FORMAT_RGB8)
	right.convert(Image.FORMAT_RGB8)
	var one := left.get_data()
	var two := right.get_data()
	var count := 0
	for i in range(0, one.size(), 3):
		if (
			absi(one[i] - two[i]) > by
			or absi(one[i + 1] - two[i + 1]) > by
			or absi(one[i + 2] - two[i + 2]) > by
		):
			count += 1
	return count
