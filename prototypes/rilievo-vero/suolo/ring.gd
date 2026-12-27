## PROTOTYPE - NOT FOR PRODUCTION
## Builds the nested grids of ring.gdshader and keeps them around a point. The meshes never
## change: only the `target` of the material does.
extends Node3D

const SHADER := preload("ring.gdshader")
## Highest the ground may go over or under the smooth height, plus the slope inside a piece.
const TALL := 8.0

var finest: float
var half_cells: int
var grids: int
var material := ShaderMaterial.new()
var triangles := 0
var _pieces: Array[Dictionary] = []


## `step`: metres between the nearest vertices (a power of two); `half`: cells from the centre to
## the border of each grid, a multiple of 4; `count`: grids, each twice as coarse as the last.
## The last one must have steps of 0.5 m, so that its border falls on the 1 m terrain grid.
func build(step: float, half: int, count: int) -> void:
	finest = step
	half_cells = half
	grids = count
	material.shader = SHADER
	material.set_shader_parameter("finest", step)
	material.set_shader_parameter("half_cells", float(half))
	for grid in count:
		for quarter in 4:
			_add_piece(grid, quarter)


func reach() -> float:
	return half_cells * finest * pow(2.0, grids - 1)


## Moves the ring. `ground` gives the height of the smooth terrain under the point.
func follow(at: Vector2, ground: float) -> void:
	material.set_shader_parameter("target", at)
	for piece in _pieces:
		var node: MeshInstance3D = piece["node"]
		var box: AABB = piece["box"]
		box.position += Vector3(at.x, ground, at.y)
		node.custom_aabb = box


## Border of the ring in the world (min xz, max xz): whole metres.
func border(at: Vector2) -> Vector4:
	var jump := finest * pow(2.0, grids)
	var centre := (at / jump).floor() * jump
	var r := reach()
	return Vector4(centre.x - r, centre.y - r, centre.x + r, centre.y + r)


func _add_piece(grid: int, quarter: int) -> void:
	var from := Vector2i(-half_cells if quarter & 1 else 0, -half_cells if quarter & 2 else 0)
	var hole := half_cells / 2 if grid > 0 else 0
	var points := PackedVector3Array()
	var cells := PackedVector2Array()
	var marks := PackedVector2Array()
	var index := PackedInt32Array()
	var side := half_cells + 1
	var number := PackedInt32Array()
	number.resize(side * side)
	number.fill(-1)
	var s := finest * pow(2.0, grid)
	for j in side:
		for i in side:
			var x := from.x + i
			var y := from.y + j
			var ring := maxi(absi(x), absi(y))
			if ring < hole:
				continue
			number[j * side + i] = points.size()
			points.append(Vector3(x * s, 0.0, y * s))
			cells.append(Vector2(x, y))
			marks.append(Vector2(grid, 1.0 if grid > 0 and ring == hole else 0.0))
	for j in half_cells:
		for i in half_cells:
			var a := number[j * side + i]
			var b := number[j * side + i + 1]
			var c := number[(j + 1) * side + i]
			var d := number[(j + 1) * side + i + 1]
			if a < 0 or b < 0 or c < 0 or d < 0:
				continue
			var mx := absi(from.x * 2 + i * 2 + 1)
			var my := absi(from.y * 2 + j * 2 + 1)
			if maxi(mx, my) < hole * 2:
				continue
			index.append_array([a, b, d, a, d, c])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = cells
	arrays[Mesh.ARRAY_TEX_UV2] = marks
	arrays[Mesh.ARRAY_INDEX] = index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = material
	add_child(node)
	triangles += index.size() / 3
	var low := Vector3(from.x * s, -TALL, from.y * s) - Vector3(2.0 * s, 0.0, 2.0 * s)
	var size := Vector3(half_cells * s + 4.0 * s, 2.0 * TALL, half_cells * s + 4.0 * s)
	_pieces.append({"node": node, "box": AABB(low, size)})
