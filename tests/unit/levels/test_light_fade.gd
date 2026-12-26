extends GdUnitTestSuite
## The light of a story moment slides into the new one (LightFade, DayNightCycle.slide).

const MARSH := "res://src/levels/stillmere/data/stillmere_light_presets.json"


## A land with nothing but its light.
class BareLand:
	extends Node3D
	var sun := DirectionalLight3D.new()
	var environment := Environment.new()
	var lighting := StillmereLighting.load_file(MARSH)
	var lighting_path := MARSH
	var current_preset := ""
	var shadow_distance := 100.0

	func _init() -> void:
		add_child(sun)

	func go_to(preset: String) -> void:
		lighting.apply(preset, sun, environment)
		current_preset = preset


func _sun(energy: float, elevation: float) -> DirectionalLight3D:
	var sun: DirectionalLight3D = auto_free(DirectionalLight3D.new())
	sun.light_energy = energy
	sun.rotation_degrees = Vector3(-elevation, 0.0, 0.0)
	return sun


func _fade_between(
	sun: DirectionalLight3D, env: Environment, energy: float, to: float
) -> LightFade:
	var fade := LightFade.new(sun, env)
	sun.light_energy = energy
	sun.rotation_degrees = Vector3(-to, 0.0, 0.0)
	env.fog_light_color = Color.WHITE
	fade.aim()
	return fade


func test_the_first_picture_still_has_the_old_light() -> void:
	var sun := _sun(1.0, 60.0)
	var env := Environment.new()
	env.fog_light_color = Color.BLACK
	var fade := _fade_between(sun, env, 2.0, 20.0)
	assert_bool(fade.show(0.0)).is_true()
	assert_float(sun.light_energy).is_equal_approx(1.0, 0.001)
	assert_float(sun.rotation_degrees.x).is_equal_approx(-60.0, 0.01)
	assert_that(env.fog_light_color).is_equal(Color.BLACK)


func test_the_last_picture_has_the_new_light() -> void:
	var sun := _sun(1.0, 60.0)
	var env := Environment.new()
	var fade := _fade_between(sun, env, 2.0, 20.0)
	assert_bool(fade.show(LightFade.SECONDS)).is_false()
	assert_float(sun.light_energy).is_equal_approx(2.0, 0.001)
	assert_float(sun.rotation_degrees.x).is_equal_approx(-20.0, 0.01)
	assert_that(env.fog_light_color).is_equal(Color.WHITE)


## Shadows that raced over the ground would be worse than the jump: the sun turns while it is out.
func test_the_sun_jumps_only_behind_the_cloud() -> void:
	var sun := _sun(1.0, 60.0)
	var fade := _fade_between(sun, Environment.new(), 2.0, 20.0)
	var turn := sun.quaternion
	var energy := 1.0
	fade.show(0.0)
	turn = sun.quaternion
	while fade.show(1.0 / 60.0):
		if turn.angle_to(sun.quaternion) > 0.001:
			assert_float(sun.light_energy).is_less(0.01)
		assert_float(absf(sun.light_energy - energy)).is_less(0.05)
		turn = sun.quaternion
		energy = sun.light_energy


func test_a_sun_that_moves_a_little_keeps_shining() -> void:
	var sun := _sun(1.0, 60.0)
	var fade := _fade_between(sun, Environment.new(), 1.0, 58.0)
	fade.show(LightFade.SECONDS * 0.5)
	assert_float(sun.light_energy).is_equal_approx(1.0, 0.001)
	assert_float(sun.rotation_degrees.x).is_equal_approx(-59.0, 0.05)


func test_a_flat_ambient_becomes_a_sky_little_by_little() -> void:
	var env := Environment.new()
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	var fade := LightFade.new(_sun(1.0, 60.0), env)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 0.6
	fade.aim()
	fade.show(LightFade.SECONDS * 0.5)
	assert_float(env.ambient_light_sky_contribution).is_equal_approx(0.3, 0.001)
	fade.show(LightFade.SECONDS)
	assert_float(env.ambient_light_sky_contribution).is_equal_approx(0.6, 0.001)


## Hour to hour, hour to weather and back: no picture is far from the one before.
func test_the_story_never_changes_the_light_at_once() -> void:
	var land: BareLand = auto_free(BareLand.new())
	add_child(land)
	land.go_to("morning_hodag")
	var day := DayNightCycle.new()
	day.set_process(false)
	land.add_child(day)
	day._process(0.0)
	for preset: String in ["evening_fire", "overcast", "tarantasio", "sunset_ford"]:
		var before := _light_of(land)
		day.slide(land.go_to.bind(preset))
		assert_float(_step(before, _light_of(land))).is_less(0.001)
		for i in int(LightFade.SECONDS * 60.0) + 2:
			before = _light_of(land)
			day._process(1.0 / 60.0)
			assert_float(_step(before, _light_of(land))).is_less(0.06)
		assert_object(day._fade).is_null()


## A story moment opens a talk, and a talk stops the game.
func test_the_light_arrives_while_people_talk() -> void:
	var land: BareLand = auto_free(BareLand.new())
	add_child(land)
	land.go_to("morning_hodag")
	var day := DayNightCycle.new()
	land.add_child(day)
	day._process(0.0)
	day.slide(land.go_to.bind("evening_fire"))
	assert_bool(day.process_mode == Node.PROCESS_MODE_ALWAYS).is_true()
	get_tree().paused = true
	var hour := day.time_of_day
	for i in 12:
		day._process(LightFade.SECONDS / 10.0)
		hour = day.time_of_day if i == 0 else hour
	get_tree().paused = false
	assert_float(day.time_of_day).is_equal(hour)
	assert_object(day._fade).is_null()
	assert_bool(day.process_mode == Node.PROCESS_MODE_INHERIT).is_true()


func _light_of(land: BareLand) -> Array[float]:
	var fog := land.environment.fog_light_color
	var ambient := land.environment.ambient_light_color
	return [
		land.sun.light_energy,
		land.environment.tonemap_exposure,
		land.environment.ambient_light_energy,
		fog.r,
		fog.g,
		fog.b,
		ambient.r,
		ambient.g,
		ambient.b,
	]


func _step(a: Array[float], b: Array[float]) -> float:
	var most := 0.0
	for i in a.size():
		most = maxf(most, absf(a[i] - b[i]))
	return most


func test_a_light_that_only_rolled_calls_no_cloud() -> void:
	var sun := _sun(1.0, 60.0)
	var way := sun.basis.z
	sun.rotate_object_local(Vector3.BACK, 0.5)
	var fade := _fade_between(sun, Environment.new(), 1.0, 60.0)
	assert_bool(fade.has_cloud()).is_false()
	fade.show(LightFade.SECONDS * 0.5)
	assert_float(sun.light_energy).is_equal_approx(1.0, 0.001)
	assert_float(sun.basis.z.angle_to(way)).is_less(0.001)
