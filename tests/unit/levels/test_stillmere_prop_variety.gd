extends GdUnitTestSuite

const AT := Vector3(-168.0, 1.07, 68.3)


func test_a_loose_prop_takes_its_size_and_turn_from_its_place() -> void:
	var size := PropVariety.size_at("marsh_fish_traps", AT)
	assert_vector(PropVariety.size_at("marsh_fish_traps", AT)).is_equal(size)
	assert_vector(PropVariety.size_at("marsh_fish_traps", AT + Vector3(7, 0, 3))).is_not_equal(size)
	assert_float(size.x).is_between(0.84, 1.16)
	assert_float(size.y).is_between(0.83, 1.17)


func test_built_pieces_and_walls_keep_their_measures() -> void:
	for piece: String in ["marsh_house_two", "marsh_pier_4", "marsh_retain_250"]:
		assert_vector(PropVariety.size_at(piece, AT)).is_equal(Vector3.ONE)
		assert_vector(PropVariety.turn_at(piece, AT)).is_equal(Vector3.ZERO)


func test_boats_do_not_lean() -> void:
	var turn := PropVariety.turn_at("marsh_reed_boat", AT)
	assert_float(turn.x).is_equal(0.0)
	assert_float(turn.z).is_equal(0.0)
