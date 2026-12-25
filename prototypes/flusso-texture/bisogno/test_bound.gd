# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## Headless tests: the bound against the exact formula at random points of random objects.
## Run: godot --headless --path . -s test_bound.gd      (exit code 1 when something fails)

const Shapes := preload("shapes.gd")
const F := 540.0
const POSES := 60
const POINTS := 1500

var _failed := 0


func _init() -> void:
	NeededLevel.pixels_per_metre(1.0, 1.0)
	_contract()
	_against_formula()
	_guard()
	print("FAILED: %d" % _failed if _failed else "all passed")
	quit(1 if _failed else 0)


func _check(good: bool, what: String) -> void:
	if not good:
		_failed += 1
	print("%s  %s" % ["ok  " if good else "FAIL", what])


func _contract() -> void:
	# 1024 texels on 2 m, 540 pixels per metre at 1 m: one texel per pixel at 540 / 512 m.
	var even := Shapes.quad(Vector2(2.0, 2.0), Vector2.ONE, 2)
	_check(is_equal_approx(NeededLevel.mesh_density(even, 0), 0.5), "mesh_density of a 2 m quad")
	_check(is_equal_approx(NeededLevel.safe_density(even, 0), 0.5), "safe_density of a 2 m quad")
	var one := NeededLevel.level_for(1024.0, 0.5, F / 512.0, F)
	_check(absf(one) < 1e-4, "one texel per pixel is level 0")
	var two := NeededLevel.level_for(1024.0, 0.5, 4.0 * F / 512.0, F)
	_check(absf(two - 2.0) < 1e-4, "four times farther is level 2")
	var tiled := NeededLevel.level_for(1024.0, 0.5, F / 512.0, F, 8.0)
	_check(absf(tiled - 3.0) < 1e-4, "UVs times 8 is level 3")
	_check(NeededLevel.level_for(1024.0, 0.5, 0.0, F) == 0.0, "touching the camera is level 0")
	_check(NeededLevel.level_for(1024.0, 0.5, 1e9, F) == 10.0, "never beyond the last level")
	var stretched := Shapes.quad(Vector2(2.0, 2.0), Vector2(8.0, 0.5), 2)
	_check(is_equal_approx(NeededLevel.safe_density(stretched, 0), 0.25), "stretched: sparse side")
	_check(MeshClusters.of(even, 0) == MeshClusters.of(even, 0), "clusters are made once")
	var skew := Basis(Vector3(1, 0.4, 0), Vector3(0.3, 2, 0), Vector3(0, 0.7, 1.5))
	var widest := 0.0
	var dice := RandomNumberGenerator.new()
	for i in 4000:
		widest = maxf(widest, (skew * Shapes._direction(dice)).length())
	_check(NeededLevel.largest_scale(skew) >= widest, "largest_scale of a skewed basis")


## A point of each random triangle, seen or not, and its exact level.
func _against_formula() -> void:
	for anisotropy: float in [1.0, 8.0, 16.0]:
		var dice := RandomNumberGenerator.new()
		dice.seed = 11
		var pose := ViewPose.make(
			Transform3D(), Vector2(16.0 / 9.0, 1.0) * 540.0 / (2.0 * F), F, 0.05, anisotropy
		)
		for kind in Shapes.KINDS:
			var worst := INF
			var waste := 0.0
			var seen := 0
			for i in POSES:
				var thing := Shapes.random(kind, dice)
				var truth := _finest(thing.mesh, thing.place, anisotropy, dice)
				var clusters := MeshClusters.of(thing.mesh, 0)
				var found := pose.measure(clusters, thing.place, false)
				if truth == INF:
					continue
				seen += 1
				var asked := NeededLevel.raw_level(pose.plain if anisotropy == 1.0 else pose.sharp)
				var gap := truth - asked if found else -INF
				worst = minf(worst, gap)
				waste += gap
			_check(worst > -0.002, "x%d %-16s %d poses, tightest %.3f, mean gap %.2f"
				% [anisotropy, kind, seen, worst, waste / maxi(seen, 1)])


## Every turn up to 0.5 rad and move up to 1 m must stay inside guard(0.5, 1).
func _guard() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	var pose := ViewPose.make(Transform3D(), Vector2(0.9, 0.5), F, 0.05, 1.0).guard(0.5, 1.0)
	var worst := INF
	for i in 300:
		var thing := Shapes.random(Shapes.KINDS[i % Shapes.KINDS.size()], dice)
		var found := pose.measure(MeshClusters.of(thing.mesh, 0), thing.place, false)
		var asked := NeededLevel.raw_level(pose.plain)
		var moved := Transform3D(
			Basis(Shapes._direction(dice), 0.5 * dice.randf()), Shapes._direction(dice) * dice.randf()
		)
		var truth := _finest(thing.mesh, moved.affine_inverse() * thing.place, 1.0, dice, 300)
		if truth < INF:
			worst = minf(worst, truth - asked if found else -INF)
	_check(worst > -0.002, "guard covers every turn and move, tightest %.3f" % worst)


func _finest(
	mesh: Mesh, place: Transform3D, anisotropy: float,
	dice: RandomNumberGenerator, count := POINTS
) -> float:
	var arrays := mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var order := NeededLevel.triangle_order(arrays)
	var half := Vector2(16.0 / 9.0, 1.0) * 540.0 / (2.0 * F)
	var finest := INF
	var sign_of := signf(place.basis.determinant())
	for i in count:
		@warning_ignore("integer_division")
		var at := dice.randi_range(0, order.size() / 3 - 1) * 3
		var a := place * points[order[at]]
		var ab := place * points[order[at + 1]] - a
		var ac := place * points[order[at + 2]] - a
		var normal := ac.cross(ab) * sign_of
		var square := normal.length_squared()
		if square < 1e-16:
			continue
		var s := dice.randf()
		var t := dice.randf()
		if s + t > 1.0:
			s = 1.0 - s
			t = 1.0 - t
		var spot := a + ab * s + ac * t
		if spot.z > -0.05 or normal.dot(spot) >= 0.0:
			continue
		if absf(spot.x) > -spot.z * half.x or absf(spot.y) > -spot.z * half.y:
			continue
		# Gradients of the barycentric coordinates, then of the UVs.
		var cross := ab.cross(ac)
		var to_s := ac.cross(cross) / cross.length_squared()
		var to_t := cross.cross(ab) / cross.length_squared()
		var uv_s := uvs[order[at + 1]] - uvs[order[at]]
		var uv_t := uvs[order[at + 2]] - uvs[order[at]]
		finest = minf(finest, NeededLevel.exact_level(
			spot, normal.normalized(), to_s * uv_s.x + to_t * uv_t.x, to_s * uv_s.y + to_t * uv_t.y,
			F, anisotropy
		))
	return finest
