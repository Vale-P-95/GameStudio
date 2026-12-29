extends GdUnitTestSuite
## Roads of the vaults, of the wall climb and of the pull-up.


func test_the_vault_nearest_in_height_is_chosen() -> void:
	assert_str(WrenMoves.vault_for(0.35)).is_equal("vault_low")
	assert_str(WrenMoves.vault_for(0.8)).is_equal("vault_mid")
	assert_str(WrenMoves.vault_for(1.2)).is_equal("vault_high")


func test_a_vault_starts_where_wren_is_and_lands_past_the_wall() -> void:
	var move := WrenMoves.vault(1.0, 0.9, 0.7, 6.0)
	move.face = Vector3(0, 0, -0.7)
	assert_vector(move.place(0.0)).is_equal_approx(Vector3.ZERO, Vector3.ONE * 0.001)
	assert_float(move.end().z).is_less(-0.7 - 0.9 - 0.3)
	assert_float(move.end().y).is_equal_approx(0.0, 0.001)


func test_a_vault_never_jumps_between_frames() -> void:
	var move := WrenMoves.vault(1.2, 0.4, 0.5, 6.0)
	move.face = Vector3(0, 0, -0.5)
	var last := move.place(0.0)
	for i in range(1, int(move.seconds() * 60.0)):
		var now := move.place(i / 60.0)
		assert_float(now.distance_to(last)).is_less(0.2)
		last = now


func test_a_low_edge_skips_the_hang() -> void:
	var low := WrenMoves.pull(1.3, 1.0)
	var high := WrenMoves.pull(2.2, 1.0)
	assert_float(high.from_time).is_equal(0.0)
	assert_float(low.seconds()).is_less(high.seconds())


func test_a_pull_up_ends_standing_on_the_edge() -> void:
	var move := WrenMoves.pull(1.8, 1.0)
	move.face = Vector3(0, 0, -0.4)
	assert_float(move.end().y).is_equal_approx(1.8, 0.01)
	assert_float(move.end().z).is_less(-0.55)
