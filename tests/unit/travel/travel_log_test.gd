extends GdUnitTestSuite
## Refuges read and roads walked (D-062).

const LAND := "res://src/levels/stillmere/stillmere_world.tscn"
const SPOT := Vector3(-210.0, 2.0, 93.0)


func test_save_round_trip_keeps_refuges_and_roads() -> void:
	var book := TravelLog.new()
	book.note_refuge(LAND, "S04f", SPOT)
	book.learn(LAND, "archive_road:3")
	var copy := TravelLog.new()
	copy.load_state(JSON.parse_string(JSON.stringify(book.save_state())))
	assert_int(copy.refuges().size()).is_equal(1)
	assert_vector(copy.refuges()[0]["spot"]).is_equal(SPOT)
	assert_bool(copy.knows(LAND, "archive_road:3")).is_true()
	assert_bool(copy.knows(LAND, "archive_road:4")).is_false()


func test_an_empty_state_forgets_everything() -> void:
	var book := TravelLog.new()
	book.note_refuge(LAND, "S04f", SPOT)
	book.load_state({})
	assert_array(book.refuges()).is_empty()


func test_the_refuge_underfoot_is_not_a_destination() -> void:
	var book := TravelLog.new()
	book.note_refuge(LAND, "S04f", SPOT)
	book.note_refuge(LAND, "S09c", SPOT + Vector3(300.0, 0.0, 0.0))
	var out := TravelScreen.elsewhere(book.refuges(), LAND, SPOT + Vector3(2.0, 0.0, 0.0))
	assert_int(out.size()).is_equal(1)
	assert_str(out[0]["id"]).is_equal("S09c")


func test_the_land_key_comes_from_the_scene_name() -> void:
	assert_str(TravelScreen.land_key(LAND)).is_equal("UI.TRAVEL.LAND.STILLMERE")
