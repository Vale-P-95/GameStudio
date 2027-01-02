## Builds occluders for a place out of the simple solid shapes it already has, for occlusion
## culling: what stands behind them is not drawn.
extends RefCounted

## Triangles one occluder may have: the processor draws each of them at every frame.
const HEAVIEST := 1500
## And all of them together. In the cloud even 320,000 took the processor no longer: what costs is
## the risk, since every shape more may hide something in sight.
const ALL := 80000
## What one occluder must cover at least (m2). Small ones hide little, and between them they leave
## gaps narrower than the rays of the engine, where what one sees through vanished.
const SMALLEST := 10.0
## Shapes fuller than what is seen: they stand in front of gaps and hid what shows through them.
## Found by `tools/godot/harbour_occluder_walk.tscn`, which walks all the routes.
const LOOSE: Array[StringName] = [
	&"Ombra",
	&"Ombra_Albero",
	&"Ombra_Arredo",
	&"Ombra_Bompresso",
	&"Ombra_CalceLevante",
	&"Ombra_CalceSpecchio",
	&"Ombra_Case",
	&"Ombra_Cassero",
	&"Ombra_CordaSacco0",
	&"Ombra_Corde",
	&"Ombra_CosteLevante",
	&"Ombra_FinestreSud",
	&"Ombra_Fodera",
	&"Ombra_Grotta",
	&"Ombra_GruBase",
	&"Ombra_Guide",
	&"Ombra_Intagli",
	&"Ombra_Lastre",
	&"Ombra_MurettoAlto",
	&"Ombra_MurettoBasso",
	&"Ombra_Muri",
	&"Ombra_Pannelli",
	&"Ombra_Panni",
	&"Ombra_Parapetto7",
	&"Ombra_ParapettoZona22",
	&"Ombra_PareteCabina",
	&"Ombra_PiloniLevante",
	&"Ombra_PiloniPonente",
	&"Ombra_PonteArredo",
	&"Ombra_PontePoppa",
	&"Ombra_PonteTavolato",
	&"Ombra_PoppaLevante",
	&"Ombra_Portone",
	&"Ombra_PruaScafo",
	&"Ombra_RampaPonte",
	&"Ombra_RetiTerrazza",
	&"Ombra_RivaScala",
	&"Ombra_RivaScivolo",
	&"Ombra_RivaSpalle",
	&"Ombra_Rupe",
	&"Ombra_Sbalzo",
	&"Ombra_ScaleAlteTerra",
	&"Ombra_Specchio",
	&"Ombra_StesaVeleria",
	&"Ombra_TorreBase",
	&"Ombra_TorreBaseMare",
	&"Ombra_TorreFuoco",
	&"Ombra_TorreGiro",
	&"Ombra_TorreMuro",
	&"Ombra_TorreMuroAlto",
	&"Ombra_TorreRipiano",
	&"Ombra_TorreTetto",
	&"Ombra_VeleriaTetto",
	&"Ombra_VeleriaVela",
	&"Ombra_Vite",
]

## What a gate shows closed and what it shows open: one of the two is never there, and hid what one
## sees through the gate.
const OPENING: Array[StringName] = [
	&"Ombra_AnteAperte",
	&"Ombra_AnteChiuse",
	&"Ombra_BotolaAperta",
	&"Ombra_BotolaChiusa",
	&"Ombra_CimaAlzata",
	&"Ombra_CimaCaduta",
	&"Ombra_GrataAperta",
	&"Ombra_GrataChiusa",
]


## One OccluderInstance3D under `holder` for each of `meshes`, where it stands, made simpler when it
## is heavy. What hides the most for its triangles comes first; what goes past ALL is left out, and
## so is what covers little or cannot be made simple enough. Returns how many were made, their
## triangles and how many were left out.
static func add(holder: Node3D, meshes: Array) -> Dictionary:
	var made := 0
	var triangles := 0
	var left_out := 0
	# Copies of one shape are made simple once: it is the slow part of the loading.
	var shapes: Dictionary[Mesh, ArrayOccluder3D] = {}
	var worths: Dictionary[MeshInstance3D, float] = {}
	for drawn: MeshInstance3D in meshes:
		if drawn.mesh == null or LOOSE.has(drawn.name) or OPENING.has(drawn.name):
			continue
		if _moves(drawn):
			continue
		if not shapes.has(drawn.mesh):
			shapes[drawn.mesh] = simple(drawn.mesh.get_faces(), HEAVIEST)
		var shape := shapes[drawn.mesh]
		if shape == null:
			left_out += 1
			continue
		var covers := covered_by(shape, drawn.global_transform)
		if covers < SMALLEST:
			left_out += 1
			continue
		worths[drawn] = covers / _count_of(shape)
	var best: Array[MeshInstance3D] = worths.keys()
	best.sort_custom(
		func(a: MeshInstance3D, b: MeshInstance3D) -> bool: return worths[a] > worths[b]
	)
	for drawn in best:
		var shape := shapes[drawn.mesh]
		var count := _count_of(shape)
		if triangles + count > ALL:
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


## What `shape` covers, standing `at`, seen from the side where it covers the most (m2): a long
## railing covers little, a short full wall much. Never more than its box from that side.
static func covered_by(shape: ArrayOccluder3D, at: Transform3D) -> float:
	var points := at * shape.vertices
	var indices := shape.indices
	var sides := Vector3.ZERO
	var box := AABB(points[indices[0]], Vector3.ZERO)
	for i in range(0, indices.size(), 3):
		var corner := points[indices[i]]
		var second := points[indices[i + 1]]
		var third := points[indices[i + 2]]
		box = box.expand(corner).expand(second).expand(third)
		sides += (second - corner).cross(third - corner).abs()
	# Half of it for the area of a triangle, half again because a wall has a front and a back.
	sides /= 4.0
	var size := box.size
	sides = sides.min(Vector3(size.y * size.z, size.x * size.z, size.x * size.y))
	return sides[sides.max_axis_index()]


## On a body that moves, as the house of the crane: its occluder would stay behind and hide what the
## shape no longer covers.
static func _moves(drawn: Node) -> bool:
	var above := drawn.get_parent()
	while above != null:
		if above is AnimatableBody3D or above is RigidBody3D:
			return true
		above = above.get_parent()
	return false


static func _count_of(shape: ArrayOccluder3D) -> int:
	@warning_ignore("integer_division")
	return shape.indices.size() / 3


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
