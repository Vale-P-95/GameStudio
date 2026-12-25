# PROTOTYPE - NOT FOR PRODUCTION
## Builds what the card needs of one element: three meshes that turn into each other and one small
## map with the relief and the cavity shading, shared by the three, so that the light on an element
## does not change with its mesh.
class_name ElementShape
extends RefCounted

const LEVELS := 3
const SIDE := 8
const MAP_SIDE := 96
const FIELD_SIDE := 112
const AREA_STEPS := 16
const RAYS := 10
const RAY_STEPS := 4
const RAY_REACH := 0.36

var spec: ElementSpec
var meshes: Array[ArrayMesh] = []
var map: ImageTexture


## The shape of `what`.
static func of(what: ElementSpec) -> ElementShape:
	var shape := ElementShape.new()
	shape.spec = what
	for level in LEVELS:
		shape.meshes.append(
			_lattice(1 << level) if what.kind == ElementSpec.Kind.CELL else _mesh(what, 1 << level)
		)
	if what.kind != ElementSpec.Kind.CELL:
		shape.map = _map(what)
	return shape


## Triangles of a level.
func triangles(level: int) -> int:
	var side := SIDE >> level
	return side * side * 2


## Vertex (i, k) of the mesh that keeps one line in `step`. The tip of a mesh is cut as wide as it
## takes to cover the same area as the true outline: a coarse element leaves no hole at its sides.
static func _place(what: ElementSpec, i: int, k: int, step: int) -> Vector3:
	var a := what.columns()[i]
	var z := what.rows()[k]
	var half := what.outline(z)
	if k == SIDE:
		var from := what.rows()[k - step]
		var area := 0.0
		for s in AREA_STEPS:
			area += what.outline(lerpf(from, 1.0, (s + 0.5) / AREA_STEPS)) / AREA_STEPS
		half = maxf(2.0 * area - what.outline(from), half)
	return Vector3(a * half * 0.5, what.height(a, z, false), z)


## Where the vertex (i, k) of the mesh that keeps one line in `step` lies on the next mesh.
static func _target(what: ElementSpec, i: int, k: int, step: int) -> Vector3:
	var odd_i := step if (i / step) % 2 == 1 else 0
	var odd_k := step if (k / step) % 2 == 1 else 0
	# With both odd it is on the diagonal of the bigger square, which goes from (0,0) to (1,1).
	return (
		(
			_place(what, i - odd_i, k - odd_k, step * 2)
			+ _place(what, i + odd_i, k + odd_k, step * 2)
		)
		* 0.5
	)


static func _mesh(what: ElementSpec, step: int) -> ArrayMesh:
	var places := PackedVector3Array()
	var targets := PackedFloat32Array()
	var normals := PackedVector3Array()
	var indices := PackedInt32Array()
	var side := SIDE / step
	for k in side + 1:
		for i in side + 1:
			places.append(_place(what, i * step, k * step, step))
			var to := _target(what, i * step, k * step, step) if step < 4 else places[-1]
			targets.append_array([to.x, to.y, to.z])
			normals.append(Vector3.UP)
	for k in side:
		for i in side:
			var at := k * (side + 1) + i
			indices.append_array([at, at + 1, at + side + 2, at, at + side + 2, at + side + 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = places
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_CUSTOM0] = targets
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(
		Mesh.PRIMITIVE_TRIANGLES, arrays, [], {},
		Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	)
	return mesh


## The mesh of a cell: only places on a square lattice (-4..4), the shader gives them the outline. In
## CUSTOM0 the two points of the next mesh between which each one lies.
static func _lattice(step: int) -> ArrayMesh:
	var places := PackedVector3Array()
	var ends := PackedFloat32Array()
	var indices := PackedInt32Array()
	var side := SIDE / step
	var middle := SIDE / 2
	for k in side + 1:
		for i in side + 1:
			var odd_i := step if i % 2 == 1 and step < 4 else 0
			var odd_k := step if k % 2 == 1 and step < 4 else 0
			var x := i * step - middle
			var z := k * step - middle
			places.append(Vector3(x, 0, z))
			# The diagonals fall from the middle to the four corners, on every mesh.
			var turned := odd_i > 0 and odd_k > 0 and (x < 0) != (z < 0)
			var flip := -1 if turned else 1
			ends.append_array([x - odd_i, z - odd_k * flip, x + odd_i, z + odd_k * flip])
	for k in side:
		for i in side:
			var at := k * (side + 1) + i
			if (i * 2 < side) == (k * 2 < side):
				indices.append_array([at, at + 1, at + side + 2, at, at + side + 2, at + side + 1])
			else:
				indices.append_array([at, at + 1, at + side + 1, at + 1, at + side + 2, at + side + 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = places
	arrays[Mesh.ARRAY_CUSTOM0] = ends
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(
		Mesh.PRIMITIVE_TRIANGLES, arrays, [], {},
		Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	)
	return mesh


## Height at `x` (widths, 0 = middle) and `z`, with the slope at rest; very low out of the outline.
static func _top(what: ElementSpec, x: float, z: float, fine: bool) -> float:
	if z < 0.0 or z > 1.0:
		return -1.0
	var half := what.outline(z) * 0.5
	if absf(x) >= half or half <= 0.0:
		return -1.0
	return what.height(x / half, z, fine) + what.rest_tilt() * z


## Red, green, blue: normal (x across, y out, z along). Alpha: open sky among the neighbours.
static func _map(what: ElementSpec) -> ImageTexture:
	# The heap of elements at rest around one of them, as heights on a grid 2 x 2 wide.
	var field := PackedFloat32Array()
	field.resize(FIELD_SIDE * FIELD_SIDE)
	var pitch := 1.0 / what.overlap
	var spacing := 1.0 / what.width_fill
	for gz in FIELD_SIDE:
		for gx in FIELD_SIDE:
			var x := (float(gx) / FIELD_SIDE - 0.5) * 2.0
			var z := float(gz) / FIELD_SIDE * 2.0 - 0.5
			var high := -1.0
			for row in range(-4, 5):
				for column in range(-2, 3):
					var shift := (column + (0.5 if posmod(row, 2) == 1 else 0.0)) * spacing
					high = maxf(high, _top(what, x - shift, z - row * pitch, false))
			field[gz * FIELD_SIDE + gx] = high
	var image := Image.create_empty(MAP_SIDE, MAP_SIDE, false, Image.FORMAT_RGBA8)
	var e := 0.5 / MAP_SIDE
	for iz in MAP_SIDE:
		var z := clampf((iz + 0.5) / MAP_SIDE, e, 1.0 - e)
		var half := maxf(what.outline(z) * 0.5, 0.02)
		for ix in MAP_SIDE:
			var x := (ix + 0.5) / MAP_SIDE - 0.5
			# Out of the outline the edge goes on, for the coarser copies of the map.
			x = clampf(x, -half * 0.99, half * 0.99)
			var here := what.height(x / half, z, true)
			var dx := (what.height((x + e) / half, z, true) - what.height((x - e) / half, z, true)) / (2.0 * e)
			var dz := (
				(
					what.height(x / maxf(what.outline(z + e) * 0.5, 0.02), z + e, true)
					- what.height(x / maxf(what.outline(z - e) * 0.5, 0.02), z - e, true)
				)
				/ (2.0 * e)
			)
			dx = clampf(dx, -1.5, 1.5)
			dz = clampf(dz, -1.5, 1.5)
			var n := Vector3(-dx, 1.0, -dz).normalized()
			var sky := _sky(what, field, x, z, here + what.rest_tilt() * z)
			image.set_pixel(ix, iz, Color(n.x * 0.5 + 0.5, n.y * 0.5 + 0.5, n.z * 0.5 + 0.5, sky))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


## Part of the sky seen from a point, walking the heights in RAYS directions.
static func _sky(what: ElementSpec, field: PackedFloat32Array, x: float, z: float, h: float) -> float:
	var open := 0.0
	for r in RAYS:
		var way := Vector2.from_angle(TAU * (r + 0.5) / RAYS)
		var horizon := 0.0
		for s in RAY_STEPS:
			var far := RAY_REACH * pow(float(s + 1) / RAY_STEPS, 1.6)
			var gx := clampi(int(((x + way.x * far) * 0.5 + 0.5) * FIELD_SIDE), 0, FIELD_SIDE - 1)
			var gz := clampi(int((z + way.y * far + 0.5) * 0.5 * FIELD_SIDE), 0, FIELD_SIDE - 1)
			var rise := field[gz * FIELD_SIDE + gx] - h
			horizon = maxf(horizon, rise / sqrt(rise * rise + far * far))
		open += 1.0 - horizon
	return open / RAYS
