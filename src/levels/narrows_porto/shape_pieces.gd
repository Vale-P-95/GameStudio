## Cuts a shape that only throws shadows into pieces, none of its triangles changed.
extends RefCounted

## How the name of a piece begins.
const PIECE := "Piece"
## Side of the cubes the triangles are shared out in, by their middle (m). Smaller ones would save
## few triangles more and cost a draw call each.
const SIDE := 4.0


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
