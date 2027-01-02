extends GdUnitTestSuite
## The map of where the sun does not reach: two squares side by side, one stretch of the day.

const STEPS := 16


## The first square is in the shade from 1 m to 6 m, the second up to 3 m.
func _map() -> SunShadeMap:
	var map := SunShadeMap.new()
	map.columns = 2
	map.rows = 1
	map.steps = STEPS
	map.ways = PackedVector3Array([Vector3.RIGHT, Vector3(1.0, 1.0, 0.0).normalized()])
	var bits: PackedByteArray = [0b11111100, 0b00001111, 0b00111111, 0]
	map.packed = bits.compress(FileAccess.COMPRESSION_DEFLATE)
	return map


func test_a_box_is_covered_only_if_all_of_it_is() -> void:
	var map := _map()
	assert_bool(map.covers(AABB(Vector3(0.2, 1.1, 0.2), Vector3(1.0, 4.5, 1.0)), 0)).is_true()
	assert_bool(map.covers(AABB(Vector3(0.2, 0.6, 0.2), Vector3(1.0, 1.0, 1.0)), 0)).is_false()
	assert_bool(map.covers(AABB(Vector3(0.2, 5.0, 0.2), Vector3(1.0, 1.2, 1.0)), 0)).is_false()
	# Over both squares: as high as the lower of the two.
	assert_bool(map.covers(AABB(Vector3(1.0, 1.1, 0.2), Vector3(2.0, 1.5, 1.0)), 0)).is_true()
	assert_bool(map.covers(AABB(Vector3(1.0, 1.1, 0.2), Vector3(2.0, 3.0, 1.0)), 0)).is_false()


func test_outside_the_map_nothing_is_covered() -> void:
	var map := _map()
	var box := AABB(Vector3(0.2, 1.1, 0.2), Vector3.ONE)
	assert_bool(map.covers(box, -1)).is_false()
	assert_bool(map.covers(box, 1)).is_false()
	assert_bool(map.covers(AABB(Vector3(-0.2, 1.1, 0.2), Vector3.ONE), 0)).is_false()
	assert_bool(map.covers(AABB(Vector3(3.5, 1.1, 0.2), Vector3.ONE), 0)).is_false()
	assert_bool(map.covers(AABB(Vector3(0.2, 1.1, 0.2), Vector3(1.0, 20.0, 1.0)), 0)).is_false()


func test_a_sun_off_its_path_is_in_no_stretch() -> void:
	var map := _map()
	assert_int(map.stretch_at(Vector3(1.0, 0.3, 0.0).normalized())).is_equal(0)
	assert_int(map.stretch_at(Vector3(1.0, 0.3, 0.2).normalized())).is_equal(-1)
	assert_int(map.stretch_at(Vector3.UP)).is_equal(-1)


func test_who_goes_in_the_shade_changes_layer_and_comes_back() -> void:
	for layers: int in [1, ShorePlants.LOW_LAYER, 1 | LitRoom.GUEST_LAYER]:
		var hidden := SunShade.layers_in(layers, true)
		assert_int(hidden & (1 | ShorePlants.LOW_LAYER)).is_equal(0)
		assert_int(SunShade.layers_in(hidden, true)).is_equal(hidden)
		assert_int(SunShade.layers_in(hidden, false)).is_equal(layers)


func test_a_thing_is_hidden_in_its_own_stretches() -> void:
	var map := _map()
	map.ways.append_array([Vector3.UP, Vector3(0.1, 1.0, 0.0).normalized()])
	for i in 9:
		map.things.append(100 + i)
	# The ninth thing in the first stretch, the second in the other one.
	var bits: PackedByteArray = [0, 1, 0b10, 0]
	map.packed_things = bits.compress(FileAccess.COMPRESSION_DEFLATE)
	assert_bool(map.hides(map.place_of(108), 0)).is_true()
	assert_bool(map.hides(map.place_of(108), 1)).is_false()
	assert_bool(map.hides(map.place_of(101), 0)).is_false()
	assert_bool(map.hides(map.place_of(101), 1)).is_true()
	assert_bool(map.hides(map.place_of(7), 0)).is_false()
	assert_bool(map.hides(map.place_of(108), -1)).is_false()


func test_a_thing_that_moves_or_changes_is_not_known_any_more() -> void:
	var box := AABB(Vector3(1.0, 2.0, 3.0), Vector3.ONE)
	var key := SunShadeMap.thing_key(box, 12)
	assert_int(SunShadeMap.thing_key(box, 12)).is_equal(key)
	assert_int(SunShadeMap.thing_key(box, 13)).is_not_equal(key)
	assert_int(SunShadeMap.thing_key(AABB(Vector3(1.1, 2.0, 3.0), Vector3.ONE), 12)).is_not_equal(
		key
	)
