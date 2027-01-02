extends GdUnitTestSuite
## The tide of the harbour: its heights hour by hour, where the sea stands for each light, and the
## one level that all the waters read.

const TOWN := "res://src/levels/narrows_porto/data/cittadina_grigio.json"
const SHADERS := "res://assets/art/shaders/"
const LOW := -1.467
const HIGH := 0.667
const TODAY := -0.3
const NEAR := 0.002


func test_the_springs_ebb_at_noon_and_are_full_at_dusk() -> void:
	assert_float(HarbourTide.level(18.75)).is_equal_approx(HIGH, NEAR)
	var lowest := INF
	var when := 0.0
	for tenth in range(80, 180):
		var now := HarbourTide.level(tenth * 0.1)
		if now < lowest:
			lowest = now
			when = tenth * 0.1
	assert_float(lowest).is_equal_approx(LOW, 0.01)
	assert_float(when).is_between(12.0, 13.2)
	assert_bool(HarbourTide.rising(15.0)).is_true()
	assert_bool(HarbourTide.rising(21.0)).is_false()


func test_the_neaps_move_the_sea_less_and_nothing_goes_past_the_springs() -> void:
	var spring := Vector2(INF, -INF)
	var neap := Vector2(INF, -INF)
	for tenth in 250:
		var now := HarbourTide.level(tenth * 0.1)
		spring = Vector2(minf(spring.x, now), maxf(spring.y, now))
		now = HarbourTide.level(7.0 * 24.0 + tenth * 0.1)
		neap = Vector2(minf(neap.x, now), maxf(neap.y, now))
	assert_float(spring.y - spring.x).is_between(2.0, 2.2)
	assert_float(neap.y - neap.x).is_between(1.1, 1.3)
	for hour in 24 * 15:
		assert_float(HarbourTide.level(hour)).is_between(LOW - NEAR, HIGH + NEAR)


func test_each_light_has_its_water() -> void:
	assert_float(HarbourTide.level_for("narrows_noon")).is_equal_approx(LOW, NEAR)
	assert_float(HarbourTide.level_for("narrows_dusk")).is_equal_approx(HIGH, NEAR)
	assert_float(HarbourTide.level_for("narrows_night")).is_equal_approx(TODAY, NEAR)


func test_the_sea_moves_only_while_the_tide_is_on() -> void:
	var sea := _sea()
	var told: Array[float] = []
	sea.level_changed.connect(func(height: float) -> void: told.append(height))
	var tide: TideKeeper = auto_free(TideKeeper.new())
	tide.set_up(sea, "narrows_noon")
	tide.follow("narrows_dusk")
	assert_float(sea.level).is_equal_approx(TODAY, NEAR)
	assert_bool(sea.has_moved()).is_false()
	assert_array(told).is_empty()
	tide.active = true
	assert_float(sea.level).is_equal_approx(HIGH, NEAR)
	assert_float(sea.water.position.y).is_equal_approx(HIGH, NEAR)
	tide.follow("narrows_noon")
	assert_float(sea.water.position.y).is_equal_approx(LOW, NEAR)
	tide.active = false
	assert_float(sea.water.position.y).is_equal_approx(TODAY, NEAR)
	assert_int(told.size()).is_equal(3)


## A shader with a level of its own would stay behind when the tide moves the sea.
func test_every_shader_reads_the_one_level() -> void:
	var found := 0
	for file in DirAccess.get_files_at(SHADERS):
		if not file.ends_with(".gdshader") and not file.ends_with(".gdshaderinc"):
			continue
		for line in FileAccess.get_file_as_string(SHADERS + file).split("\n"):
			if line.contains("uniform") and line.contains(" sea_level"):
				found += 1
				assert_str(line).override_failure_message(file).starts_with("global uniform")
	assert_int(found).is_equal(3)
	assert_bool(ProjectSettings.has_setting("shader_globals/sea_level")).is_true()


func test_the_shore_goes_out_with_the_ebb() -> void:
	var sea := _sea()
	var beach := Vector2(-3.0, 14.0)
	var depths := HarbourAudio.WATERLINE
	var today := sea.shore_near(beach, 20.0, depths)
	sea.level = LOW
	var ebb := sea.shore_near(beach, 20.0, depths)
	assert_bool(today.is_finite() and ebb.is_finite()).is_true()
	assert_float(ebb.x).is_less(today.x - 5.0)
	# Full water comes up to the walls: no sand is left for the waves to run on.
	sea.level = HIGH
	assert_bool(sea.shore_near(beach, 20.0, depths).is_finite()).is_false()


## Waves break where the water is shallow for them: drawn for another level they would fill a deep
## beach with rows of foam.
func test_the_waves_follow_the_level() -> void:
	var sea := _harbour()
	var today := _foam(sea)
	sea.level = HIGH
	assert_float(_foam(sea)).is_less(today * 0.3)
	# Deeper water, faster waves: they get to the beach sooner.
	var beach := Vector2(10.0, 10.0)
	var full := sea.sea_at(beach).r
	sea.level = LOW
	assert_float(sea.sea_at(beach).r).is_greater(full + 10.0)
	sea.level = TODAY
	assert_float(_foam(sea)).is_equal_approx(today, 0.0001)


func test_between_two_levels_the_waves_are_between_two_maps() -> void:
	var sea := _harbour()
	var spot := Vector2(-15.0, 15.0)
	var today := sea.sea_at(spot)
	sea.level = HIGH
	var full := sea.sea_at(spot)
	sea.level = (HIGH + TODAY) * 0.5
	var half := sea.sea_at(spot)
	assert_float(half.r).is_equal_approx((today.r + full.r) * 0.5, 0.05)
	assert_float(half.g).is_equal_approx((today.g + full.g) * 0.5, 0.01)
	# The bed does not move with the sea, nor does the sea leave the maps past the last one.
	assert_float(half.a).is_equal_approx(today.a, 0.001)
	sea.level = HIGH + 0.5
	assert_float(sea.sea_at(spot).g).is_equal_approx(full.g, 0.001)


func test_the_sand_remembers_how_high_the_sea_stood() -> void:
	# Six hours after the high water it had been everywhere, and just now only where it is.
	assert_float(HarbourTide.stood(LOW, 6.3)).is_equal_approx(HIGH, NEAR)
	assert_float(HarbourTide.stood(LOW, 0.0)).is_equal_approx(LOW, NEAR)
	assert_float(HarbourTide.stood(LOW, 4.0)).is_between(LOW + 1.0, HIGH)
	assert_float(HarbourTide.stood(HIGH, 4.0)).is_equal_approx(HIGH, NEAR)


func test_only_a_falling_tide_leaves_wet_sand() -> void:
	var sea := _sea()
	var tide: TideKeeper = auto_free(TideKeeper.new())
	tide.set_up(sea, "narrows_noon")
	assert_vector(sea.stood).is_equal(Vector2(TODAY, TODAY))
	tide.active = true
	assert_float(sea.stood.y).is_greater(sea.stood.x)
	assert_float(sea.stood.x).is_greater(LOW + 0.5)
	tide.follow("narrows_night")
	assert_vector(sea.stood).is_equal(Vector2(TODAY, TODAY))
	tide.follow("narrows_dusk")
	assert_float(sea.stood.y).is_equal_approx(HIGH, NEAR)


func test_levels_add_up_moon_and_sun() -> void:
	var levels := HarbourTide.levels_of({"today": -0.3, "middle": -0.5, "moon": 1.0, "sun": 0.25})
	assert_float(levels["alta viva"]).is_equal_approx(0.75, 0.001)
	assert_float(levels["bassa media"]).is_equal_approx(-1.5, 0.001)
	assert_float(levels["oggi"]).is_equal_approx(-0.3, 0.001)


func test_the_ford_follows_the_low_water() -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(TOWN))
	var low := INF
	for corner: Array in plan["guado"]:
		low = minf(low, corner[1])
	# Written again with cittadina.py after every change of the tide.
	assert_float(low - HarbourTide.levels["bassa media"]).is_between(-0.05, 0.3)


## Foam born on the beach and before it, as the mean of the map.
func _foam(sea: HarbourSea) -> float:
	var sum := 0.0
	for x in range(-20, 50, 2):
		for z in range(0, 40, 2):
			sum += sea.sea_at(Vector2(x, z)).b
	return sum / 700.0


## The sea of the game, with its maps for the ebb and for full water.
func _harbour() -> HarbourSea:
	return _sea("res://src/levels/narrows_porto/data/zone_mare.bin")


func _sea(map := "") -> HarbourSea:
	var sea: HarbourSea = auto_free(HarbourSea.new())
	if map != "":
		sea.map_path = map
	add_child(sea)
	sea.build(ShaderMaterial.new(), 1)
	return sea
