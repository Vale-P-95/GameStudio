## Foot planting: the leg solve, stance detection, the foot lock and the whole
## modifier on a small skeleton over a made-up ground.
extends GdUnitTestSuite

const Planter := preload("res://src/gameplay/player/foot_planter.gd")

const DELTA := 1.0 / 60.0
const HIP := Vector3(0.0, 0.72, 0.0)
const KNEE := Vector3(0.0, 0.4, 0.05)
const ANKLE := Vector3(0.0, 0.09, 0.0)

var _skeleton: Skeleton3D
var _planter: Planter
var _ground_height: float = 0.0


func test_solve_leg_reaches_target_and_keeps_lengths() -> void:
	var target := Vector3(0.05, 0.2, 0.15)
	var solved := Planter.solve_leg(HIP, KNEE, ANKLE, target, Vector3.BACK)

	assert_vector(solved[1]).is_equal_approx(target, Vector3.ONE * 0.001)
	assert_float(HIP.distance_to(solved[0])).is_equal_approx(HIP.distance_to(KNEE), 0.001)
	assert_float(solved[0].distance_to(solved[1])).is_equal_approx(KNEE.distance_to(ANKLE), 0.001)
	assert_float(solved[0].z - HIP.lerp(solved[1], 0.5).z).is_greater(0.0)


func test_solve_leg_out_of_reach_never_hyperextends() -> void:
	var solved := Planter.solve_leg(HIP, KNEE, ANKLE, Vector3(0.0, -1.0, 0.0), Vector3.BACK)
	var whole := HIP.distance_to(KNEE) + KNEE.distance_to(ANKLE)

	assert_float(HIP.distance_to(solved[1])).is_less_equal(whole * Planter.MAX_EXTENSION + 0.001)
	assert_float(solved[0].z).is_greater(0.0)


func test_solve_leg_straight_leg_bends_forward() -> void:
	var solved := Planter.solve_leg(
		Vector3(0, 0.7, 0), Vector3(0, 0.4, 0), Vector3(0, 0.1, 0), Vector3(0, 0.3, 0), Vector3.BACK
	)

	assert_float(solved[0].z).is_greater(0.05)


func test_is_contact_speed_and_height() -> void:
	assert_bool(Planter.is_contact(0.01, 0.1, 0.0, false)).is_true()
	assert_bool(Planter.is_contact(0.2, 0.1, 0.0, false)).is_false()
	assert_bool(Planter.is_contact(0.01, 6.0, 4.0, false)).is_false()
	assert_bool(Planter.is_contact(0.085, 0.1, 0.0, true)).is_true()


func test_step_lock_holds_point_then_releases_without_snap() -> void:
	var lock := Planter.FootLock.new()
	_step(lock, true, Vector3.ZERO)
	_step(lock, true, Vector3(0.1, 0.0, 0.0))
	assert_vector(lock.correction).is_equal_approx(Vector3(-0.1, 0, 0), Vector3.ONE * 0.001)

	_step(lock, true, Vector3(0.25, 0.0, 0.0))

	assert_bool(lock.locked).is_false()
	assert_float(lock.correction.length()).is_between(0.07, 0.1)
	for i in 60:
		_step(lock, false, Vector3(0.25, 0.0, 0.0))
	assert_float(lock.correction.length()).is_less(0.001)


func test_tilt_to_is_clamped() -> void:
	var steep := Vector3(1.0, 1.0, 0.0).normalized()
	var tilt := Planter.tilt_to(steep, deg_to_rad(20.0))

	assert_float(rad_to_deg(tilt.get_angle())).is_equal_approx(20.0, 0.01)
	assert_float((tilt * Vector3.UP).x).is_greater(0.0)


func test_pelvis_offset_only_goes_down() -> void:
	assert_float(Planter.pelvis_offset(0.2, 0.1, 0.3)).is_equal(0.0)
	assert_float(Planter.pelvis_offset(-0.1, 0.1, 0.3)).is_equal_approx(-0.1, 0.0001)
	assert_float(Planter.pelvis_offset(-0.9, 0.0, 0.3)).is_equal_approx(-0.3, 0.0001)


func test_modifier_on_raised_ground_lifts_feet() -> void:
	_build()
	_run(0.15, 60)

	assert_float(_origin("DEF-foot.L").y).is_equal_approx(ANKLE.y + 0.15, 0.005)
	assert_float(_origin("DEF-hips").y).is_equal_approx(0.74, 0.005)


func test_modifier_on_lower_ground_drops_pelvis() -> void:
	_build()
	_run(-0.15, 90)

	assert_float(_origin("DEF-hips").y).is_equal_approx(0.59, 0.005)
	assert_float(_origin("DEF-foot.R").y).is_equal_approx(ANKLE.y - 0.15, 0.005)
	assert_bool(_planter.is_locked("R")).is_true()


func test_modifier_zero_weight_leaves_pose() -> void:
	_build()
	_planter.active_weight = 0.0
	_run(0.15, 10)

	assert_float(_origin("DEF-foot.L").y).is_equal_approx(ANKLE.y, 0.0001)


func test_tread_step_follows_level_and_slope_without_offset() -> void:
	var slope := Vector3(0.0, 1.0, 1.0).normalized()

	assert_float(Planter.tread_step(0.0, 2.0, Vector3.UP, Vector3(0, 0, -0.1), 2.0)).is_equal(0.0)
	assert_float(Planter.tread_step(0.0, 2.0, slope, Vector3(0, 0, -0.1), 2.1)).is_equal_approx(
		0.0, 0.0001
	)


func test_tread_step_keeps_the_foot_where_it_was_over_an_edge() -> void:
	var up := Planter.tread_step(0.0, 2.0, Vector3.UP, Vector3(0, 0, -0.1), 2.17)

	assert_float(up).is_equal_approx(-0.17, 0.0001)


func test_reach_height_goes_down_with_the_stride() -> void:
	var under := Planter.reach_height(HIP, ANKLE, 0.6)
	var far := Planter.reach_height(HIP, ANKLE + Vector3(0.0, 0.0, 0.4), 0.6)

	assert_float(under).is_equal_approx(ANKLE.y + 0.6, 0.0001)
	assert_float(far).is_less(under - 0.1)


func test_the_tread_wins_over_the_slope_that_covers_it() -> void:
	var slope := {"position": Vector3(0.0, 1.1, 0.0)}
	var tread := {"position": Vector3(0.0, 1.0, 0.0)}
	var cellar := {"position": Vector3(0.0, 0.2, 0.0)}

	assert_dict(Planter.tread_under(slope, tread)).is_equal(tread)
	assert_dict(Planter.tread_under(slope, cellar)).is_equal(slope)
	assert_dict(Planter.tread_under(slope, {})).is_equal(slope)
	assert_dict(Planter.tread_under({}, tread)).is_equal(tread)


func test_soft_reach_leaves_a_bent_leg_alone_and_never_straightens_it() -> void:
	var near := Vector3(0.0, 0.3, 0.1)
	var whole := HIP.distance_to(KNEE) + KNEE.distance_to(ANKLE)
	var last := 0.0

	assert_vector(Planter.soft_reach(HIP, KNEE, ANKLE, near)).is_equal(near)
	for step in 6:
		var far := HIP + Vector3.DOWN * whole * (0.95 + 0.05 * step)
		var reach := HIP.distance_to(Planter.soft_reach(HIP, KNEE, ANKLE, far))
		assert_float(reach).is_between(last, whole * Planter.MAX_EXTENSION)
		last = reach


func test_follow_steps_holds_the_foot_on_its_tread_while_the_body_climbs() -> void:
	_build()
	_planter.follow_steps = true
	_planter.max_raise = 0.55
	_planter.max_drop = 0.55
	_run(0.0, 30)

	# The body goes up 2 m/s, as on a steep stair at a run; the tread does not move.
	for i in 6:
		_skeleton.position.y += 2.0 * DELTA
		_run(0.0, 1)
		var shown := _skeleton.position.y + _planter._legs[0].height
		assert_float(shown).is_equal_approx(0.0, 0.001)


func _step(lock: Planter.FootLock, contact: bool, animated: Vector3) -> void:
	Planter.step_lock(lock, contact, animated, 0.0, DELTA, 0.2, 0.8, 12.0)


func _build() -> void:
	_skeleton = auto_free(Skeleton3D.new())
	_bone("DEF-hips", "", Vector3(0.0, 0.74, 0.0))
	for side: String in ["L", "R"]:
		var x := Vector3(0.09 if side == "L" else -0.09, 0.0, 0.0)
		_bone("DEF-thigh." + side, "DEF-hips", HIP + x)
		_bone("DEF-shin." + side, "DEF-thigh." + side, KNEE + x)
		_bone("DEF-foot." + side, "DEF-shin." + side, ANKLE + x)
		_bone("DEF-toe." + side, "DEF-foot." + side, Vector3(x.x, 0.03, 0.07))
	_skeleton.reset_bone_poses()
	_planter = Planter.new()
	_planter.ground_query = _flat_ground
	_skeleton.add_child(_planter)
	add_child(_skeleton)
	# Only the test drives it.
	_planter.active = false


func _bone(bone: String, parent: String, at: Vector3) -> void:
	var index := _skeleton.add_bone(bone)
	var from := Vector3.ZERO
	if not parent.is_empty():
		var above := _skeleton.find_bone(parent)
		_skeleton.set_bone_parent(index, above)
		from = _skeleton.get_bone_global_rest(above).origin
	_skeleton.set_bone_rest(index, Transform3D(Basis.IDENTITY, at - from))


## Runs the modifier as the engine does: from the clip's pose each frame.
func _run(height: float, frames: int) -> void:
	_ground_height = height
	for i in frames:
		_skeleton.reset_bone_poses()
		_planter._process_modification_with_delta(DELTA)


func _flat_ground(from: Vector3, _to: Vector3) -> Dictionary:
	return {"position": Vector3(from.x, _ground_height, from.z), "normal": Vector3.UP}


func _origin(bone: String) -> Vector3:
	return _skeleton.get_bone_global_pose(_skeleton.find_bone(bone)).origin


func test_fit_boot_moves_only_what_the_risers_ask() -> void:
	var room := FootPlanter.FIT_ROOM
	assert_float(FootPlanter.fit_boot(INF, INF)).is_equal(0.0)
	assert_float(FootPlanter.fit_boot(-0.05, INF)).is_equal_approx(-0.05 - room, 0.0001)
	assert_float(FootPlanter.fit_boot(INF, -0.03)).is_equal_approx(0.03 + room, 0.0001)
	# A tread shorter than the boot: as much over one end as over the other.
	assert_float(FootPlanter.fit_boot(-0.06, -0.02)).is_equal_approx(-0.02, 0.0001)
