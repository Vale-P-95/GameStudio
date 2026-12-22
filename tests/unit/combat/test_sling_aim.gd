extends GdUnitTestSuite
## Where a sling shot goes and the gamepad's light aim help (I-156).

const FORWARD := Vector3(0.0, 0.0, -1.0)


func test_the_help_takes_the_target_nearest_to_the_centre() -> void:
	var points := PackedVector3Array([Vector3(1.2, 0, -20), Vector3(0.4, 0, -20)])
	assert_int(SlingAim.nearest_in_cone(Vector3.ZERO, FORWARD, points, 5.0)).is_equal(1)


func test_the_help_leaves_far_targets_alone() -> void:
	var points := PackedVector3Array([Vector3(4.0, 0, -20), Vector3(0, 0, 20)])
	assert_int(SlingAim.nearest_in_cone(Vector3.ZERO, FORWARD, points, 5.0)).is_equal(-1)


func test_a_stone_pushes_the_bell_along_its_flight_and_it_settles() -> void:
	var bell: RoadBell = auto_free(RoadBell.new())
	add_child(bell)
	bell.set_process(false)
	var target: SlingTarget = bell.get_node("Target")
	target.strike(target.global_position, Vector3(28.0, 0.0, 0.0))
	bell.step(0.05)
	assert_float(bell.swing.y).is_greater(0.02)
	assert_float(bell.swing.x).is_equal_approx(0.0, 0.0001)
	for i in 900:
		bell.step(1.0 / 60.0)
	assert_float(bell.swing.length()).is_less(0.02)


func test_the_crosshair_turns_gold_on_a_harmless_target() -> void:
	var target: SlingTarget = auto_free(SlingTarget.new())
	assert_int(Crosshair.kind_for(target)).is_equal(Crosshair.Kind.WEAK_PART)
