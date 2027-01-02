extends GdUnitTestSuite
## The sums of what goes up and down with the tide: how the boat settles and floats, and the rope of
## the raft, whose length never changes.


func _line(height: float, x: float) -> PackedVector3Array:
	return PackedVector3Array(
		[
			Vector3(-24.4, 1.4, 4.3),
			Vector3(x - 1.05, height, 4.3),
			Vector3(x + 1.05, height, 4.3),
			Vector3(-2.0, 1.4, 4.3)
		]
	)


func test_dry_the_boat_leans_on_its_keel() -> void:
	var pose := TideWorks.boat_pose(HarbourTide.levels["bassa viva"])
	assert_float(pose.x).is_equal_approx(TideWorks.SAND, 0.0001)
	assert_float(pose.y).is_equal_approx(TideWorks.LEAN, 0.0001)
	assert_float(TideWorks.afloat(HarbourTide.levels["bassa viva"])).is_equal(0.0)


func test_at_full_water_it_floats_upright() -> void:
	var full := HarbourTide.levels["alta viva"]
	var pose := TideWorks.boat_pose(full)
	assert_float(full - pose.x).is_equal_approx(TideWorks.DRAUGHT, 0.0001)
	assert_float(pose.y).is_equal_approx(0.0, 0.0001)
	assert_float(TideWorks.afloat(full)).is_equal_approx(1.0, 0.0001)


func test_at_the_neaps_it_stays_on_the_sand() -> void:
	var low_high: float = HarbourTide.level(18.75 + 24.0 * 7.0)
	for hour in 24:
		low_high = maxf(low_high, HarbourTide.level(18.75 + 24.0 * 7.0 + hour))
	assert_float(TideWorks.boat_pose(low_high).x).is_equal_approx(TideWorks.SAND, 0.0001)


func test_the_boat_never_jumps_while_the_sea_rises() -> void:
	var before := TideWorks.boat_pose(-1.5)
	for i in range(1, 2300):
		var now := TideWorks.boat_pose(-1.5 + i * 0.001)
		assert_float(now.x - before.x).is_between(0.0, 0.0011)
		assert_float(before.y - now.y).is_between(-0.0001, 0.003)
		before = now


func test_the_rope_of_the_raft_keeps_its_length() -> void:
	var wheels := TideWheels.new(Vector3(-24.4, 1.4, 4.3), Vector3(-2.0, 1.4, 4.3))
	wheels.cut(_line(1.1, -22.4), 0.55)
	var first := -1.0
	for height: float in [0.45, 1.1, 1.6, 2.1]:
		for x: float in [-22.4, -16.0, -10.95]:
			var line := _line(height, x)
			var drop := wheels.drop_on(line)
			# Neither pulled up to the wheel nor down in the sand.
			assert_float(drop).is_between(0.3, 0.9)
			var whole := drop * 2.0
			for i in range(1, line.size()):
				whole += line[i].distance_to(line[i - 1])
			first = whole if first < 0.0 else first
			assert_float(whole).is_equal_approx(first, 0.001)


func test_the_rope_lies_on_the_wheels() -> void:
	var wheels := TideWheels.new(Vector3(-24.4, 1.4, 4.3), Vector3(-2.0, 1.4, 4.3))
	wheels.cut(_line(1.1, -22.4), 0.55)
	for height: float in [0.45, 2.1]:
		for at in wheels.over(_line(height, -22.4)):
			for wheel: Vector3 in [wheels.near, wheels.far]:
				assert_float(at.distance_to(wheel)).is_greater_equal(TideWheels.GROOVE - 0.001)


func test_a_line_hangs_by_what_is_left_over() -> void:
	var tight := TideWorks.line_of(Vector3.ZERO, Vector3(4.0, 0.0, 0.0), 4.0)
	var loose := TideWorks.line_of(Vector3.ZERO, Vector3(4.0, 0.0, 0.0), 4.1)
	assert_float(tight[TideWorks.LINE_PIECES / 2].y).is_equal_approx(0.0, 0.0001)
	assert_float(loose[TideWorks.LINE_PIECES / 2].y).is_between(-0.45, -0.3)
