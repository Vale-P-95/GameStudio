## Feet of Wren and of the creatures on the ground as it is drawn (DrawnGround), over a flat floor
## of physics and a made-up relief.
extends GdUnitTestSuite

const DELTA := 1.0 / 60.0
const HIPS := 0.74
const ANKLE := 0.09
const SETTLED := 90

var _land: Node3D
var _other: Node3D
var _hit: Object
var _skeleton: Skeleton3D
var _planter: FootPlanter
var _reads := 0


func before_test() -> void:
	_land = auto_free(Node3D.new())
	_other = auto_free(Node3D.new())
	_hit = _land
	_reads = 0
	_skeleton = auto_free(Skeleton3D.new())
	_bone("DEF-hips", "", Vector3(0.0, HIPS, 0.0))
	for side: String in ["L", "R"]:
		var x := 0.09 if side == "L" else -0.09
		_bone("DEF-thigh." + side, "DEF-hips", Vector3(x, 0.72, 0.0))
		_bone("DEF-shin." + side, "DEF-thigh." + side, Vector3(x, 0.4, 0.05))
		_bone("DEF-foot." + side, "DEF-shin." + side, Vector3(x, ANKLE, 0.0))
		_bone("DEF-toe." + side, "DEF-foot." + side, Vector3(x, 0.03, 0.07))
	_skeleton.reset_bone_poses()
	_planter = FootPlanter.new()
	_planter.ground_query = _floor
	_skeleton.add_child(_planter)
	add_child(_skeleton)
	# Only the test drives it.
	_planter.active = false


func after_test() -> void:
	DrawnGround.hide_from(_land)


func test_without_relief_the_pose_is_the_same_to_the_last_bit() -> void:
	_run(SETTLED)
	var plain := _pose()
	DrawnGround.show_on(_other, func(_a: Vector2, _b: Vector2, _c: float) -> float: return 0.1)
	_planter.drop()
	_planter.active_weight = 1.0
	_run(SETTLED)
	DrawnGround.hide_from(_other)
	assert_array(_pose()).is_equal(plain)


func test_both_feet_on_a_stone_carry_the_whole_body_up() -> void:
	_draw(func(_spot: Vector2) -> float: return 0.03)
	_run(SETTLED)
	for side: String in ["L", "R"]:
		assert_float(_at("DEF-foot." + side).y).is_equal_approx(ANKLE + 0.03, 0.002)
	assert_float(_at("DEF-hips").y).is_equal_approx(HIPS + 0.03, 0.002)


func test_a_foot_in_a_rut_lowers_the_pelvis_and_leaves_the_other_foot() -> void:
	_draw(func(spot: Vector2) -> float: return -0.08 if spot.x > 0.0 else 0.0)
	_run(SETTLED)
	assert_float(_at("DEF-foot.L").y).is_equal_approx(ANKLE - 0.08, 0.003)
	assert_float(_at("DEF-foot.R").y).is_equal_approx(ANKLE, 0.003)
	assert_float(_at("DEF-hips").y).is_equal_approx(HIPS - 0.08, 0.003)


func test_what_is_not_the_land_has_no_relief() -> void:
	_draw(func(_spot: Vector2) -> float: return 0.05)
	_hit = _other
	_run(SETTLED)
	assert_float(_at("DEF-foot.L").y).is_equal_approx(ANKLE, 0.001)
	assert_int(_reads).is_equal(0)


func test_a_standing_foot_reads_the_ground_only_now_and_then() -> void:
	_draw(func(_spot: Vector2) -> float: return 0.02)
	_run(SETTLED)
	# Four pads, every quarter of a second.
	assert_int(_reads).is_between(4, 4 * 7)


func test_a_ground_that_rises_under_a_standing_wren_is_found() -> void:
	var up := [0.0]
	_draw(func(_spot: Vector2) -> float: return up[0])
	_run(SETTLED)
	up[0] = 0.03
	_run(SETTLED)
	assert_float(_at("DEF-foot.L").y).is_equal_approx(ANKLE + 0.03, 0.002)


func test_passing_over_a_step_of_stone_the_foot_never_jumps() -> void:
	_draw(func(spot: Vector2) -> float: return 0.05 if fmod(spot.y, 0.4) < 0.2 else -0.03)
	_run(SETTLED)
	var last := _planter._legs[0].relief
	for i in 120:
		_skeleton.global_position.z += 3.3 * DELTA
		_run(1)
		var now := _planter._legs[0].relief
		# At most a third of the way in a tick, whatever lies under the foot.
		assert_float(absf(now - last)).is_less(0.08 * 0.34)
		last = now


func test_the_sole_lies_on_heel_and_ball() -> void:
	var sole := FootPlanter.lay_sole(0.0, 0.01, 0.03, 0.07, 1.0)
	assert_vector(sole).is_equal_approx(Vector2(0.003, 0.1), Vector2.ONE * 1e-5)
	# With the heel up only the ball counts.
	assert_float(FootPlanter.lay_sole(0.0, 0.01, 0.03, 0.07, 0.0).x).is_equal_approx(0.01, 1e-6)


func test_on_a_sharp_edge_the_sole_tips_little_and_its_higher_end_touches() -> void:
	var up := FootPlanter.lay_sole(0.0, 0.05, 0.03, 0.07, 1.0)
	assert_float(up.y).is_equal_approx(FootPlanter.STONE_SLOPE, 1e-6)
	assert_float(up.x + up.y * 0.07).is_equal_approx(0.05, 1e-6)
	var down := FootPlanter.lay_sole(0.05, 0.0, 0.03, 0.07, 1.0)
	assert_float(down.x - down.y * 0.03).is_equal_approx(0.05, 1e-6)


func test_a_ground_that_has_gone_leaves_no_relief_behind() -> void:
	var probe := GroundReliefProbe.new()
	DrawnGround.show_on(_land, probe.rest)
	assert_bool(DrawnGround.holds(_land)).is_true()
	assert_bool(DrawnGround.holds(null)).is_false()
	probe = null
	assert_bool(DrawnGround.holds(_land)).is_false()


func test_the_legs_of_a_creature_follow_the_relief_and_the_trunk_follows_slowly() -> void:
	var footing: CreatureFooting = auto_free(CreatureFooting.new())
	for i in 4:
		footing.legs.append(CreatureFooting.Leg.new())
	_draw(func(spot: Vector2) -> float: return 0.04 if spot.x > 0.0 else 0.0)
	for i in 60:
		for k in 4:
			var spot := Vector2(1.0 if k & 1 else -1.0, 0.0)
			footing.legs[k].read_ago += DELTA
			footing.legs[k].relief = footing._relief_under(footing.legs[k], spot, Vector2.DOWN)
		footing._follow_relief(DELTA)
		if i == 0:
			assert_float(footing._trunk_relief).is_between(0.0005, 0.004)
	assert_float(footing._trunk_relief).is_equal_approx(0.02, 0.001)
	# Standing still it reads again only now and then, as Wren comes near.
	assert_int(_reads).is_between(4 * 4, 4 * 6)


## Relief of the land by a function of the place alone.
func _draw(height: Callable) -> void:
	DrawnGround.show_on(
		_land,
		func(spot: Vector2, _way: Vector2, _size: float) -> float:
			_reads += 1
			return height.call(spot)
	)


func _bone(bone: String, parent: String, at: Vector3) -> void:
	var index := _skeleton.add_bone(bone)
	var from := Vector3.ZERO
	if not parent.is_empty():
		var above := _skeleton.find_bone(parent)
		_skeleton.set_bone_parent(index, above)
		from = _skeleton.get_bone_global_rest(above).origin
	_skeleton.set_bone_rest(index, Transform3D(Basis.IDENTITY, at - from))


## Runs the modifier as the engine does: from the clip's pose each frame.
func _run(frames: int) -> void:
	for i in frames:
		_skeleton.reset_bone_poses()
		_planter._process_modification_with_delta(DELTA)


func _floor(from: Vector3, _to: Vector3) -> Dictionary:
	return {"position": Vector3(from.x, 0.0, from.z), "normal": Vector3.UP, "collider": _hit}


func _at(bone: String) -> Vector3:
	return _skeleton.get_bone_global_pose(_skeleton.find_bone(bone)).origin


func _pose() -> Array[Transform3D]:
	var pose: Array[Transform3D] = []
	for i in _skeleton.get_bone_count():
		pose.append(_skeleton.get_bone_global_pose(i))
	return pose
