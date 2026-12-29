## The ground around the trunk of each tree of a planting, as a square grid of heights.
## Written by tools/blender/narrows_porto_verde/semina_alberi.py from the meadow the tree stands on.
class_name TreeFeet
extends Resource

## Half the side of each grid (m), measured from the trunk along the axes of the world.
@export var half := 2.6
## Points along a side of the grid.
@export var side := 43
## Height of the ground the roots follow, from the foot of the tree (m): rows along z, then x.
@export var ground: Array[PackedFloat32Array] = []
## Height of the loose earth heaped against the roots; at the rim it dips under the meadow.
@export var earth: Array[PackedFloat32Array] = []
## Colour of the meadow at each point, as prato.gdshader reads it.
@export var tint: Array[PackedColorArray] = []


## Height of a grid at `at` metres from the trunk; past the rim, that of the rim.
func height(grid: PackedFloat32Array, at: Vector2) -> float:
	var last := side - 1
	var spot := ((at / half + Vector2.ONE) * 0.5 * last).clamp(Vector2.ZERO, Vector2(last, last))
	var x := mini(int(spot.x), last - 1)
	var z := mini(int(spot.y), last - 1)
	var near := lerpf(grid[z * side + x], grid[z * side + x + 1], spot.x - x)
	var far := lerpf(grid[(z + 1) * side + x], grid[(z + 1) * side + x + 1], spot.x - x)
	return lerpf(near, far, spot.y - z)


## The earth around tree `i` as a mesh, without the rim that lies under the meadow.
func earth_mesh(i: int) -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var step := 2.0 * half / (side - 1)
	for z in side:
		for x in side:
			var at := z * side + x
			tool.set_color(tint[i][at])
			tool.add_vertex(Vector3(x * step - half, earth[i][at], z * step - half))
	for z in side - 1:
		for x in side - 1:
			var a := z * side + x
			var corners: Array[int] = [a, a + 1, a + side + 1, a + side]
			if corners.all(func(c: int) -> bool: return earth[i][c] < ground[i][c] - 0.07):
				continue
			for c: int in [0, 1, 2, 0, 2, 3]:
				tool.add_index(corners[c])
	tool.generate_normals()
	return tool.commit()
