extends GdUnitTestSuite

const WINDOW := 0.2


func test_no_guard_is_none() -> void:
	var r := Guard.resolve(-1.0, WINDOW, Vector3.FORWARD, Vector3.BACK)
	assert_int(r).is_equal(Guard.Result.NONE)


func test_early_guard_parries_frontal_hit() -> void:
	# Attacker in front (-Z) hits toward +Z.
	var r := Guard.resolve(0.1, WINDOW, Vector3.FORWARD, Vector3.BACK)
	assert_int(r).is_equal(Guard.Result.PARRY)


func test_late_guard_blocks() -> void:
	var r := Guard.resolve(0.5, WINDOW, Vector3.FORWARD, Vector3.BACK)
	assert_int(r).is_equal(Guard.Result.BLOCK)


func test_hit_from_behind_goes_through() -> void:
	var r := Guard.resolve(0.5, WINDOW, Vector3.FORWARD, Vector3.FORWARD)
	assert_int(r).is_equal(Guard.Result.NONE)


func test_red_attack_cannot_be_guarded() -> void:
	var r := Guard.resolve(0.1, WINDOW, Vector3.FORWARD, Vector3.BACK, false)
	assert_int(r).is_equal(Guard.Result.NONE)


func test_blocked_damage_uses_binding_guard() -> void:
	assert_float(Guard.blocked_damage(20.0, 0.75)).is_equal_approx(5.0, 0.0001)
