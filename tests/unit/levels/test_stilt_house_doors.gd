## The doors of the stilt houses of Stillmere and of the camp of Floe lead to furnished rooms.
extends GdUnitTestSuite

const LEVELS := "res://src/levels/stillmere/data/stillmere_levels.json"
const FLOE := "res://src/levels/floe/data/floe_objects.json"


func test_every_listed_house_stands_in_the_village() -> void:
	var rooms := _read(StillmereLevels.ROOMS_PATH)
	var pieces: Array = _read(LEVELS)["pieces"]
	for house: Dictionary in rooms["houses"]:
		var found := pieces.filter(
			func(entry: Dictionary) -> bool:
				var one := {"houses": [house], "leaves": rooms["leaves"]}
				return not StillmereLevels.door_ways(entry, one).is_empty()
		)
		assert_int(found.size()).override_failure_message(str(house)).is_equal(1)


func test_every_room_of_the_marsh_has_one_door() -> void:
	var led := []
	var rooms := _read(StillmereLevels.ROOMS_PATH)
	for house: Dictionary in rooms["houses"]:
		led.append_array(house["rooms"])
	led.sort()
	var marsh: Array = InteriorRoom.load_data()["rooms"].keys().filter(
		func(id: String) -> bool: return id.begins_with("marsh_")
	)
	marsh.sort()
	assert_array(led).is_equal(marsh)


func test_a_house_without_rooms_stays_shut() -> void:
	var pim := {"piece": "marsh_house_two", "x": -264.0, "z": 113.0, "doors": []}
	assert_array(StillmereLevels.door_ways(pim, _read(StillmereLevels.ROOMS_PATH))).is_empty()


func test_the_doors_of_floe_lead_to_rooms() -> void:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	var kinds: Dictionary = ObjectPlacer.load_kinds(FLOE)
	for kind: String in ["floe_outpost", "floe_ice_house", "floe_bone_hall", "floe_sod_house"]:
		var doors: Array = kinds[kind].get("doors", []) + kinds[kind].get("ways", [])
		assert_int(doors.size()).is_equal(1)
		assert_bool(rooms.has(doors[0]["room"])).is_true()


func test_a_door_on_a_balcony_names_its_own_distance() -> void:
	var door := {"at": [0.0, 3.0, 2.0], "yaw": 0.0, "width": 1.0, "step": 0.6}
	assert_vector(InteriorVisits.doorstep(door).origin).is_equal_approx(
		Vector3(0.5, 3.0, 2.6), Vector3.ONE * 0.001
	)


func _read(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(path))
