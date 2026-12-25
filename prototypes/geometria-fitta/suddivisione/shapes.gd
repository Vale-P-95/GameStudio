## PROTOTYPE - NOT FOR PRODUCTION
## Low-poly things to try the technique on. Those turned on a lathe can also be asked with as many
## sides as one likes: that is the true shape the artist meant.
class_name Shapes
extends RefCounted

const POT := [
	Vector2(0.0, 0.0), Vector2(0.17, 0.0), Vector2(0.29, 0.14), Vector2(0.33, 0.3),
	Vector2(0.28, 0.47), Vector2(0.17, 0.57), Vector2(0.19, 0.64)
]


## Barrel 1 m tall: bellied side, hard rims, flat ends.
static func barrel(sides: int, rings: int) -> ArrayMesh:
	var side: Array[Vector4] = []
	for i in rings + 1:
		var y := float(i) / rings
		var slope := -0.36 * (2.0 * y - 1.0) * 1.0
		var way := Vector2(1.0, -slope).normalized()
		side.append(Vector4(0.38 - 0.09 * (2.0 * y - 1.0) ** 2, y, way.x, way.y))
	return _lathe(
		sides,
		[
			side,
			[Vector4(0.29, 1.0, 0, 1), Vector4(0.0, 1.0, 0, 1)] as Array[Vector4],
			[Vector4(0.0, 0.0, 0, -1), Vector4(0.29, 0.0, 0, -1)] as Array[Vector4]
		]
	)


## Pot with a smooth outline, closed by a hard-edged lid.
static func pot(sides: int, pieces: int) -> ArrayMesh:
	var side: Array[Vector4] = []
	var last := POT.size() - 2
	for i in last * pieces + 1:
		var at := _pot_at(float(i) / pieces)
		var way := _pot_at(float(i) / pieces + 1e-3) - _pot_at(float(i) / pieces - 1e-3)
		way = Vector2(way.y, -way.x).normalized()
		side.append(Vector4(at.x, at.y, way.x, way.y))
	var top := side[-1]
	return _lathe(
		sides,
		[
			[Vector4(0, 0, 0, -1), Vector4(POT[1].x, 0, 0, -1)] as Array[Vector4],
			side,
			[Vector4(top.x, top.y, 0, 1), Vector4(0.0, top.y, 0, 1)] as Array[Vector4]
		]
	)


static func _pot_at(t: float) -> Vector2:
	var i := clampi(int(floorf(t)) + 1, 1, POT.size() - 2)
	var before: Vector2 = POT[i - 1] if i > 1 else POT[1] * 2.0 - POT[2]
	var after: Vector2 = POT[mini(i + 2, POT.size() - 1)]
	return (POT[i] as Vector2).cubic_interpolate(POT[i + 1], before, after, t + 1.0 - i)


## Strips of (radius, height, normal out, normal up) turned around the vertical; hard between
## strips. The UVs meet in a seam at angle 0, and every strip has its own piece of the square.
static func _lathe(sides: int, strips: Array) -> ArrayMesh:
	var at := PackedVector3Array()
	var way := PackedVector3Array()
	var uv := PackedVector2Array()
	var order := PackedInt32Array()
	for number in strips.size():
		var strip: Array[Vector4] = strips[number]
		var start := at.size()
		for i in strip.size():
			for s in sides + 1:
				var turn := TAU * (s % sides) / sides
				var out := Vector3(cos(turn), 0, sin(turn))
				at.append(out * strip[i].x + Vector3.UP * strip[i].y)
				way.append(out * strip[i].z + Vector3.UP * strip[i].w)
				uv.append(
					Vector2(
						float(s) / sides, (number + float(i) / (strip.size() - 1)) / strips.size()
					)
				)
		for i in strip.size() - 1:
			for s in sides:
				var a := start + i * (sides + 1) + s
				var b := a + sides + 1
				order.append_array([a, a + 1, b, a + 1, b + 1, b])
	return _mesh(at, way, uv, order)


## Stone of 80 * 4^more triangles with soft normals.
static func rock(more: int, seed_of := 7) -> ArrayMesh:



	var noise := FastNoiseLite.new()
	noise.seed = seed_of
	noise.frequency = 0.9
	var phi := (1.0 + sqrt(5.0)) / 2.0
	var tips: Array[Vector3] = []
	for a: float in [-1.0, 1.0]:
		for b: float in [-phi, phi]:
			tips.append_array([Vector3(a, b, 0), Vector3(0, a, b), Vector3(b, 0, a)])
	var faces: Array[Vector3] = []
	for i in 12:
		for j in range(i + 1, 12):
			for k in range(j + 1, 12):
				var close := (
					tips[i].distance_to(tips[j]) < 2.1
					and tips[j].distance_to(tips[k]) < 2.1
					and tips[i].distance_to(tips[k]) < 2.1
				)
				if close:
					var out := (tips[k] - tips[i]).cross(tips[j] - tips[i]).dot(tips[i]) > 0.0
					faces.append_array(
						[tips[i], tips[j], tips[k]] if out else [tips[i], tips[k], tips[j]]
					)
	for step in more:
		var finer: Array[Vector3] = []
		for t in faces.size() / 3:
			var a := faces[t * 3].normalized()
			var b := faces[t * 3 + 1].normalized()
			var c := faces[t * 3 + 2].normalized()
			var ab := (a + b).normalized()
			var bc := (b + c).normalized()
			var ca := (c + a).normalized()
			finer.append_array([a, ab, ca, ab, b, bc, ca, bc, c, ab, bc, ca])
		faces = finer
	var sums: Dictionary[Vector3i, Vector3] = {}
	var at := PackedVector3Array()
	for one in faces:
		var out := one.normalized()
		at.append(out * (0.45 + 0.22 * noise.get_noise_3dv(out)) * Vector3(1.0, 0.72, 0.85))
	for t in at.size() / 3:
		var up := (at[t * 3 + 2] - at[t * 3]).cross(at[t * 3 + 1] - at[t * 3])
		for k in 3:
			var key := Vector3i((at[t * 3 + k] * 1e4).round())
			sums[key] = sums.get(key, Vector3.ZERO) + up
	var way := PackedVector3Array()
	var uv := PackedVector2Array()
	for i in at.size():
		way.append(sums[Vector3i((at[i] * 1e4).round())].normalized())
		# Every face its own place in the square: all the edges are seams.
		uv.append(Vector2(float((i / 3) % 16) + (0.9 if i % 3 == 1 else 0.0), float(i / 48) + (0.9 if i % 3 == 2 else 0.0)) / 16.0)
	return _mesh(at, way, uv, PackedInt32Array(range(at.size())))


static func _mesh(
	at: PackedVector3Array, way: PackedVector3Array, uv: PackedVector2Array, order: PackedInt32Array
) -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = at
	arrays[Mesh.ARRAY_NORMAL] = way
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_INDEX] = order
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## First mesh of a GLB read from any folder, with its texture; empty when the file is not there or
## is only a Git LFS pointer.
static func from_file(path: String) -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null or file.get_buffer(4).get_string_from_ascii() != "glTF":
		return {}
	var gltf := GLTFDocument.new()
	var state := GLTFState.new()
	if gltf.append_from_file(path, state) != OK:
		return {}
	var root := gltf.generate_scene(state)
	if root == null:
		return {}
	var found := {}
	for node: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var paint := node.get_active_material(0) as BaseMaterial3D
		found = {
			"mesh": node.mesh,
			"map": paint.albedo_texture if paint != null else null,
			"tint": paint.albedo_color if paint != null else Color.WHITE
		}
		break
	root.free()
	return found
