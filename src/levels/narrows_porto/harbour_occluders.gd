## Builds occluders for a place out of the simple solid shapes it already has, for occlusion
## culling: what stands behind them is not drawn.
extends RefCounted

## Triangles one occluder may have: the processor draws each of them at every frame.
const HEAVIEST := 1500
## And all of them together.
const ALL := 40000
## With less room than this no shape is worth trying: a box alone takes as many.
const SMALLEST := 12
## Shapes fuller than what is seen: they stand in front of gaps and hid what shows through them.
## Found by `tools/godot/harbour_occluder_check.tscn`, which looks from all the routes.
const LOOSE: Array[StringName] = [
	&"Ombra",
	&"Ombra_Albero",
	&"Ombra_CalceLevante",
	&"Ombra_Case",
	&"Ombra_Corde",
	&"Ombra_CosteLevante",
	&"Ombra_Grotta",
	&"Ombra_Guide",
	&"Ombra_MurettoAlto",
	&"Ombra_ParapettoZona22",
	&"Ombra_PonteArredo",
	&"Ombra_PoppaLevante",
	&"Ombra_PruaScafo",
	&"Ombra_RetiTerrazza",
	&"Ombra_RivaScivolo",
	&"Ombra_RivaSpalle",
	&"Ombra_Rupe",
	&"Ombra_StesaVeleria",
	&"Ombra_TorreBase",
	&"Ombra_TorreBaseMare",
	&"Ombra_TorreGiro",
	&"Ombra_TorreMuro",
	&"Ombra_TorreMuroAlto",
	&"Ombra_TorreTetto",
	&"Ombra_VeleriaTetto",
]


## One OccluderInstance3D under `holder` for each of `meshes`, where it stands, made simpler when it
## is heavy. The largest come first; what goes past ALL is left out, and so is what cannot be made
## simple enough. Returns how many were made, their triangles and how many were left out.
static func add(holder: Node3D, meshes: Array) -> Dictionary:
	var made := 0
	var triangles := 0
	var left_out := 0
	var largest := meshes.filter(
		func(drawn: MeshInstance3D) -> bool: return drawn.mesh != null and not LOOSE.has(drawn.name)
	)
	largest.sort_custom(
		func(a: MeshInstance3D, b: MeshInstance3D) -> bool: return _size_of(a) > _size_of(b)
	)
	# Copies of one shape are made simple once: it is the slow part of the loading.
	var shapes: Dictionary[Mesh, ArrayOccluder3D] = {}
	for drawn: MeshInstance3D in largest:
		# Full: making the rest simple would only lengthen the loading.
		if ALL - triangles < SMALLEST:
			left_out += 1
			continue
		if not shapes.has(drawn.mesh):
			shapes[drawn.mesh] = simple(drawn.mesh.get_faces(), HEAVIEST)
		var shape := shapes[drawn.mesh]
		var count := 0
		if shape != null:
			@warning_ignore("integer_division")
			count = shape.indices.size() / 3
		if count == 0 or triangles + count > ALL:
			left_out += 1
			continue
		var occluder := OccluderInstance3D.new()
		occluder.occluder = shape
		occluder.name = drawn.name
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
