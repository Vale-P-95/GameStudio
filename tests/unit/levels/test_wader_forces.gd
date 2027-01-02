extends GdUnitTestSuite
## The sums of what the water does to Wren.

const TICK := 1.0 / 60.0


func _after(depth: float, flow: Vector3, seconds: float, own := Vector3.ZERO) -> WaderForces:
	var forces := WaderForces.new()
	for tick in int(seconds / TICK):
		forces.step(depth, flow, own, depth < 1.6, TICK)
	return forces


func test_the_deeper_the_slower() -> void:
	var before := INF
	for depth: float in [0.1, 0.3, 0.5, 0.8, 1.1, 1.3]:
		var fastest := WaderForces.fastest_at(depth, true)
		assert_float(fastest).is_less(before)
		before = fastest
	# By the ankles she runs as on land; to the chest she goes at less than a slow walk.
	assert_float(WaderForces.fastest_at(0.1, true)).is_greater(4.4)
	assert_float(before).is_between(0.4, 1.1)


func test_with_a_metre_of_water_she_keeps_a_brisk_walk() -> void:
	assert_float(WaderForces.fastest_at(1.0, true)).is_between(1.7, 1.8)


func test_she_floats_with_her_head_out() -> void:
	assert_float(WaderForces.buoyed_at(0.85)).is_between(0.3, 0.45)
	assert_float(WaderForces.buoyed_at(1.5)).is_less(1.0)
	assert_float(WaderForces.buoyed_at(1.7)).is_greater(1.0)


func test_by_the_knees_a_wave_does_not_move_her() -> void:
	assert_float(_after(0.4, Vector3(0.9, 0.0, 0.0), 2.0).carried.length()).is_less(0.01)


func test_to_the_chest_the_same_water_carries_her() -> void:
	var carried := _after(1.25, Vector3(0.9, 0.0, 0.0), 2.0).carried
	assert_float(carried.x).is_between(0.1, 0.6)


func test_where_she_does_not_touch_she_goes_with_the_current() -> void:
	var carried := _after(1.7, Vector3(0.0, 0.0, 0.5), 6.0).carried
	assert_float(carried.z).is_between(0.4, 0.55)


func test_still_water_takes_nothing_from_her_steps_twice() -> void:
	var forces := _after(1.0, Vector3.ZERO, 2.0, Vector3(1.0, 0.0, 0.0))
	assert_float(forces.carried.length()).is_less(0.01)


func test_out_of_the_water_her_feet_take_hold() -> void:
	var forces := _after(1.25, Vector3(1.5, 0.0, 0.0), 2.0)
	assert_float(forces.carried.length()).is_greater(0.3)
	for tick in 30:
		forces.step(0.0, Vector3.ZERO, Vector3.ZERO, true, TICK)
	assert_float(forces.carried.length()).is_less(0.01)
