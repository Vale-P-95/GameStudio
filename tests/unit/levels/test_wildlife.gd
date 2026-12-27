## The small animals: their data is complete and they keep to their hours.
extends GdUnitTestSuite

const LANDS := [
	"hollow_plains", "stillmere", "cedar_deep", "eight_vales", "narrows", "floe", "scrivenhold"
]


func _kinds() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(Wildlife.KINDS_PATH))


func test_every_kind_has_its_models() -> void:
	var kinds := _kinds()
	for kind: String in kinds:
		var spec: Dictionary = kinds[kind]
		for key in ["model", "fly_model"]:
			if spec.has(key):
				var path: String = Wildlife.MODEL_DIR + spec[key] + ".glb"
				assert_bool(ResourceLoader.exists(path)).override_failure_message(path).is_true()


func test_every_group_names_a_known_kind() -> void:
	var kinds := _kinds()
	for land: String in LANDS:
		var path := "res://src/levels/wildlife/data/%s_wildlife.json" % land
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
		for group: Dictionary in data["groups"]:
			assert_bool(kinds.has(group["kind"])).is_true()
			assert_int(int(group["count"])).is_between(1, 12)


func test_butterflies_stay_in_when_it_rains_or_at_night() -> void:
	var butterfly: Dictionary = _kinds()["butterfly"]
	assert_bool(Wildlife.is_out(butterfly, 12.0, false)).is_true()
	assert_bool(Wildlife.is_out(butterfly, 12.0, true)).is_false()
	assert_bool(Wildlife.is_out(butterfly, 23.0, false)).is_false()


func test_frogs_are_out_in_the_rain_at_night() -> void:
	assert_bool(Wildlife.is_out(_kinds()["frog"], 23.0, true)).is_true()


func test_every_voice_waits_a_long_and_uneven_time() -> void:
	var kinds := _kinds()
	for kind: String in kinds:
		var spec: Dictionary = kinds[kind]
		if spec.has("voice"):
			var pause: Array = spec["pause"]
			assert_float(float(pause[0])).is_greater_equal(5.0)
			assert_float(float(pause[1])).is_greater(float(pause[0]))


func test_a_running_wren_scares_from_farther_than_a_still_one() -> void:
	var still := Wildlife.flee_reach(4.0, 0.0)
	var walking := Wildlife.flee_reach(4.0, Wildlife.WALK_PACE)
	var running := Wildlife.flee_reach(4.0, Wildlife.RUN_PACE)
	assert_float(still).is_less(walking)
	assert_float(walking).is_equal_approx(4.0, 0.001)
	assert_float(running).is_equal_approx(6.0, 0.001)


func test_animals_shrink_away_before_their_group_sleeps() -> void:
	assert_float(Wildlife.shown_at(-5.0)).is_equal(1.0)
	assert_float(Wildlife.shown_at(Wildlife.FADING * 0.5)).is_between(0.4, 0.6)
	assert_float(Wildlife.shown_at(Wildlife.FADING)).is_equal(0.0)
