## Stairs steeper than Wren walks get an unseen slope from the "ramps" of interiors.json.
extends GdUnitTestSuite

const STEEP_ROOMS: Array[String] = ["nr_salt_house", "dyer"]
## Stairs with a landing in the corner: the room -> the room they lead to.
const TURNING := {"nr_drum_house": "nr_drum_up", "nr_shell_shop": "nr_shell_up"}
## Steepest floor Wren walks up (deg).
const WALKABLE := 45.0


func test_ramps_of_steep_stairs_are_walkable() -> void:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	for id in STEEP_ROOMS:
		assert_bool(rooms[id].has("ramps")).override_failure_message(id).is_true()
	for id: String in rooms:
		for ramp: Array in rooms[id].get("ramps", []):
			var run := Vector2(ramp[1][0] - ramp[0][0], ramp[1][2] - ramp[0][2]).length()
			var rise: float = ramp[1][1] - ramp[0][1]
			assert_float(rad_to_deg(atan2(rise, run))).override_failure_message(id).is_between(
				0.0, WALKABLE
			)
			assert_float(float(ramp[2])).is_greater(0.0)


func test_build_adds_one_slab_for_each_ramp() -> void:
	var data := InteriorRoom.load_data()
	for id in STEEP_ROOMS:
		var room: InteriorRoom = auto_free(InteriorRoom.new())
		add_child(room)
		assert_bool(room.build(StringName(id), data)).is_true()
		var body := room.get_node("Ramps")
		assert_int(body.get_child_count()).is_equal(data["rooms"][id]["ramps"].size())


func test_turning_stairs_are_gentle_and_leave_the_camera_room_above() -> void:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	for id: String in TURNING:
		var room: Dictionary = rooms[id]
		assert_bool(room.has("ramps")).override_failure_message(id).is_false()
		var leads_up := func(exit: Dictionary) -> bool: return exit["to"] == TURNING[id]
		var way: Dictionary = room["exits"].filter(leads_up)[0]
		# Whoever comes down is at the foot of the flight, on the floor.
		assert_float(float(way["arrive"][1])).override_failure_message(id).is_equal(0.0)
		var top := InteriorVisits.camera_top_of(room)
		assert_float(top).override_failure_message(id).is_greater(float(way["at"][1]) + 1.7)


func test_camera_top_stays_under_the_ceiling_without_a_stairwell() -> void:
	assert_float(InteriorVisits.camera_top_of({"size": [6.0, 5.0, 2.8]})).is_equal_approx(
		2.5, 0.001
	)
	var open := {"size": [6.0, 5.0, 2.8], "cam_top": 5.1}
	assert_float(InteriorVisits.camera_top_of(open)).is_equal_approx(5.1, 0.001)


func test_nothing_lies_on_the_landing_of_the_inn_cellar() -> void:
	var room: Dictionary = InteriorRoom.load_data()["rooms"]["inn_cellar"]
	var landing: float = room["exits"][0]["at"][1]
	for prop: Dictionary in room["props"]:
		var at: Array = prop["pos"]
		var over: bool = at[0] > 1.0 and at[0] < 4.35 and at[2] < -2.2 and at[1] < landing + 0.1
		assert_bool(over).override_failure_message(str(prop["name"], at)).is_false()
