## PROTOTYPE - NOT FOR PRODUCTION
## What the card needs to know of a mesh to bend it, ready to be uploaded. Working it out is slow
## (see README): do it once with `RefineRecord.of(mesh)`, save it beside the mesh with
## ResourceSaver and hand it to `SurfaceRefiner.records`.
class_name RefineRecord
extends Resource

@export var count := 0
## First triangle of every surface, and the end.
@export var surface_starts := PackedInt32Array()
## Largest distance (m) between the mesh and its bent surface, and longest edge.
@export var worst := 0.0
@export var longest := 0.0
@export var floats := PackedFloat32Array()
@export var halves := PackedByteArray()
@export var seams := PackedFloat32Array()
## Triangles that have a row in `seams`, in order.
@export var seam_triangles := PackedInt32Array()
## Empty when the mesh has none.
@export var colours := PackedByteArray()
@export var second_uvs := PackedFloat32Array()


## Works out the record of `mesh`; all its surfaces, triangles only.
static func of(mesh: Mesh) -> RefineRecord:
	return from_source(RefineSource.of(mesh, SurfaceRefiner.LEVELS - 1))


static func from_source(source: RefineSource) -> RefineRecord:
	var one := RefineRecord.new()
	one.count = source.count
	one.surface_starts = source.surface_starts
	one.worst = source.worst
	one.longest = source.longest
	source.pack(one.floats, one.halves)
	one.seams = source.seams
	for t in source.count:
		if source.seam_rows[t] > 0:
			one.seam_triangles.append(t)
	if source.has_colours:
		one.colours.resize(source.count * 12)
		for i in source.colours.size():
			one.colours.encode_u32(i * 4, source.colours[i].to_abgr32())
	if source.has_second_uvs:
		for uv in source.second_uvs:
			one.second_uvs.append_array([uv.x, uv.y])
	return one


## Bytes in video memory.
func bytes() -> int:
	return (
		floats.size() * 4 + halves.size() + seams.size() * 4 + colours.size() + second_uvs.size() * 4
	)
