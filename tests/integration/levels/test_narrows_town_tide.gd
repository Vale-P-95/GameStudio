extends GdUnitTestSuite
## Step 3 of the town of the Levante (greybox): the customs yard, the sewer that the tide opens and
## shuts, the cave under the market and the stair of the giants, with Wren's real controller.

const Visit := preload("res://tests/integration/levels/town_visit.gd")
const SEWER := "Fogna dei contrabbandieri"
const SHELF := "Grotta: dal pontile al ripiano nascosto"
## Ticks the raft is given to come to the new level of the sea.
const AFLOAT := 240
const CAMERA_NEAR := 1.2

var _visit: Visit
var _level: NarrowsTown


func before() -> void:
	_visit = Visit.new(self)
	_level = _visit.level


func after() -> void:
	_visit.end()


func before_test() -> void:
	await _visit.begin_again()


## The way of the sewer from the corner nearest to `from` to the one nearest to `to`.
func _part_of_the_sewer(from: Vector3, to: Vector3) -> Array:
	var way: Array = _level.data["percorsi"][SEWER]["punti"]
	var nearest := func(at: Vector3) -> int:
		var best := 0
		for i in way.size():
			var gap := NarrowsPorto.point_of(way[i]).distance_to(at)
			if gap < NarrowsPorto.point_of(way[best]).distance_to(at):
				best = i
		return best
	return way.slice(nearest.call(from), nearest.call(to) + 1)


func test_the_sewer_is_open_with_the_low_water_and_today() -> void:
	var way := _part_of_the_sewer(_visit.place("Bocca della fogna"), _visit.place("Grotta"))
	for tide: String in ["bassa media", "oggi"]:
		var walk := await _visit.walk_with_tide(way, tide)
		assert_str(walk.fault).is_empty()
		assert_int(walk.reached).override_failure_message(tide).is_equal(way.size())
		assert_int(walk.given_back).is_equal(0)


func test_the_high_water_shuts_the_mouth_of_the_sewer() -> void:
	var quay := NarrowsPorto.point_of([160.0, 3.5, 7.0])
	var way := _part_of_the_sewer(quay, _visit.place("Grotta"))
	var walk := await _visit.walk_with_tide(way, "alta media")
	assert_int(walk.reached).is_less(way.size())
	assert_int(walk.given_back).is_greater(0)


## Whoever is inside when the sea shuts the mouth stands dry, and goes out by the yard.
func test_nobody_is_trapped_in_the_cave_by_the_highest_water() -> void:
	var foot := _visit.place("Grotta")
	assert_float(foot.y).is_greater(HarbourTide.levels["alta viva"])
	var way: Array = _level.data["percorsi"][SEWER]["punti"]
	way = way.slice(way.find(_part_of_the_sewer(foot, foot)[0]))
	assert_int(way.size()).is_greater(3)
	var walk := await _visit.walk_with_tide(way, "alta viva")
	assert_str(walk.fault).is_empty()
	assert_int(walk.reached).is_equal(way.size())
	assert_int(walk.given_back).is_equal(0)


## Whether from the pier of the cave she gets up to the hidden shelf with this tide: by the raft, or
## at a run, with one leap.
func _gets_to_the_shelf(tide: String, at_once := false) -> bool:
	_level.set_tide(tide)
	await PhysicsTicks.run(self, AFLOAT)
	var stops: Array = _level.data["prove"][SHELF].duplicate(true)
	if at_once:
		stops.remove_at(1)
		stops[1]["salta"] = true
	else:
		stops[1]["punto"][1] = _level.rafts[0].position.y
	var climb := await _visit.climb_along(stops, at_once)
	if climb.fault != "":
		return false
	# Under the vault the camera has to stay out of her hair.
	assert_float(climb.eye).is_greater(CAMERA_NEAR)
	return true


func test_only_the_high_water_lifts_her_to_the_hidden_shelf() -> void:
	assert_bool(await _gets_to_the_shelf("alta media")).is_true()
	assert_bool(await _gets_to_the_shelf("alta viva")).is_true()


func test_the_low_water_leaves_the_hidden_shelf_out_of_reach() -> void:
	assert_bool(await _gets_to_the_shelf("oggi")).is_false()
	assert_bool(await _gets_to_the_shelf("bassa media")).is_false()
	assert_bool(await _gets_to_the_shelf("oggi", true)).is_false()


func test_she_goes_over_the_wall_of_the_yard_both_ways() -> void:
	assert_str((await _visit.climb("Dogana: dal mercato giu' nel cortile")).fault).is_empty()
	var climb := await _visit.climb("Dogana: dal cortile su al mercato")
	assert_str(climb.fault).is_empty()
	assert_bool(climb.vaulted).is_true()


func test_she_climbs_the_stair_of_the_giants() -> void:
	var climb := await _visit.climb("Scala dei giganti: su")
	assert_str(climb.fault).is_empty()
	assert_bool(climb.vaulted).is_true()


func test_she_comes_down_the_stair_of_the_giants() -> void:
	assert_str((await _visit.climb("Scala dei giganti: giu'")).fault).is_empty()
