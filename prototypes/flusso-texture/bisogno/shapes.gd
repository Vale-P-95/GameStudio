# PROTOTYPE - NOT FOR PRODUCTION
extends RefCounted
## Test meshes and random poses, always the same for the same seed.

const KINDS: Array[String] = [
	"near wall", "ground, grazing", "sphere", "uneven box", "skewed torus", "rock", "stretched UV"
]


## {mesh, place, both_sides}: an object in front of a camera at the origin looking at -Z.
static func random(kind: String, dice: RandomNumberGenerator) -> Dictionary:
	var turn := Basis(_direction(dice), dice.randf_range(0.0, TAU))
	var far := exp(dice.randf_range(log(1.5), log(60.0)))
	var where := Vector3(dice.randf_range(-0.6, 0.6), dice.randf_range(-0.35, 0.35), -1.0) * far
	match kind:
		"near wall":
			# 40 x 4 m, passing 0.15 to 2 m from the eye, at any angle to the view.
			var facing := Basis(Vector3.UP, dice.randf_range(-1.5, 1.5))
			var gap := dice.randf_range(0.15, 2.0)
			var slide := facing.x * dice.randf_range(-15.0, 15.0)
			var tilt := Basis(Vector3.RIGHT, dice.randf_range(-0.6, 0.6))
			return _entry(
				quad(Vector2(40.0, 4.0), Vector2(20.0, 2.0), 1),
				Transform3D(tilt * facing, tilt * (slide - facing.z * gap)),
			)
		"ground, grazing":
			var tilt := Basis(Vector3.RIGHT, dice.randf_range(-0.45, 0.3))
			tilt = Basis(Vector3.FORWARD, dice.randf_range(-0.3, 0.3)) * tilt
			var height := dice.randf_range(0.4, 8.0)
			var lying := Basis(Vector3.UP, dice.randf_range(0.0, TAU)) * Basis(Vector3.RIGHT, -PI / 2)
			return _entry(
				quad(Vector2(300.0, 300.0), Vector2(100.0, 100.0), 24),
				Transform3D(tilt * lying, tilt * Vector3(0.0, -height, 0.0))
			)
		"sphere":
			var ball := SphereMesh.new()
			return _entry(ball, Transform3D(turn * dice.randf_range(0.5, 3.0), where))
		"uneven box":
			var size := Vector3(dice.randf_range(0.3, 6), dice.randf_range(0.3, 6), dice.randf_range(0.3, 6))
			return _entry(BoxMesh.new(), Transform3D(turn * Basis.from_scale(size), where * 1.5))
		"skewed torus":
			var size := Vector3(dice.randf_range(0.5, 3), dice.randf_range(0.5, 3), dice.randf_range(0.5, 3))
			var other := Basis(_direction(dice), dice.randf_range(0.0, TAU))
			return _entry(TorusMesh.new(), Transform3D(turn * Basis.from_scale(size) * other, where * 1.5))
		"rock":
			return _entry(rock(7), Transform3D(turn * dice.randf_range(0.5, 4.0), where))
	return _entry(
		quad(Vector2(3.0, 3.0), Vector2(8.0, 0.5), 4),
		Transform3D(turn, where)
	)


static func _entry(mesh: Mesh, place: Transform3D) -> Dictionary:
	return {"mesh": mesh, "place": place}


## A flat sheet facing +Z whose UVs go from 0 to `repeat`.
static func quad(size: Vector2, repeat: Vector2, cuts: int) -> ArrayMesh:
	var sheet := PlaneMesh.new()
	sheet.size = size
	sheet.orientation = PlaneMesh.FACE_Z
	sheet.subdivide_width = cuts - 1
	sheet.subdivide_depth = cuts - 1
	var arrays := sheet.get_mesh_arrays()
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	for i in uvs.size():
		uvs[i] *= repeat
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	return _built(arrays)


## A ball with bumps: the UV density changes from one triangle to the next.
static func rock(seed_of: int) -> ArrayMesh:
	var ball := SphereMesh.new()
	ball.radial_segments = 40
	ball.rings = 24
	var arrays := ball.get_mesh_arrays()
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var noise := FastNoiseLite.new()
	noise.seed = seed_of
	noise.frequency = 1.6
	for i in points.size():
		points[i] *= 1.0 + 0.45 * noise.get_noise_3dv(points[i])
	arrays[Mesh.ARRAY_VERTEX] = points
	return _built(arrays)


static func _built(arrays: Array) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


static func _direction(dice: RandomNumberGenerator) -> Vector3:
	return Vector3(dice.randfn(), dice.randfn(), dice.randfn()).normalized()
