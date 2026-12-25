## Stairs steeper than Wren walks get an unseen slope from the "ramps" of interiors.json.
extends GdUnitTestSuite

const STEEP_ROOMS: Array[String] = ["nr_drum_house", "nr_salt_house", "nr_shell_shop", "dyer"]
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
