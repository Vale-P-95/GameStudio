## The lanterns and the fire of the tower through a day of the harbour.
extends GdUnitTestSuite

const SCENE := "res://src/levels/narrows_porto/narrows_porto.tscn"
## Hour and how much the lanterns burn: noon, sunset, deep night, the last of the night, dawn.
const HOURS: Dictionary[float, float] = {13.0: 0.0, 18.4: 1.0, 0.0: 1.0, 5.0: 1.0, 6.4: 1.0}


func test_the_lanterns_and_the_fire_burn_from_sunset_to_dawn() -> void:
	var level: NarrowsPorto = load(SCENE).instantiate()
	level.with_player = false
	add_child(level)
	auto_free(level)
	var clock: DayNightCycle = level.get_node("DayNightCycle")
	clock.day_minutes = 0.0
	var tower := level.get_node("Torre") as LightTower
	var lanterns: Array[OmniLight3D] = []
	for corner: FinishedCorner in level.find_children("*", "FinishedCorner", false, false):
		lanterns.append_array(corner.lanterns())
	assert_array(lanterns).is_not_empty()
	for hour in HOURS:
		clock.time_of_day = hour
		clock.apply()
		await await_idle_frame()
		await await_idle_frame()
		var lit := HOURS[hour] > 0.0
		for lamp in lanterns:
			var said := "lantern at hour %.1f" % hour
			assert_bool(lamp.visible).override_failure_message(said).is_equal(lit)
			assert_bool(lamp.shadow_enabled).override_failure_message(said).is_equal(lit)
		var share := lerpf(tower.fire_by_day, 1.0, HOURS[hour])
		(
			assert_float(tower.fire.share)
			. override_failure_message("fire at %.1f" % hour)
			. is_equal_approx(share, 0.01)
		)


func test_the_moon_is_not_taken_for_the_sun_however_high_it_hangs() -> void:
	var light: Node3D = auto_free(Node3D.new())
	add_child(light)
	light.rotation_degrees.x = -45.0
	assert_float(DayNightCycle.sun_height(light)).is_equal_approx(sin(deg_to_rad(45.0)), 0.001)
	light.set_meta(DayNightCycle.MOONLIT, true)
	assert_float(FinishedCorner.dusk(DayNightCycle.sun_height(light))).is_equal(1.0)
