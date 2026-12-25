# PROTOTYPE - NOT FOR PRODUCTION
## Bakes the path field of a body: for every vertex, how much matter a ray crosses before it
## finds the open air, as a function of direction, d(w) = max(c0 + c.w, 0) in metres. Rays run
## inside the mesh, through every shell it is made of, and count each stretch by its matter.
class_name PathBake
extends RefCounted

## Directions of the sphere. Half of them look up, and those weigh more: the sun never sets
## under the feet of the ice.
const RAYS := 96
const BELOW_WEIGHT := 0.2
## Vertices start a little inside, or the ray would leave through the face they stand on (m).
const INSET := 0.006
## Shorter ways than this are only the inset leaving through its own face (m).
const OPEN := 0.03
const MOST_SHELLS := 24
## Matter that lets nothing through counts as this many metres.
const OPAQUE := 50.0


## One body of matter: triangles (three points each, outward faces) and `weight`, the metres of
## the reference matter that let through as little light as one metre of this one.
class Shell:
	var faces: PackedVector3Array
	var weight := 1.0

	func _init(some_faces: PackedVector3Array, some_weight := 1.0) -> void:
		faces = some_faces
		weight = some_weight


var _tree := TriangleMesh.new()
var _normals := PackedVector3Array()
var _weights := PackedFloat32Array()
var _shell_of := PackedInt32Array()
var _shell_count := 0
var _reach := 1.0
var _ways := PackedVector3Array()


func _init(shells: Array[Shell]) -> void:
	var all := PackedVector3Array()
	var box := AABB()
	for s in shells.size():
		var shell := shells[s]
		for i in range(0, shell.faces.size(), 3):
			var a := shell.faces[i]
			var way := (shell.faces[i + 2] - a).cross(shell.faces[i + 1] - a)
			if way.length_squared() < 1e-14:
				continue
			all.append_array([a, shell.faces[i + 1], shell.faces[i + 2]])
			_normals.append(way.normalized())
			_weights.append(shell.weight)
			_shell_of.append(s)
			box = AABB(a, Vector3.ZERO) if _normals.size() == 1 else box.expand(a)
			box = box.expand(shell.faces[i + 1]).expand(shell.faces[i + 2])
	_shell_count = shells.size()
	_tree.create_from_faces(all)
	_reach = box.size.length() + 1.0
	_ways = sphere(RAYS)


## Even directions on the sphere (golden spiral).
static func sphere(count: int) -> PackedVector3Array:
	var ways := PackedVector3Array()
	for i in count:
		var y := 1.0 - 2.0 * (i + 0.5) / count
		var turn := i * PI * (3.0 - sqrt(5.0))
		var side := sqrt(1.0 - y * y)
		ways.append(Vector3(cos(turn) * side, y, sin(turn) * side))
	return ways


## Metres of matter between `from` and the open air along `way`, the brute-force answer. Shells
## may overlap and may lack a bottom: the count of ways out minus ways in tells which shells the
## start lies in, and overlapping matter is counted once, the densest first.
func distance_out(from: Vector3, way: Vector3) -> float:
	var at := from
	var far := from + way * _reach
	var cuts: Array[Vector2i] = []
	var spots := PackedFloat32Array()
	for step in MOST_SHELLS:
		var hit := _tree.intersect_segment(at, far)
		if hit.is_empty():
			break
		var face: int = hit["face_index"]
		var out := 1 if _normals[face].dot(way) > 0.0 else -1
		spots.append((hit["position"] as Vector3).distance_to(from))
		cuts.append(Vector2i(face, out))
		at = (hit["position"] as Vector3) + way * 0.0004
	var depth := PackedInt32Array()
	depth.resize(_shell_count)
	for cut in cuts:
		depth[_shell_of[cut.x]] += cut.y
	var weight_of := PackedFloat32Array()
	weight_of.resize(_shell_count)
	for cut in cuts:
		weight_of[_shell_of[cut.x]] = _weights[cut.x]
	var crossed := 0.0
	var before := 0.0
	for i in cuts.size():
		var densest := 0.0
		for s in _shell_count:
			if depth[s] > 0:
				densest = maxf(densest, weight_of[s])
		crossed += (spots[i] - before) * densest
		before = spots[i]
		depth[_shell_of[cuts[i].x]] -= cuts[i].y
	return minf(crossed, OPAQUE)


## The four numbers of the field at a point: (c.x, c.y, c.z, c0). The fit works where light still
## comes through (`fade` metres is a third of it) and lets the outward half go below zero, where
## the shader clamps it.
func field_at(point: Vector3, normal: Vector3, fade: float) -> Vector4:
	var from := point - normal * INSET
	var found := PackedFloat32Array()
	for way in _ways:
		found.append(minf(distance_out(from, way), fade * 4.0))
	return fit(_ways, found, fade)


static func fit(ways: PackedVector3Array, found: PackedFloat32Array, fade: float) -> Vector4:
	var best := Vector4.ZERO
	for turn in 6:
		# Normal equations of the weighted least squares, four unknowns.
		var rows: Array[Vector4] = [Vector4.ZERO, Vector4.ZERO, Vector4.ZERO, Vector4.ZERO]
		var right := Vector4.ZERO
		for i in ways.size():
			var x := Vector4(ways[i].x, ways[i].y, ways[i].z, 1.0)
			# First the ways that do cross matter, then only the open ways that came out wrong.
			if found[i] < OPEN and (turn == 0 or best.dot(x) <= 0.0):
				continue
			var w := (exp(-found[i] / fade) + 0.03) * (1.0 if ways[i].y > -0.1 else BELOW_WEIGHT)
			for r in 4:
				rows[r] += x * (x[r] * w)
			right += x * (found[i] * w)
		for r in 4:
			rows[r][r] += 1e-4
		best = _solve(rows, right)
	return best


static func _solve(rows: Array[Vector4], right: Vector4) -> Vector4:
	for c in 4:
		var pivot := c
		for r in range(c + 1, 4):
			if absf(rows[r][c]) > absf(rows[pivot][c]):
				pivot = r
		var row := rows[c]
		rows[c] = rows[pivot]
		rows[pivot] = row
		var value := right[c]
		right[c] = right[pivot]
		right[pivot] = value
		for r in range(c + 1, 4):
			var share := rows[r][c] / rows[c][c]
			rows[r] -= rows[c] * share
			right[r] -= right[c] * share
	var x := Vector4.ZERO
	for c in range(3, -1, -1):
		var sum := right[c]
		for k in range(c + 1, 4):
			sum -= rows[c][k] * x[k]
		x[c] = sum / rows[c][c]
	return x


## Four numbers to four bytes, `span` metres for the full scale.
static func pack(field: Vector4, span: float) -> PackedByteArray:
	var bytes := PackedByteArray()
	for i in 3:
		bytes.append(roundi(clampf(field[i] / span * 0.5 + 0.5, 0.0, 1.0) * 255.0))
	bytes.append(roundi(clampf(field.w / span, 0.0, 1.0) * 255.0))
	return bytes


## Splits every edge longer than `limit`: the field lives on the vertices, and the middle of a
## big flat facet must know it is thicker than its rim. Edges are split the same way on both
## sides, so no crack opens. `arrays` holds position, normal and colour per corner (unindexed).
static func split(arrays: Dictionary, limit: float) -> Dictionary:
	var now := arrays
	for turn in 7:
		var next := {"at": PackedVector3Array(), "normal": PackedVector3Array(), "colour": PackedColorArray()}
		var cut := false
		for i in range(0, now["at"].size(), 3):
			var long: Array[bool] = []
			for e in 3:
				long.append(now["at"][i + e].distance_to(now["at"][i + (e + 1) % 3]) > limit)
			var count := long.count(true)
			cut = cut or count > 0
			# Corners 0-2 and middles 3-5 (3 lies between 0 and 1).
			match count:
				0:
					_corners(now, next, i, [0, 1, 2])
				3:
					_corners(now, next, i, [0, 3, 5, 3, 1, 4, 5, 4, 2, 3, 4, 5])
				1:
					var e := long.find(true)
					_corners(now, next, i, _turned([0, 3, 2, 3, 1, 2], e))
				2:
					var e := long.find(false)
					# The whole edge is 0-1 after the turn.
					_corners(now, next, i, _turned([0, 1, 4, 0, 4, 5, 5, 4, 2], e))
		now = next
		if not cut:
			break
	return now


static func _turned(order: Array, e: int) -> Array:
	return order.map(func(k: int) -> int: return (k + e) % 3 if k < 3 else 3 + (k - 3 + e) % 3)


static func _corners(from: Dictionary, to: Dictionary, i: int, order: Array) -> void:
	for k: int in order:
		for key: String in ["at", "normal", "colour"]:
			if k < 3:
				to[key].append(from[key][i + k])
			else:
				var half: Variant = (from[key][i + k - 3] + from[key][i + (k - 2) % 3]) * 0.5
				to[key].append(half.normalized() if key == "normal" else half)


## A mesh with the field in CUSTOM0 (four bytes a vertex) and, for the comparison, the plain
## thickness against the normal in COLOR.a. `corners` as in `split`.
func dress(corners: Dictionary, fade: float, span: float) -> ArrayMesh:
	var smooth := {}
	for i in corners["at"].size():
		var key: Vector3 = corners["at"][i].snappedf(0.002)
		smooth[key] = smooth.get(key, Vector3.ZERO) + corners["normal"][i]
	var known := {}
	var custom := PackedByteArray()
	var colours: PackedColorArray = corners["colour"]
	for i in corners["at"].size():
		var key: Vector3 = corners["at"][i].snappedf(0.002)
		if not known.has(key):
			var normal: Vector3 = smooth[key].normalized()
			if normal == Vector3.ZERO:
				normal = corners["normal"][i]
			var thick := distance_out(corners["at"][i] - normal * INSET, -normal)
			known[key] = [pack(field_at(corners["at"][i], normal, fade), span), thick]
		custom.append_array(known[key][0])
		colours[i].a = clampf(known[key][1] / span, 0.0, 1.0)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = corners["at"]
	arrays[Mesh.ARRAY_NORMAL] = corners["normal"]
	arrays[Mesh.ARRAY_COLOR] = colours
	arrays[Mesh.ARRAY_CUSTOM0] = custom
	var made := ArrayMesh.new()
	var flags := Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
	return made
