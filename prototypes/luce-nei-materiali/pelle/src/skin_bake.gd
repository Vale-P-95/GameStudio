# PROTOTYPE - NOT FOR PRODUCTION
## Bakes what the skin shader needs to know about the body around each vertex: how much the surface
## bends, how much flesh lies between the vertex and the light on the other side, and where that
## light comes in. Everything is measured with rays inside the mesh, in millimetres, and kept in
## the tangent space of the vertex so that it follows the skeleton.
##
## Contributions are weighed by how rigidly the two ends of a ray move together: where a joint can
## open or close the gap between them, the frozen depth would lie, and the vertex reads as thick.
class_name SkinBake
extends RefCounted

const DIRECTIONS := 32
## Bends tighter than this radius read as this radius (byte range of the curvature).
const CURVATURE_MAX := 0.4
## Depth range of the byte, in units of the red diffusion length.
const DEPTH_MAX := 12.0

## Diffusion length of red light in millimetres (Burley's d), already scaled for the style.
var red_length := 1.05
## Millimetres in one unit of the model.
var unit := 1000.0
## Millimetres of flesh in one of the mesh: a wing is modelled a centimetre thick and stands for a
## membrane a millimetre thin. Only the depth is scaled, not the bend.
var thinness := 1.0
## Beyond this the shadow map of the sun is in charge of what blocks the light.
var near_mm := 60.0
var rays := 96

var _solid: TriangleMesh
var _corners := PackedInt32Array()
var _at := PackedVector3Array()
var _out := PackedVector3Array()
var _area := PackedFloat32Array()
var _bones: Array[PackedInt32Array] = []
var _weights: Array[PackedFloat32Array] = []
var _baked := PackedByteArray()
var _open := PackedInt64Array()
var _cells: Dictionary[Vector3i, PackedInt32Array] = {}
var _sky := PackedVector3Array()
var _inside := PackedVector3Array()
var _todo := PackedInt32Array()
var _step := 0.0

## Results per welded vertex.
var curvature := PackedFloat32Array()
var through := PackedFloat32Array()


## Welds the surfaces of `mesh`; `skin` are those to bake, `others` only block rays.
## Returns, for every surface to bake, the welded index of each of its vertices.
func gather(mesh: ArrayMesh, skin: PackedInt32Array, others: PackedInt32Array) -> Array[PackedInt32Array]:
	var seen: Dictionary[Vector3i, int] = {}
	var maps: Array[PackedInt32Array] = []
	var order := skin.duplicate()
	order.append_array(others)
	for s in order.size():
		var arrays := mesh.surface_get_arrays(order[s])
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var bones := PackedInt32Array()
		var weights := PackedFloat32Array()
		if arrays[Mesh.ARRAY_BONES] != null:
			bones = PackedInt32Array(arrays[Mesh.ARRAY_BONES])
			weights = PackedFloat32Array(arrays[Mesh.ARRAY_WEIGHTS])
		var each := bones.size() / maxi(points.size(), 1)
		var map := PackedInt32Array()
		map.resize(points.size())
		for i in points.size():
			var p := points[i] * unit
			var n := normals[i]
			# Same place and same side: the seams of the texture are one vertex again.
			var key := Vector3i((p * 50.0).round()) * 27 + Vector3i(n.round()) * 9
			key.x += s / maxi(skin.size(), 1) * 13
			var found: int = seen.get(key, -1)
			if found < 0:
				found = _at.size()
				seen[key] = found
				_at.append(p)
				_out.append(n.normalized())
				_area.append(0.0)
				_baked.append(1 if s < skin.size() else 0)
				_bones.append(bones.slice(i * each, (i + 1) * each))
				_weights.append(weights.slice(i * each, (i + 1) * each))
			map[i] = found
		var index := PackedInt32Array()
		if arrays[Mesh.ARRAY_INDEX] != null:
			index = arrays[Mesh.ARRAY_INDEX]
		for t in range(0, index.size() - 2, 3):
			var a := map[index[t]]
			var b := map[index[t + 1]]
			var c := map[index[t + 2]]
			if a == b or b == c or a == c:
				continue
			var third := (_at[b] - _at[a]).cross(_at[c] - _at[a]).length() / 6.0
			if third <= 1e-9:
				continue
			_area[a] += third
			_area[b] += third
			_area[c] += third
			_corners.append_array([a, b, c])
		if s < skin.size():
			maps.append(map)
	return maps


## Runs the bake on all cores.
func run() -> void:
	var faces := PackedVector3Array()
	faces.resize(_corners.size())
	for i in _corners.size():
		faces[i] = _at[_corners[i]]
	_solid = TriangleMesh.new()
	_solid.create_from_faces(faces)
	_sky = directions(DIRECTIONS)
	_inside = directions(rays * 2)
	var skin_area := 0.0
	for i in _at.size():
		if _baked[i] == 1:
			skin_area += _area[i]
			_todo.append(i)
	_step = sqrt(skin_area / maxi(_todo.size(), 1))
	for i in _at.size():
		if _baked[i] == 1:
			var cell := Vector3i((_at[i] / _reach()).floor())
			if not _cells.has(cell):
				_cells[cell] = PackedInt32Array()
			_cells[cell].append(i)
	_open.resize(_at.size())
	curvature.resize(_at.size())
	through.resize(_at.size() * DIRECTIONS)
	for step: Callable in [_find_open, _bake]:
		var group := WorkerThreadPool.add_group_task(step, _todo.size(), 3)
		WorkerThreadPool.wait_for_group_task_completion(group)


## Points spread evenly on the sphere (golden spiral): the same every run.
static func directions(count: int) -> PackedVector3Array:
	var all := PackedVector3Array()
	for i in count:
		var y := 1.0 - (2.0 * i + 1.0) / count
		var turn := i * 2.39996322973
		var r := sqrt(1.0 - y * y)
		all.append(Vector3(r * cos(turn), y, r * sin(turn)))
	return all


## How far to look for the bend: the light's own reach, or a few vertices on a coarse mesh.
func _reach() -> float:
	return maxf(red_length * 5.0, _step * 2.5)


## From which directions the light reaches each vertex past the matter right around it.
func _find_open(k: int) -> void:
	var i := _todo[k]
	var from := _at[i] + _out[i] * 0.15
	var bits := 0
	for d in DIRECTIONS:
		if _sky[d].dot(_out[i]) <= 0.0:
			continue
		if _solid.intersect_segment(from, from + _sky[d] * near_mm).is_empty():
			bits |= 1 << d
	_open[i] = bits


func _bake(k: int) -> void:
	var i := _todo[k]
	curvature[i] = _bend(i)
	# Light that enters on the far side, spreads in the flesh and comes out here: Burley's profile
	# summed over the far surface, seen from the vertex through its solid angle.
	var from := _at[i] - _out[i] * 0.02
	var d := red_length / thinness
	var sums := PackedFloat32Array()
	sums.resize(DIRECTIONS)
	for ray in _inside:
		if ray.dot(_out[i]) >= -0.02:
			continue
		var hit := _solid.intersect_ray(from, ray)
		if hit.is_empty():
			continue
		var to: Vector3 = hit["position"]
		var r := from.distance_to(to)
		if r > d * 18.0:
			continue
		var j := _nearest(int(hit["face_index"]), to)
		var facing := _out[j].dot(ray)
		# Leaving through the inside of another sheet is not coming out in the open.
		if _baked[j] == 0 or facing <= 0.0:
			continue
		# What lies on this same side belongs to the bend of the surface, not to its depth.
		var far := smoothstep(0.35, -0.35, _out[j].dot(_out[i]))
		var share := far * _together(i, j)
		if share <= 0.0:
			continue
		var profile := (exp(-r / d) + exp(-r / (3.0 * d))) / (8.0 * PI * d)
		var weight := profile * r / maxf(facing, 0.12) * share * TAU / rays
		var open := _open[j]
		for s in DIRECTIONS:
			if open & (1 << s):
				sums[s] += weight * _sky[s].dot(_out[j])
	for s in DIRECTIONS:
		through[i * DIRECTIONS + s] = sums[s]


## One over the radius, in millimetres, of the sphere that turns its normals as this patch does.
func _bend(i: int) -> float:
	var reach := _reach()
	var soft := reach * 0.6
	var home := Vector3i((_at[i] / reach).floor())
	var turned := 0.0
	var spread := 1e-6
	for x in 3:
		for y in 3:
			for z in 3:
				for j in _cells.get(home + Vector3i(x - 1, y - 1, z - 1), PackedInt32Array()) as PackedInt32Array:
					var r := _at[i].distance_to(_at[j])
					if r < 1e-3 or r > reach:
						continue
					var same := _out[i].dot(_out[j])
					if same < -0.2:
						continue
					var weight := _area[j] * exp(-r / soft) / r
					turned += weight * 2.0 * (1.0 - same)
					spread += weight * r * r
	return sqrt(turned / spread)


func _nearest(face: int, to: Vector3) -> int:
	var best := _corners[face * 3]
	for c in range(1, 3):
		var other := _corners[face * 3 + c]
		if _at[other].distance_squared_to(to) < _at[best].distance_squared_to(to):
			best = other
	return best


## How much two vertices follow the same bones: 1 rigid, 0 free to move apart.
func _together(i: int, j: int) -> float:
	if _bones[i].is_empty():
		return 1.0
	var shared := 0.0
	for a in _bones[i].size():
		for b in _bones[j].size():
			if _bones[i][a] == _bones[j][b]:
				shared += minf(_weights[i][a], _weights[j][b])
	return smoothstep(0.35, 0.85, shared)


## One vector per vertex: where the light of the far side comes in, as long as what crosses.
## Diffused light has no hard steps: two rounds with the neighbours take away the noise of the rays.
func _gather_far() -> PackedVector3Array:
	var far := PackedVector3Array()
	far.resize(_at.size())
	for i in _todo:
		var sum := Vector3.ZERO
		for s in DIRECTIONS:
			sum += _sky[s] * through[i * DIRECTIONS + s]
		if sum == Vector3.ZERO:
			continue
		var axis := sum.normalized()
		var shared := 0.0
		var whole := 0.0
		for s in DIRECTIONS:
			var cosine := maxf(_sky[s].dot(axis), 0.0)
			shared += through[i * DIRECTIONS + s] * cosine
			whole += cosine * cosine
		far[i] = axis * shared / whole
	for turn in 2:
		var sums := far.duplicate()
		var bends := curvature.duplicate()
		var count := PackedFloat32Array()
		count.resize(_at.size())
		count.fill(1.0)
		for t in range(0, _corners.size(), 3):
			for e in 3:
				var a := _corners[t + e]
				var b := _corners[t + (e + 1) % 3]
				if _baked[a] == 0 or _baked[b] == 0 or _out[a].dot(_out[b]) < 0.3:
					continue
				sums[a] += far[b]
				sums[b] += far[a]
				bends[a] += curvature[b]
				bends[b] += curvature[a]
				count[a] += 1.0
				count[b] += 1.0
		for i in _todo:
			far[i] = sums[i] / count[i]
			curvature[i] = bends[i] / count[i]
	return far


## Fraction that crosses `depth` of flesh, both in units of the red length.
static func slab(depth: float) -> float:
	var e := exp(-depth / 3.0)
	return 0.25 * (e * e * e + 3.0 * e)


static func depth_of(crossed: float) -> float:
	var low := 0.0
	var high := DEPTH_MAX
	for step in 18:
		var middle := (low + high) * 0.5
		if slab(middle) > crossed:
			low = middle
		else:
			high = middle
	return low


## The four bytes of every vertex of a surface (layout in flesh_light.gdshaderinc).
func pack(arrays: Array, map: PackedInt32Array, far: PackedVector3Array) -> PackedByteArray:
	var bytes := PackedByteArray()
	bytes.resize(map.size() * 4)
	var tangents: PackedFloat32Array = arrays[Mesh.ARRAY_TANGENT]
	for v in map.size():
		var i := map[v]
		var n := _out[i]
		var t := Vector3(tangents[v * 4], tangents[v * 4 + 1], tangents[v * 4 + 2])
		var b := n.cross(t) * tangents[v * 4 + 3]
		var crossed := far[i].length()
		var axis := far[i].normalized() if crossed > 1e-6 else -n
		if axis.dot(n) > 0.0:
			axis = (axis - n * axis.dot(n)).normalized()
		bytes[v * 4] = _byte(axis.dot(t) * 0.5 + 0.5)
		bytes[v * 4 + 1] = _byte(axis.dot(b) * 0.5 + 0.5)
		bytes[v * 4 + 2] = _byte(depth_of(crossed) / DEPTH_MAX)
		bytes[v * 4 + 3] = _byte(curvature[i] / CURVATURE_MAX)
	return bytes


static func _byte(value: float) -> int:
	return clampi(roundi(value * 255.0), 0, 255)


## The bytes of each surface of `skin`, in the order of its vertices.
static func bake(mesh: ArrayMesh, skin: PackedInt32Array, others: PackedInt32Array, red: float, near: float, thin: float) -> Array[PackedByteArray]:
	var work := SkinBake.new()
	work.red_length = red
	work.near_mm = near
	work.thinness = thin
	var maps := work.gather(mesh, skin, others)
	work.run()
	var far := work._gather_far()
	var all: Array[PackedByteArray] = []
	for s in skin.size():
		all.append(work.pack(mesh.surface_get_arrays(skin[s]), maps[s], far))
	return all


## The same mesh with the bytes in CUSTOM0 of the baked surfaces.
static func attach(mesh: ArrayMesh, skin: PackedInt32Array, bytes: Array[PackedByteArray]) -> ArrayMesh:
	var made := ArrayMesh.new()
	for s in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(s)
		var flags := 0
		var k := skin.find(s)
		if k >= 0:
			arrays[Mesh.ARRAY_CUSTOM0] = bytes[k]
			flags = Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
		made.surface_set_material(s, mesh.surface_get_material(s))
	return made
