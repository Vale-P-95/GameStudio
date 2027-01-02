extends RefCounted
## The largest ship that comes to the old mole (D-146), a cog like the one of Bremen, as a solid in
## true size: 23.3 m long, 7.6 m wide. Her draught is an estimate (design/levels/narrows/
## barche-e-molo.md). Bow on +X, origin at the waterline amidships.

const WAYS := "res://src/levels/narrows_porto/data/rotta_navi.json"
const LENGTH := 23.3
const WIDTH := 7.6
const DRAUGHT := 2.3
## How high her side stands over the water (m).
const SIDE := 2.4
## And over her deck.
const BULWARK := 0.9
const STATIONS := 12

static var _solid: ConvexPolygonShape3D


## Half her width at `along`, from -1 (stern) to 1 (bow): the same line as in spazio_barche.py.
static func half_width(along: float) -> float:
	if along > 0.1:
		return WIDTH / 2.0 * (1.0 - pow((along - 0.1) / 0.9, 2.2))
	return WIDTH / 2.0 * (1.0 - 0.75 * pow(maxf((-along - 0.2) / 0.8, 0.0), 2.5))


## Her outline seen from above, x along her, y across.
static func outline() -> PackedVector2Array:
	var line := PackedVector2Array()
	for side: float in [1.0, -1.0]:
		for i in STATIONS + 1:
			var along := side * (2.0 * i / STATIONS - 1.0)
			line.append(Vector2(along * LENGTH / 2.0, side * half_width(along)))
	return line


static func solid() -> ConvexPolygonShape3D:
	if _solid == null:
		var points := PackedVector3Array()
		for at in outline():
			points.append(Vector3(at.x, -DRAUGHT, at.y))
			points.append(Vector3(at.x, SIDE, at.y))
		_solid = ConvexPolygonShape3D.new()
		_solid.points = points
	return _solid


## The same shape to look at: sides, and a deck a little under their edge.
static func drawn() -> ArrayMesh:
	var line := outline()
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	for i in line.size():
		var from := line[i]
		var to := line[(i + 1) % line.size()]
		var low := [Vector3(from.x, -DRAUGHT, from.y), Vector3(to.x, -DRAUGHT, to.y)]
		var high := [Vector3(from.x, SIDE, from.y), Vector3(to.x, SIDE, to.y)]
		for corner: Vector3 in [low[0], high[0], high[1], low[0], high[1], low[1]]:
			tool.add_vertex(corner)
		for corner: Vector3 in [low[0], high[1], high[0], low[0], low[1], high[1]]:
			tool.add_vertex(corner)
		for corner: Vector3 in [Vector3(0.0, SIDE, 0.0), high[1], high[0]]:
			tool.add_vertex(corner + Vector3.DOWN * BULWARK)
		for corner: Vector3 in [Vector3(0.0, SIDE, 0.0), high[0], high[1]]:
			tool.add_vertex(corner + Vector3.DOWN * BULWARK)
	tool.generate_normals()
	return tool.commit()


## Where the bottom is looked for under her: her edge, and the line of her keel.
static func keel_spots() -> PackedVector3Array:
	var spots := PackedVector3Array()
	for at in outline():
		spots.append(Vector3(at.x, 0.0, at.y))
		spots.append(Vector3(at.x, 0.0, 0.0))
	return spots


## The pose a part of the way from one (x, z, degrees from east towards south) to another.
static func between(from: Array, to: Array, part: float, tide: float) -> Transform3D:
	var turn := lerp_angle(deg_to_rad(from[2]), deg_to_rad(to[2]), part)
	var x := lerpf(from[0], to[0], part)
	return Transform3D(Basis(Vector3.UP, -turn), Vector3(x, tide, lerpf(from[1], to[1], part)))
