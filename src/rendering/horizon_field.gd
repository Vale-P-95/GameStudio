## Builds the height field of a land for HorizonShadowMap, seen from above: ground, solid tops
## (roofs, rocks) and the interval between base and top of the tree crowns. It touches no node and
## no server, so `compose` can run on another thread; HorizonScan collects its jobs from the scene.
class_name HorizonField
extends RefCounted

## No crown in a cell: top far under base.
const NO_TOP := -1000.0
const NO_BASE := 1000.0
## Occluders lower than this (m) are left to Godot's near shadow.
const MIN_HEIGHT := 1.2
## Leaves standing lower than this (m) are a bush: solid down to the ground.
const MIN_TREE := 3.0
## Points sampled on a mesh for every cell it covers, at the size it has in the land, between the
## two limits: with fewer a roof gets holes.
const POINTS_PER_CELL := 4.0
const MIN_SAMPLES := 32
const MAX_SAMPLES := 24000
## Half the thickness (m) a single point of a crown has.
const LEAF_DEPTH := 0.25


## One mesh of the land with every place it stands in.
class Job:
	## Triangles as plain points, three by three: leaves, and everything else.
	var leaves := PackedVector3Array()
	var solid := PackedVector3Array()
	## Surfaces still as they come from the mesh: points, order of the corners, made of leaves.
	var surfaces: Array[Array] = []
	var box := AABB()
	var spots: Array[Transform3D] = []

	## Adds a surface as the mesh gives it. `order` may be empty: every three points a triangle.
	func add_surface(points: PackedVector3Array, order: PackedInt32Array, leafy: bool) -> void:
		var corners := points
		if not order.is_empty():
			corners = PackedVector3Array()
			corners.resize(order.size())
			for i in order.size():
				corners[i] = points[order[i]]
		if leafy:
			leaves.append_array(corners)
		else:
			solid.append_array(corners)

	## Turns the surfaces HorizonScan has read into triangles.
	func unfold() -> void:
		for surface: Array in surfaces:
			add_surface(surface[0], surface[1], surface[2])
		surfaces.clear()


## RGBA per cell: ground, solid top, crown top, crown base.
var data := PackedFloat32Array()
var size: int
var cell: float
var max_height := 0.0
## Instances high enough to be written.
var stamped := 0
## Half float mips ready for the card, filled by `compose`.
var packed: Array[PackedByteArray] = []
## Set from outside to give up a `compose` that is running.
var stop := false


## A square field of `side` cells of `metres` each, centred on the origin. `height_at` gives the
## ground height at (x, z); without it the ground comes later from `lay_ground`.
func _init(side: int, metres: float, height_at := Callable()) -> void:
	size = side
	cell = metres
	if not height_at.is_valid():
		return
	data.resize(side * side * 4)
	for z in side:
		for x in side:
			var at := _centre(x, z)
			_set_ground((z * side + x) * 4, height_at.call(at.x, at.y))


## The whole work, for another thread: ground, occluders and mips.
func compose(heights: PackedFloat32Array, width: int, jobs: Array[Job]) -> void:
	lay_ground(heights, width)
	for job in jobs:
		if stop:
			return
		job.unfold()
		add(job)
	pack()


## Ground from a square grid of `width` heights as wide as the field, its first point on the
## corner of the field: the way Terrain3D keeps them.
func lay_ground(heights: PackedFloat32Array, width: int) -> void:
	data.resize(size * size * 4)
	var step := float(width) / size
	var columns := PackedInt32Array()
	var parts := PackedFloat32Array()
	for x in size:
		var at := (x + 0.5) * step
		columns.append(mini(int(at), width - 2))
		parts.append(at - columns[x])
	for z in size:
		if stop:
			return
		var v := parts[z]
		var row := columns[z] * width
		for x in size:
			var i := row + columns[x]
			var u := parts[x]
			var upper := heights[i] * (1.0 - u) + heights[i + 1] * u
			var lower := heights[i + width] * (1.0 - u) + heights[i + width + 1] * u
			_set_ground((z * size + x) * 4, upper * (1.0 - v) + lower * v)


## Writes a mesh in every place it stands in.
func add(job: Job) -> void:
	var largest := 0.0
	for spot in job.spots:
		largest = maxf(largest, _scale_of(spot))
	var clouds: Array[PackedVector3Array] = [
		cloud(job.leaves, largest / cell), cloud(job.solid, largest / cell)
	]
	# Smaller copies of the same mesh need fewer of its points.
	var thinner: Dictionary[int, Array] = {1: clouds}
	for spot in job.spots:
		if stop:
			return
		var high := (spot * job.box).size.y
		if high < MIN_HEIGHT:
			continue
		stamped += 1
		var step := 1
		while step < 64 and _scale_of(spot) * 2.0 * sqrt(step) <= largest:
			step *= 4
		if not thinner.has(step):
			thinner[step] = [_thinned(clouds[0], step), _thinned(clouds[1], step)]
		var pair: Array = thinner[step]
		if job.leaves.is_empty() or high < MIN_TREE:
			stamp_solid(spot * (pair[0] as PackedVector3Array))
			stamp_solid(spot * (pair[1] as PackedVector3Array))
		else:
			# The trunk is left out: it is far narrower than a cell, and would close with a wall
			# the air under the crown.
			stamp_crown(spot * (pair[0] as PackedVector3Array))


## Raises the solid top of the cells under `points`.
func stamp_solid(points: PackedVector3Array) -> void:
	for point in points:
		var k := _index(point.x, point.z)
		# Under the ground there are rooms and roots: no shadow.
		if k < 0 or point.y < data[k] + 0.2:
			continue
		if point.y > data[k + 1]:
			data[k + 1] = point.y
			max_height = maxf(max_height, point.y)


## Widens the crown interval of the cells under `points`.
func stamp_crown(points: PackedVector3Array) -> void:
	for point in points:
		var k := _index(point.x, point.z)
		if k < 0 or point.y < data[k] + 0.2:
			continue
		data[k + 2] = maxf(data[k + 2], point.y + LEAF_DEPTH)
		data[k + 3] = minf(data[k + 3], point.y - LEAF_DEPTH)
		max_height = maxf(max_height, point.y + LEAF_DEPTH)


## Ground, solid top, crown top and crown base of the cell under (x, z).
func at(x: float, z: float) -> Vector4:
	var k := _index(x, z)
	if k < 0:
		return Vector4(0.0, 0.0, NO_TOP, NO_BASE)
	return Vector4(data[k], data[k + 1], data[k + 2], data[k + 3])


## The mip pyramid the compute shader reads: highest ground, solid and crown top, lowest base.
func mips() -> Array[PackedFloat32Array]:
	var levels: Array[PackedFloat32Array] = [data]
	var side := size
	while side > 1 and not stop:
		var from: PackedFloat32Array = levels[-1]
		var half := side / 2
		var to := PackedFloat32Array()
		to.resize(half * half * 4)
		for z in half:
			for x in half:
				var out := (z * half + x) * 4
				var a := (z * 2 * side + x * 2) * 4
				var b := a + side * 4
				for c in 3:
					to[out + c] = maxf(
						maxf(from[a + c], from[a + 4 + c]), maxf(from[b + c], from[b + 4 + c])
					)
				to[out + 3] = minf(minf(from[a + 3], from[a + 7]), minf(from[b + 3], from[b + 7]))
		levels.append(to)
		side = half
	return levels


## Fills `packed` with the mips in half floats.
func pack() -> void:
	packed.clear()
	var side := size
	for level in mips():
		var image := Image.create_from_data(
			side, side, false, Image.FORMAT_RGBAF, level.to_byte_array()
		)
		image.convert(Image.FORMAT_RGBAH)
		packed.append(image.get_data())
		side = maxi(side / 2, 1)


## Points spread by area over triangles, the same every run. `cells` is how many cells of the field
## a unit of the mesh is long.
static func cloud(faces: PackedVector3Array, cells: float) -> PackedVector3Array:
	var areas := PackedFloat32Array()
	var total := 0.0
	for i in range(0, faces.size() - 2, 3):
		total += (faces[i + 1] - faces[i]).cross(faces[i + 2] - faces[i]).length() * 0.5
		areas.append(total)
	var points := PackedVector3Array()
	if total <= 0.0:
		return points
	var covered := total * cells * cells
	var wanted := clampi(int(covered * POINTS_PER_CELL), MIN_SAMPLES, MAX_SAMPLES)
	points.resize(wanted)
	var face := 0
	for n in wanted:
		var mark := (n + 0.5) / wanted * total
		while areas[face] < mark and face < areas.size() - 1:
			face += 1
		var u := fposmod(n * 0.7548776662, 1.0)
		var v := fposmod(n * 0.5698402909, 1.0)
		if u + v > 1.0:
			u = 1.0 - u
			v = 1.0 - v
		var a := faces[face * 3]
		points[n] = a + (faces[face * 3 + 1] - a) * u + (faces[face * 3 + 2] - a) * v
	return points


static func _thinned(points: PackedVector3Array, step: int) -> PackedVector3Array:
	step = clampi(points.size() / MIN_SAMPLES, 1, step)
	var out := PackedVector3Array()
	for i in range(0, points.size(), step):
		out.append(points[i])
	return out


static func _scale_of(spot: Transform3D) -> float:
	var axes := spot.basis.get_scale().abs()
	return maxf(axes.x, maxf(axes.y, axes.z))


func _set_ground(k: int, ground: float) -> void:
	if is_nan(ground):
		ground = 0.0
	data[k] = ground
	data[k + 1] = ground
	data[k + 2] = NO_TOP
	data[k + 3] = NO_BASE
	max_height = maxf(max_height, ground)


func _centre(x: int, z: int) -> Vector2:
	return (Vector2(x, z) + Vector2.ONE * 0.5) * cell - Vector2.ONE * (size * cell * 0.5)


func _index(x: float, z: float) -> int:
	var i := floori(x / cell + size * 0.5)
	var j := floori(z / cell + size * 0.5)
	return (j * size + i) * 4 if i >= 0 and j >= 0 and i < size and j < size else -1
