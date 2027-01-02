## Cuts a shape that only throws shadows into pieces, none of its triangles changed.
extends RefCounted

## How the name of a piece begins.
const PIECE := "Piece"
## Side of the cubes the triangles are shared out in, by their middle (m). Smaller ones would save
## few triangles more and cost a draw call each.
const SIDE := 4.0
## Where the triangles of a whole shape are kept once it is in pieces: out of the video memory.
const FACES := &"faces"


static func cut(whole: ArrayMesh) -> Array[ArrayMesh]:
	var shares: Dictionary[Vector3i, SurfaceTool] = {}
	var faces := whole.get_faces()
	for i in range(0, faces.size(), 3):
		var middle := (faces[i] + faces[i + 1] + faces[i + 2]) / 3.0
		var place := Vector3i((middle / SIDE).floor())
		if not shares.has(place):
			shares[place] = SurfaceTool.new()
			shares[place].begin(Mesh.PRIMITIVE_TRIANGLES)
		for corner in 3:
			shares[place].add_vertex(faces[i + corner])
	var pieces: Array[ArrayMesh] = []
	for place in shares:
		shares[place].index()
		shares[place].set_material(whole.surface_get_material(0))
		pieces.append(shares[place].commit())
	return pieces


## Takes the mesh off `whole`, whose pieces are drawn in its place, and keeps its triangles.
static func put_away(whole: MeshInstance3D) -> void:
	var told := SurfaceTool.new()
	told.begin(Mesh.PRIMITIVE_TRIANGLES)
	for at in (whole.mesh as ArrayMesh).get_faces():
		told.add_vertex(at)
	told.index()
	var arrays := told.commit_to_arrays()
	whole.set_meta(FACES, [arrays[Mesh.ARRAY_VERTEX], arrays[Mesh.ARRAY_INDEX]])
	whole.mesh = null


## The whole shape again, for who needs it in one: whoever asks lets it go when done.
static func whole_of(shape: MeshInstance3D) -> ArrayMesh:
	var kept: Array = shape.get_meta(FACES)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = kept[0]
	arrays[Mesh.ARRAY_INDEX] = kept[1]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh
