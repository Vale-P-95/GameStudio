## Builds occluders for a place out of the simple solid shapes it already has, so that occlusion
## culling can be tried without touching the level. Used only by the trial: nothing in the game
## loads it.
extends RefCounted

## A mesh heavier than this would cost the processor more, drawn as an occluder, than it can save.
const HEAVIEST := 20000


## One OccluderInstance3D under `holder` for each of `meshes`, with its triangles, where it
## stands. Returns how many were made, their triangles and those left out as too heavy.
static func add(holder: Node3D, meshes: Array) -> Dictionary:
	var made := 0
	var triangles := 0
	var heavy: Array[String] = []
	for drawn: MeshInstance3D in meshes:
		if drawn.mesh == null:
			continue
		var faces := drawn.mesh.get_faces()
		@warning_ignore("integer_division")
		var count := faces.size() / 3
		if count == 0 or count > HEAVIEST:
			if count > 0:
				heavy.append("%s (%d)" % [drawn.name, count])
			continue
		var indices := PackedInt32Array()
		indices.resize(faces.size())
		for i in faces.size():
			indices[i] = i
		var shape := ArrayOccluder3D.new()
		shape.set_arrays(faces, indices)
		var occluder := OccluderInstance3D.new()
		occluder.occluder = shape
		holder.add_child(occluder)
		occluder.global_transform = drawn.global_transform
		made += 1
		triangles += count
	return {"occlusori": made, "triangoli": triangles, "troppo_pesanti": heavy}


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
