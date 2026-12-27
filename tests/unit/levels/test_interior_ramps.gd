## Stairs steeper than Wren walks get an unseen slope from the "ramps" of interiors.json.
extends GdUnitTestSuite

## Rooms whose flight comes out in an open well: the room -> the room it leads to.
const WELLS := {
	"nr_drum_house": "nr_drum_up",
	"nr_shell_shop": "nr_shell_up",
	"nr_salt_house": "nr_salt_up",
	"ev_balcony_house": "ev_balcony_up",
	"ev_teahouse": "ev_teahouse_up",
	"ev_water_mill": "ev_mill_loft",
	"inn_common": "inn_landing",
	"cd_great_hall": "cd_great_loft",
}
## Those that turn in the corner on a landing.
const TURNING: Array[String] = [
	"nr_drum_house", "nr_shell_shop", "nr_salt_house", "ev_balcony_house"
]
## Whoever leaves at the foot of the stair never climbs it.
const LEAVES_AT_FOOT: Array[String] = ["tower_house", "elders_cellar"]
## Steepest floor Wren walks up (deg).
const WALKABLE := 45.0


func test_unseen_slopes_are_walkable() -> void:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	for id: String in rooms:
		for ramp: Array in rooms[id].get("ramps", []):
			assert_float(_slope(ramp)).override_failure_message(id).is_between(0.0, WALKABLE)
			assert_float(float(ramp[2])).is_greater(0.0)


func test_every_stair_she_climbs_is_walkable() -> void:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	var flights := 0
	for id: String in rooms:
		if LEAVES_AT_FOOT.has(id):
			continue
		for flight: Array in rooms[id].get("stairs", []):
			flights += 1
			assert_float(_slope(flight)).override_failure_message(id).is_between(
				-WALKABLE, WALKABLE
			)
	assert_int(flights).is_greater(20)


func test_build_adds_one_slab_for_each_ramp() -> void:
	var slope := [[0.0, 0.0, 1.0], [0.0, 1.0, -1.0], 0.9]
	var data := InteriorRoom.load_data().duplicate(true)
	var id := "nr_salt_house"
	data["rooms"][id]["ramps"] = [slope, slope]
	var room: InteriorRoom = auto_free(InteriorRoom.new())
	add_child(room)
	assert_bool(room.build(StringName(id), data)).is_true()
	assert_int(room.get_node("Ramps").get_child_count()).is_equal(2)


func test_open_wells_leave_the_camera_room_above() -> void:
	var rooms: Dictionary = InteriorRoom.load_data()["rooms"]
	for id: String in WELLS:
		var room: Dictionary = rooms[id]
		assert_bool(room.has("ramps")).override_failure_message(id).is_false()
		var leads_up := func(exit: Dictionary) -> bool: return exit["to"] == WELLS[id]
		var way: Dictionary = room["exits"].filter(leads_up)[0]
		var top := InteriorVisits.camera_top_of(room)
		assert_float(top).override_failure_message(id).is_greater(float(way["at"][1]) + 1.7)
		if TURNING.has(id):
			# Whoever comes down is at the foot of the flight, on the floor.
			assert_float(float(way["arrive"][1])).override_failure_message(id).is_equal(0.0)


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


## Steepness of a flight or slope [foot, top, width] (deg).
func _slope(flight: Array) -> float:
	var run := Vector2(flight[1][0] - flight[0][0], flight[1][2] - flight[0][2]).length()
	return rad_to_deg(atan2(float(flight[1][1]) - float(flight[0][1]), run))
