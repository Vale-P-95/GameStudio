# PROTOTYPE - NOT FOR PRODUCTION
## The two test hosts, made of formulas: a creature's tail with bones and a sagging roof slope.
class_name Hosts
extends RefCounted

const TAIL_LENGTH := 4.6
const TAIL_BONES := 16
const TAIL_AROUND := 56
const TAIL_ALONG := 120
const ROOF := Vector2(5.2, 3.6)
const ROOF_CELLS := Vector2i(36, 26)
const ROOF_SLOPE := deg_to_rad(40.0)


## Radius of the tail at `v` (0 root, 1 tip), before the shape of the section.
static func tail_radius(v: float) -> float:
	# Soft swellings that fade towards the end.
	return 0.44 * pow(1.0 - v * 0.985, 0.85) * (1.0 + 0.055 * sin(v * 34.0) * (1.0 - v))


## A point of the tail at rest, along +X; `angle` 0 = back, PI = belly.
static func tail_point(angle: float, v: float) -> Vector3:
	var r := tail_radius(v)
	var up := cos(angle)
	var ridge := 0.24 * exp(-pow(wrapf(angle, -PI, PI) / 0.34, 2.0))
	var y := r * (up * (1.12 if up > 0.0 else 0.80) + ridge)
	return Vector3(v * TAIL_LENGTH, y, r * sin(angle) * 0.96)


## Skinned tail: the node, child of its Skeleton3D.
static func tail(paint: Material) -> MeshInstance3D:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	var places := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var bones := PackedInt32Array()
	var weights := PackedFloat32Array()
	var indices := PackedInt32Array()
	var e := 1e-3
	for k in TAIL_ALONG + 1:
		var v := float(k) / TAIL_ALONG
		for i in TAIL_AROUND + 1:
			var angle := TAU * i / TAIL_AROUND - PI
			places.append(tail_point(angle, v))
			var a := tail_point(angle + e, v) - tail_point(angle - e, v)
			var b := tail_point(angle, minf(v + e, 1.0)) - tail_point(angle, maxf(v - e, 0.0))
			normals.append(b.cross(a).normalized() * signf(b.cross(a).dot(Vector3(0, cos(angle), sin(angle)))))
			uvs.append(Vector2(float(i) / TAIL_AROUND, v))
			var at := v * TAIL_BONES - 0.5
			var first := clampi(floori(at), 0, TAIL_BONES - 1)
			var share := smoothstep(0.0, 1.0, clampf(at - first, 0.0, 1.0))
			bones.append_array([first, mini(first + 1, TAIL_BONES - 1), 0, 0])
			weights.append_array([1.0 - share, share, 0.0, 0.0])
	for k in TAIL_ALONG:
		for i in TAIL_AROUND:
			var at := k * (TAIL_AROUND + 1) + i
			var up := at + TAIL_AROUND + 1
			indices.append_array([at, up, at + 1, at + 1, up, up + 1])
	arrays[Mesh.ARRAY_VERTEX] = places
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_BONES] = bones
	arrays[Mesh.ARRAY_WEIGHTS] = weights
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var skeleton := Skeleton3D.new()
	var step := TAIL_LENGTH / TAIL_BONES
	for b in TAIL_BONES:
		skeleton.add_bone("tail_%d" % b)
		if b > 0:
			skeleton.set_bone_parent(b, b - 1)
		skeleton.set_bone_rest(b, Transform3D(Basis(), Vector3(step if b > 0 else 0.0, 0, 0)))
	skeleton.reset_bone_poses()
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = paint
	node.skin = skeleton.create_skin_from_rest_transforms()
	node.custom_aabb = AABB(Vector3.ONE * -TAIL_LENGTH, Vector3.ONE * TAIL_LENGTH * 2.0)
	skeleton.add_child(node)
	node.skeleton = NodePath("..")
	return node


## Bends the tail: a wave that runs along it, `time` in seconds, `force` 0..1.
static func bend_tail(node: MeshInstance3D, time: float, force := 1.0) -> void:
	var skeleton := node.get_parent() as Skeleton3D
	for b in TAIL_BONES:
		var v := float(b) / TAIL_BONES
		var yaw := (0.13 + 0.16 * v) * sin(time * 2.2 - v * 4.4) * force
		var pitch := (0.05 + 0.10 * sin(time * 1.3 - v * 3.0 + 1.0)) * force
		skeleton.set_bone_pose_rotation(
			b, Quaternion(Vector3.UP, yaw) * Quaternion(Vector3.BACK, pitch)
		)


## Scales run to the tip.
static func tail_guide(_place: Vector3, _normal: Vector3) -> Vector3:
	return Vector3.RIGHT


## Rows, width and lift over the tail: crest on the back, small on the flanks, plates below.
static func tail_sizes(place: Vector3, _normal: Vector3) -> Vector3:
	var v := place.x / TAIL_LENGTH
	var r := tail_radius(v)
	if v > 0.985:
		return Vector3(0.012, 0.0, 1.0)
	var pitch := lerpf(0.043, 0.012, pow(v, 0.9))
	var angle := absf(atan2(place.z, place.y))
	var crest := exp(-pow(angle / 0.20, 2.0))
	var belly := smoothstep(2.25, 2.65, angle)
	var width := r * (0.165 + 0.05 * crest + 0.36 * belly)
	return Vector3(pitch, width, 1.0 + 2.2 * crest - 0.35 * belly)


## Dark blue-green back, saffron lozenges with a pale edge, sand belly.
static func tail_texture() -> ImageTexture:
	var side := Vector2i(512, 1024)
	var noise := FastNoiseLite.new()
	noise.seed = 7
	noise.frequency = 1.6
	noise.fractal_octaves = 4
	var image := Image.create_empty(side.x, side.y, false, Image.FORMAT_RGB8)
	for y in side.y:
		var v := (y + 0.5) / side.y
		var r := tail_radius(v)
		for x in side.x:
			var angle := TAU * (x + 0.5) / side.x - PI
			var p := Vector3(v * TAIL_LENGTH, r * cos(angle), r * sin(angle))
			var n := noise.get_noise_3dv(p * 2.0)
			var fine := noise.get_noise_3dv(p * 14.0 + Vector3.ONE * 9.0)
			var back := Color(0.055, 0.20, 0.215).lerp(Color(0.10, 0.33, 0.27), clampf(n * 1.4 + 0.5, 0, 1))
			var beat := fposmod(v * 9.0 / (0.55 + 0.45 * v), 1.0) - 0.5
			var lozenge := absf(beat) * 2.0 + absf(absf(angle) - 1.25) * 1.15 + n * 0.35
			back = back.lerp(Color(0.86, 0.78, 0.55), smoothstep(0.92, 0.84, lozenge))
			back = back.lerp(Color(0.80, 0.42, 0.08), smoothstep(0.80, 0.70, lozenge))
			back = back.lerp(Color(0.62, 0.16, 0.07), smoothstep(0.36, 0.22, absf(angle) + n * 0.12))
			var skin := back.lerp(Color(0.80, 0.70, 0.50), smoothstep(2.05, 2.55, absf(angle) + n * 0.4))
			image.set_pixel(x, y, skin * (1.0 + fine * 0.35))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


static func roof_point(at: Vector2) -> Vector3:
	var p := (at - Vector2(0.5, 0.5)) * ROOF
	# Old beams: the slope sags between them and in the middle, and flares at the eaves.
	var sag := -0.13 * sin(at.x * PI) * sin(at.y * PI) - 0.018 * (1.0 - cos(at.x * TAU * 4.0))
	sag += 0.20 * pow(at.y, 4.0)
	var down := Vector3(0, -sin(ROOF_SLOPE), cos(ROOF_SLOPE))
	var out := Vector3(0, cos(ROOF_SLOPE), sin(ROOF_SLOPE))
	return Vector3(p.x, 0, 0) + down * p.y + out * sag


## One slope of a roof, rigid.
static func roof(paint: Material) -> MeshInstance3D:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var e := Vector2(1e-3, 0)
	for k in ROOF_CELLS.y + 1:
		for i in ROOF_CELLS.x + 1:
			var at := Vector2(i, k) / Vector2(ROOF_CELLS)
			var across := roof_point(at + e) - roof_point(at - e)
			var down := roof_point(at + Vector2(0, 1e-3)) - roof_point(at - Vector2(0, 1e-3))
			tool.set_normal(down.cross(across).normalized())
			tool.set_uv(at)
			tool.add_vertex(roof_point(at))
	var row := ROOF_CELLS.x + 1
	for k in ROOF_CELLS.y:
		for i in ROOF_CELLS.x:
			var at := k * row + i
			for index: int in [at, at + 1, at + row, at + 1, at + row + 1, at + row]:
				tool.add_index(index)
	var node := MeshInstance3D.new()
	node.mesh = tool.commit()
	node.material_override = paint
	return node


## Shingles run down the slope.
static func roof_guide(_place: Vector3, _normal: Vector3) -> Vector3:
	return Vector3(0, -sin(ROOF_SLOPE), cos(ROOF_SLOPE))


static func roof_sizes(_place: Vector3, _normal: Vector3) -> Vector3:
	return Vector3(0.135, 0.145, 1.0)


## Grey-brown wood, honey where it is newer, moss towards the eaves.
static func roof_texture() -> ImageTexture:
	var side := Vector2i(512, 384)
	var noise := FastNoiseLite.new()
	noise.seed = 21
	noise.frequency = 1.0
	noise.fractal_octaves = 4
	var image := Image.create_empty(side.x, side.y, false, Image.FORMAT_RGB8)
	for y in side.y:
		for x in side.x:
			var at := Vector2(x + 0.5, y + 0.5) / Vector2(side)
			var p := at * ROOF
			var big := noise.get_noise_2dv(p * 0.9)
			var board := noise.get_noise_2dv(p * 3.0 + Vector2(40, 0))
			var grain := noise.get_noise_2dv(Vector2(p.x * 60.0, p.y * 5.0))
			var wood := Color(0.30, 0.225, 0.17).lerp(Color(0.52, 0.36, 0.21), clampf(board * 1.5 + 0.45, 0, 1))
			wood = wood.lerp(Color(0.40, 0.40, 0.40), clampf(big * 1.2 + 0.3, 0, 0.7))
			var moss := smoothstep(0.62, 0.95, at.y * 0.55 + big * 0.7 + board * 0.3 + 0.25)
			wood = wood.lerp(Color(0.24, 0.32, 0.09), moss * 0.85)
			image.set_pixel(x, y, wood * (1.0 + grain * 0.5))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)
