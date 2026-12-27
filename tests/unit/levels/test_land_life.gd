## The life of the air of every land: complete data, sane numbers, hours that turn without a jump.
extends GdUnitTestSuite

const LANDS := [
	"hollow_plains", "stillmere", "cedar_deep", "eight_vales", "narrows", "floe", "scrivenhold"
]
const DATA := "res://src/levels/life/data/%s_life.json"
## Motes and swarm insects one land may hold in all: each is a transparent card.
const MOST_MOTES := 220
const MOST_IN_A_SWARM := 30


func _life(land: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(DATA % land))


func test_every_thing_in_the_air_says_why_it_is_there() -> void:
	for land: String in LANDS:
		var life := _life(land)
		for list: String in ["flocks", "motes", "swarms"]:
			for spec: Dictionary in life.get(list, []):
				(
					assert_str(String(spec.get("why", "")))
					. override_failure_message("%s: %s without a reason" % [land, list])
					. is_not_empty()
				)


func test_flocks_have_a_model_and_fly_at_the_pace_of_a_bird() -> void:
	for land: String in LANDS:
		for spec: Dictionary in _life(land).get("flocks", []):
			var path := Wildlife.MODEL_DIR + String(spec["model"]) + ".glb"
			assert_bool(ResourceLoader.exists(path)).override_failure_message(path).is_true()
			var ring: Array = spec["ring"]
			var around := PI * (float(ring[0]) + float(ring[1]))
			(
				assert_float(around / float(spec["lap_seconds"]))
				. override_failure_message("%s: pace of %s" % [land, spec["model"]])
				. is_between(3.0, 15.0)
			)


func test_the_air_never_holds_more_motes_than_its_budget() -> void:
	for land: String in LANDS:
		var life := _life(land)
		var motes := 0
		for spec: Dictionary in life.get("motes", []):
			motes += int(spec["count"])
		assert_int(motes).override_failure_message(land).is_less_equal(MOST_MOTES)
		for spec: Dictionary in life.get("swarms", []):
			assert_int(int(spec["count"])).is_less_equal(MOST_IN_A_SWARM)


func test_things_come_and_go_little_by_little() -> void:
	assert_float(LandLife.out_at([6, 20], 12.0)).is_equal(1.0)
	assert_float(LandLife.out_at([6, 20], 6.25)).is_equal_approx(0.5, 0.001)
	assert_float(LandLife.out_at([6, 20], 22.0)).is_equal(0.0)


func test_hours_may_run_past_midnight() -> void:
	assert_float(LandLife.out_at([20, 4], 0.0)).is_equal(1.0)
	assert_float(LandLife.out_at([20, 28], 2.0)).is_equal(1.0)
	assert_float(LandLife.out_at([20, 4], 12.0)).is_equal(0.0)
	assert_float(LandLife.out_at([0, 24], 0.0)).is_equal(1.0)


func test_a_flock_makes_whole_laps_before_the_shader_clock_restarts() -> void:
	var laps := LandLife.laps_for(47.0)
	assert_float(laps).is_equal(roundf(laps))
	assert_float(LandLife.laps_for(99999.0)).is_equal(1.0)
