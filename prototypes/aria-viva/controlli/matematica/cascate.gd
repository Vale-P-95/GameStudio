## ./scatto.sh controlli/matematica/cascate.gd : the three rebuildings of the cascades against each
## other and against what they must do (a point of the split falls in its quarter, depth 0..1).
extends SceneTree

const A := preload("res://frazione/shadow_atlas.gd")
const B := preload("res://volume/sun_cascades.gd")
const C := preload("res://riferimento/ombre.gd")


func _initialize() -> void:
	await process_frame
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var side: float = ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/size")
	var apart := 0.0
	var out := 0
	var flipped := 0
	var snaps := 0
	var total := 0
	for n in 300:
		var sun := DirectionalLight3D.new()
		var cam := Camera3D.new()
		root.add_child(sun)
		root.add_child(cam)
		sun.directional_shadow_max_distance = rng.randf_range(40, 1200)
		sun.directional_shadow_blend_splits = n % 3 == 0
		sun.light_angular_distance = 0.5 if n % 2 == 0 else 0.0
		sun.basis = Basis.from_euler(Vector3(rng.randf_range(-1.5, -0.05), rng.randf() * TAU, rng.randf()))
		cam.fov = rng.randf_range(30, 100)
		cam.far = 900.0
		cam.transform = Transform3D(Basis.from_euler(Vector3(rng.randf_range(-1.4, 1.4), rng.randf() * TAU, 0)), Vector3(rng.randf_range(-900, 900), rng.randf_range(0, 200), rng.randf_range(-900, 900)))
		var tall := tan(deg_to_rad(cam.fov) * 0.5)
		var wide := tall * 16.0 / 9.0
		var a := A.cascades(sun, cam.global_transform, Vector2(wide, tall), cam.near, cam.far)
		var b := B.build(sun, cam.global_transform, Vector4(wide, tall, cam.near, cam.far), side)
		var c := C.cascades(sun, cam, 16.0 / 9.0, side)
		for k in 40:
			var z := rng.randf_range(cam.near, a.splits.w)
			var i := 0 if z < a.splits.x else 1 if z < a.splits.y else 2 if z < a.splits.z else 3
			var p := cam.global_transform * Vector3(rng.randf_range(-1, 1) * wide * z, rng.randf_range(-1, 1) * tall * z, -z)
			var u: Vector3 = _at(a.maps[i], p)
			var gap := maxf((u - _at(b.maps[i], p)).length(), (u - _at(c.maps[i], p)).length())
			apart = maxf(apart, gap)
			snaps += int(gap > 2e-5)
			var q := Vector2(u.x, u.y) * 2.0 - Vector2(i & 1, i >> 1)
			total += 1
			if q.x < 0 or q.x > 1 or q.y < 0 or q.y > 1 or u.z < 0 or u.z > 1:
				out += 1
			if _at(a.maps[i], p + sun.global_basis.z).z <= u.z:
				flipped += 1
		sun.free()
		cam.free()
	print("cascades: %d points, largest difference %s (over 2e-5 in %d points), outside their quarter %d, depth not growing toward the sun %d" % [total, String.num_scientific(apart), snaps, out, flipped])
	var sun0 := DirectionalLight3D.new()
	root.add_child(sun0)
	sun0.directional_shadow_max_distance = 0.0
	print("max distance 0 (the engine then uses the far plane): splits ", A.cascades(sun0, Transform3D(), Vector2.ONE, 0.05, 900.0).splits)
	quit()


func _at(m: Projection, p: Vector3) -> Vector3:
	var v := m * Vector4(p.x, p.y, p.z, 1.0)
	return Vector3(v.x, v.y, v.z)
