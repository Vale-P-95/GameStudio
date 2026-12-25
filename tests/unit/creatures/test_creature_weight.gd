extends GdUnitTestSuite
## The head leads a turn, the trunk leans and pitches, and all of it goes back to nothing.

const DELTA := 1.0 / 60.0


func test_the_head_is_ahead_of_the_spine_when_a_turn_begins() -> void:
	var weight := _weight(true)
	for i in 6:
		_go(weight, 0.05 * i, 3.0)
	assert_float(weight.bend).is_greater(0.0)
	assert_float(weight.head / CreatureWeight.HEAD_MOST).is_greater(
		weight.bend / CreatureWeight.SPINE_MOST
	)


func test_the_trunk_leans_into_the_curve_on_both_sides() -> void:
	for side: float in [1.0, -1.0]:
		var weight := _weight(false)
		for i in 60:
			_go(weight, side * 0.03 * i, 5.0)
		assert_float(weight.lean * side).is_greater(0.05)
		assert_float(absf(weight.lean)).is_less(CreatureWeight.LEAN_MOST * 1.3)


func test_two_legs_lean_ahead_to_start_and_four_sink_behind() -> void:
	var two := _weight(false)
	var four := _weight(true)
	for i in 15:
		_go(two, 0.0, 0.15 * i)
		_go(four, 0.0, 0.15 * i)
	assert_float(two.pitch).is_greater(0.02)
	assert_float(four.pitch).is_less(-0.01)


func test_a_body_that_stands_has_nothing_left() -> void:
	var weight := _weight(true)
	for i in 30:
		_go(weight, 0.05 * i, 4.0)
	for i in 240:
		_go(weight, 1.45, 0.0)
	for part: float in [weight.head, weight.bend, weight.lean, weight.pitch]:
		assert_float(part).is_equal_approx(0.0, 0.002)


func test_in_a_blow_the_clip_is_left_alone() -> void:
	var weight := _weight(true)
	weight.share = 0.0
	for i in 60:
		_go(weight, 0.0, 0.0)
	for i in 60:
		_go(weight, 0.05 * i, 4.0)
	assert_float(absf(weight.head) + absf(weight.lean)).is_less(0.01)


func test_it_goes_the_same_at_every_frame_rate() -> void:
	var ends := []
	for fps: int in [30, 144]:
		var weight := _weight(true)
		for i in fps + 1:
			var yaw := 2.0 * i / fps
			weight.feel(Vector3(sin(yaw), 0, cos(yaw)), Vector3.ZERO, 1.0, 1.0 / fps)
		ends.append(weight.head)
	assert_float(ends[0]).is_equal_approx(ends[1], 0.02)


func _weight(on_four: bool) -> CreatureWeight:
	var weight := CreatureWeight.new()
	weight._on_four = on_four
	return weight


## One frame at `pace`, looking along `yaw`.
func _go(weight: CreatureWeight, yaw: float, pace: float) -> void:
	var front := Vector3(sin(yaw), 0, cos(yaw))
	weight.feel(front, front * pace, 1.0, DELTA)


func test_a_long_back_pitches_less() -> void:
	var most: Array[float] = []
	for back: float in [0.5, 4.0]:
		var skeleton := auto_free(Skeleton3D.new()) as Skeleton3D
		var places := {
			"hind_upper.L": Vector3(0, 1, 0),
			"hind_lower.L": Vector3(0, 0.5, 0),
			"hind_foot.L": Vector3.ZERO,
			"front_upper.L": Vector3(0, 1, back),
		}
		for bone_name: String in places:
			var bone := skeleton.add_bone(bone_name)
			skeleton.set_bone_rest(bone, Transform3D(Basis.IDENTITY, places[bone_name]))
		var weight := CreatureWeight.new()
		weight.configure(skeleton, true)
		most.append(weight._pitch_most)
	assert_float(most[0]).is_equal_approx(0.2, 0.001)
	assert_float(most[1]).is_equal_approx(0.025, 0.001)
