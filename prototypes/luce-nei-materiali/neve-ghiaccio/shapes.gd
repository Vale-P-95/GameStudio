# PROTOTYPE - NOT FOR PRODUCTION
## The generated pieces of the demo: a snowfield with crest, prints and a hole, a drift with an
## overhang, a wall of ice of uneven thickness and its icicles. Same numbers at every run.
class_name DemoShapes
extends RefCounted

const FIELD := 8.0
const CELLS := 512
const HOLE := Vector3(1.55, 1.15, 0.27)
const HOLE_DEEP := 0.55


static func height(x: float, z: float) -> float:
	var up := 0.05 * sin(x * 1.3 + z * 0.4) + 0.035 * sin(z * 2.1 - x * 0.7)
	up += 0.008 * sin(x * 7.0 + 2.0 * sin(z * 3.0)) * sin(z * 5.0 + x)
	# A dune of the wind: long slope towards the sun, short steep lee towards the eye.
	var crest := -0.75 + 0.42 * sin(x * 0.85 + 0.4) + 0.05 * sin(x * 4.0)
	var tall := 0.85 * smoothstep(-4.6, -1.5, x) * (1.0 - 0.55 * smoothstep(1.2, 3.8, x))
	tall *= 0.9 + 0.1 * sin(x * 2.3)
	var from := z - crest
	# Blown sharp: the last hand of the crest is a blade.
	if from < 0.0:
		up += tall * (0.62 / (1.0 + from * from / 1.4) + 0.38 * exp(from / 0.2))
	else:
		up += tall * pow(maxf(0.0, 1.0 - from / 0.62), 1.9)
	up -= HOLE_DEEP * (1.0 - smoothstep(0.72, 1.12, Vector2(x - HOLE.x, z - HOLE.y).length() / HOLE.z))
	for i in 9:
		var side := 0.13 if i % 2 == 0 else -0.13
		var foot := Vector2(-2.3 + i * 0.36 + side * 0.5, 3.1 - i * 0.29 + side)
		var way := Vector2(0.36, -0.29).normalized()
		var off := Vector2(x, z) - foot
		var at := Vector2(off.dot(way) / 0.17, off.cross(way) / 0.075)
		var far := at.length()
		up -= 0.13 * (1.0 - smoothstep(0.72, 1.12, far))
		up += 0.018 * exp(-pow((far - 1.35) / 0.25, 2.0))
	var rim := maxf(absf(x), absf(z)) / (FIELD * 0.5)
	return up * (1.0 - smoothstep(0.86, 0.98, rim))


static func height_image() -> Image:
	var values := PackedFloat32Array()
	values.resize(CELLS * CELLS)
	for j in CELLS:
		for i in CELLS:
			values[j * CELLS + i] = height(
				((i + 0.5) / CELLS - 0.5) * FIELD, ((j + 0.5) / CELLS - 0.5) * FIELD
			)
	var image := Image.create_from_data(CELLS, CELLS, false, Image.FORMAT_RF, values.to_byte_array())
	image.generate_mipmaps()
	return image


static func snowfield(image: Image) -> ArrayMesh:
	var values := image.get_data().to_float32_array()
	var points := PackedVector3Array()
	var normals := PackedVector3Array()
	var order := PackedInt32Array()
	var step := FIELD / CELLS
	for j in CELLS:
		for i in CELLS:
			var here := j * CELLS + i
			points.append(
				Vector3(((i + 0.5) / CELLS - 0.5) * FIELD, values[here], ((j + 0.5) / CELLS - 0.5) * FIELD)
			)
			var left := values[here - 1] if i > 0 else values[here]
			var right := values[here + 1] if i < CELLS - 1 else values[here]
			var back := values[here - CELLS] if j > 0 else values[here]
			var front := values[here + CELLS] if j < CELLS - 1 else values[here]
			normals.append(Vector3(left - right, 2.0 * step, back - front).normalized())
			if i < CELLS - 1 and j < CELLS - 1:
				order.append_array(
					[here, here + 1, here + CELLS, here + 1, here + CELLS + 1, here + CELLS]
				)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = order
	var made := ArrayMesh.new()
	made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return made


## A grid of points folded into a closed skin: `place` gives the point of (u, v) in 0..1.
## v goes round when `round_v`. Returned as corners for PathBake.split.
static func skin(place: Callable, across: int, along: int, round_v: bool) -> Dictionary:
	var points := []
	for i in across + 1:
		var row := PackedVector3Array()
		for j in along + 1:
			row.append(place.call(float(i) / across, float(j % along if round_v else j) / along))
		points.append(row)
	var smooth := {}
	var corners := PackedVector3Array()
	for i in across:
		for j in along:
			var a: Vector3 = points[i][j]
			var b: Vector3 = points[i + 1][j]
			var c: Vector3 = points[i + 1][j + 1]
			var d: Vector3 = points[i][j + 1]
			for face: Array in [[a, b, c], [a, c, d]]:
				var way: Vector3 = (face[2] - face[0]).cross(face[1] - face[0])
				if way.length_squared() < 1e-14:
					continue
				corners.append_array(face)
				for point: Vector3 in face:
					var key := point.snappedf(0.0005)
					smooth[key] = smooth.get(key, Vector3.ZERO) + way
	var normals := PackedVector3Array()
	var colours := PackedColorArray()
	for point in corners:
		normals.append((smooth[point.snappedf(0.0005)] as Vector3).normalized())
		colours.append(Color.WHITE)
	return {"at": corners, "normal": normals, "colour": colours}


## A drift that the wind has curled over: a thin lip in front of a hollow.
static func cornice() -> Dictionary:
	var outline: Array[Vector2] = [
		Vector2(-1.5, -0.1), Vector2(-0.95, 0.22), Vector2(-0.45, 0.62), Vector2(-0.05, 0.86),
		Vector2(0.24, 0.93), Vector2(0.44, 0.80), Vector2(0.50, 0.62), Vector2(0.455, 0.64),
		Vector2(0.38, 0.75), Vector2(0.16, 0.70), Vector2(0.0, 0.4), Vector2(0.08, 0.16),
		Vector2(0.35, -0.1), Vector2(-0.5, -0.12)
	]
	var place := func(u: float, v: float) -> Vector3:
		var spot := v * outline.size()
		var k := int(spot)
		var n := outline.size()
		var at := outline[k % n].cubic_interpolate(
			outline[(k + 1) % n], outline[(k - 1 + n) % n], outline[(k + 2) % n], spot - k
		)
		var x := (u - 0.5) * 3.6
		var ends := sin(PI * clampf(u * 1.0, 0.0, 1.0))
		var tall := pow(ends, 0.55) * (0.92 + 0.1 * sin(x * 2.2 + 1.0))
		var lip := smoothstep(0.55, 0.95, at.y) * (0.07 * sin(x * 3.1) + 0.03 * sin(x * 8.0))
		return Vector3(x, at.y * tall, at.x * lerpf(0.45, 1.0, ends) + lip + 0.15 * sin(x * 0.9))
	var made := skin(place, 72, 84, true)
	face_out(made)
	return made


## The mouth of an ice cave, 5 by 3 metres: a curtain from a hand to more than a metre thick,
## low on the left, under a lintel with icicles. Three shells that overlap, like the game kit.
static func ice_mouth() -> Array[Dictionary]:
	var curtain := func(u: float, v: float) -> Vector3:
		var x := (u - 0.5) * 5.0
		var turn := v * TAU
		var top := 1.1 + 2.0 * smoothstep(-0.5, 0.7, x) + 2.0 * smoothstep(-1.7, -2.1, x)
		top += 0.16 * sin(x * 6.0) + 0.1 * sin(x * 13.0)
		var y := -0.1 + (top + 0.1) * (0.5 - 0.5 * cos(turn))
		var front := sin(turn) > 0.0
		var full := pow(absf(sin(turn)), 0.4)
		var thin := 0.5 + 0.5 * sin(x * 1.9 + y * 0.9 + 0.2)
		var thick := 0.12 + 0.85 * thin * thin + 0.5 * smoothstep(1.0, 0.0, y)
		var cut := absf(fposmod(x * 0.8 + y * 0.35, 1.0) - 0.5) * 0.20
		cut += absf(fposmod(x * 0.37 - y * 0.9, 1.0) - 0.5) * 0.14
		var z := (thick * 0.5 + (cut if front else 0.4 * cut)) * full
		return Vector3(x, y, (z if front else -z) * pow(clampf(sin(PI * u) * 4.0, 0.0, 1.0), 0.5))
	var lintel := func(u: float, v: float) -> Vector3:
		var x := (u - 0.5) * 5.6
		var turn := v * TAU
		var r := pow(clampf(sin(PI * u) * 5.0, 0.0, 1.0), 0.5)
		r *= 0.9 + 0.16 * sin(x * 3.0 + 2.0 * sin(turn)) + 0.08 * sin(x * 8.0 + turn * 3.0)
		return Vector3(x, 3.0 - cos(turn) * 0.36 * r, sin(turn) * 0.62 * r)
	var parts: Array[Dictionary] = [skin(curtain, 90, 84, true), skin(lintel, 70, 30, true), icicles()]
	for part in parts:
		face_out(part)
		for i in part["at"].size():
			# The gradient of the kit: turquoise above, deep blue at the foot.
			var high := clampf(part["at"][i].y / 3.0, 0.0, 1.0)
			part["colour"][i] = Color(0.03, 0.15, 0.36).lerp(Color(0.10, 0.36, 0.58), high)
	return parts


static func icicles() -> Dictionary:
	var all := {"at": PackedVector3Array(), "normal": PackedVector3Array(), "colour": PackedColorArray()}
	for i in 15:
		var x := -2.2 + i * 0.3 + 0.08 * sin(i * 5.0)
		var long := 0.55 + 0.8 * absf(sin(i * 2.4 + 0.5))
		var wide := 0.05 + 0.06 * absf(sin(i * 1.7))
		var place := func(u: float, v: float) -> Vector3:
			var turn := v * TAU
			var r := wide * pow(1.0 - u, 0.75) * (1.0 + 0.13 * sin(u * 34.0 + i)) * minf(1.0, u * 40.0)
			return Vector3(x + cos(turn) * r, 2.85 - u * long, 0.3 + 0.12 * sin(i * 3.0) + sin(turn) * r)
		var one := skin(place, 26, 12, true)
		for key: String in all:
			all[key].append_array(one[key])
	return all


## Turns a closed skin so that its faces look outwards (Godot fronts are clockwise).
static func face_out(corners: Dictionary) -> void:
	var points: PackedVector3Array = corners["at"]
	var volume := 0.0
	for i in range(0, points.size(), 3):
		volume += points[i].dot(points[i + 2].cross(points[i + 1]))
	if volume > 0.0:
		return
	for i in range(0, points.size(), 3):
		var kept := points[i + 1]
		points[i + 1] = points[i + 2]
		points[i + 2] = kept
	corners["at"] = points
	var normals: PackedVector3Array = corners["normal"]
	for i in range(0, points.size(), 3):
		var kept := normals[i + 1]
		normals[i + 1] = normals[i + 2]
		normals[i + 2] = kept
	for i in normals.size():
		normals[i] = -normals[i]
	corners["normal"] = normals
