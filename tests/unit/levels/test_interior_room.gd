extends GdUnitTestSuite

const ROOM_COUNT := 16


func _sample() -> Dictionary:
	return {
		"rooms":
		{
			"shop": {"exits": [{"to": "outside", "at": [0, 0, 2], "arrive": [0, 0, 1]}]},
			"cellar": {"exits": [{"to": "shop", "at": [0, 0, 0], "arrive": [1, 0, 0]}]},
			"attic": {"exits": [{"to": "nowhere", "at": [0, 0, 0]}]},
		}
	}


func test_data_file_has_every_room_and_sound_links() -> void:
	var data := InteriorRoom.load_data()
	assert_array(InteriorRoom.room_ids(data)).has_size(ROOM_COUNT)
	assert_array(InteriorRoom.validate(data)).is_empty()


func test_missing_file_returns_empty_data() -> void:
	assert_dict(InteriorRoom.load_data("res://does/not/exist.json")).is_empty()


func test_validate_reports_broken_links() -> void:
	(
		assert_array(InteriorRoom.validate(_sample()))
		. contains_exactly_in_any_order(
			[
				"cellar -> shop: no way back",
				"attic -> nowhere: cannot be reached",
				"attic -> nowhere: unknown room",
			]
		)
	)


func test_unknown_room_is_refused() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	assert_bool(room.build(&"nowhere", _sample())).is_false()


func test_arrival_looks_away_from_the_way_in() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	room.with_environment = false
	assert_bool(room.build(&"bakery_loft", InteriorRoom.load_data())).is_true()
	var exit := room.get_node("Exit_bakery") as Area3D
	var spot := room.arrival(&"bakery")
	var away := spot.origin - exit.position
	assert_float(away.x * -spot.basis.z.x + away.z * -spot.basis.z.z).is_greater(0.0)


func test_cutaway_hides_and_restores_the_ceiling() -> void:
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	room.with_environment = false
	room.build(&"inn_landing", InteriorRoom.load_data())
	var ceiling := room.find_child("Ceiling", true, false) as Node3D
	room.set_cutaway(true)
	assert_bool(ceiling.visible).is_false()
	room.set_cutaway(false)
	assert_bool(ceiling.visible).is_true()
