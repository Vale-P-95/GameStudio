extends GdUnitTestSuite

const SEED := 7
const WIND := Vector2(0.6, 0.8)
const SPEC := {"count": 20, "speed": 0.02, "size": [0.8, 1.5], "life": [200, 400], "swing": 0.3}


func _pictures() -> Array:
	var pictures := []
	for i in 6:
		var kind: String = ["tower", "heap", "wisp"][i % 3]
		pictures.append(
			{"kind": kind, "rect": [0.1 * i, 0.0, 0.1, 0.5], "aspect": 2.5, "foot": 0.1}
		)
	return pictures


func _drift(spec := SPEC) -> CloudDrift:
	return CloudDrift.new(spec, _pictures(), SEED)


func _places(drift: CloudDrift) -> Array:
	return drift.clouds.map(func(c: CloudDrift.Cloud) -> Vector2: return c.at)


func test_the_same_seed_gives_the_same_sky() -> void:
	var one := _drift()
	var two := _drift()
	for i in 50:
		one.advance(5.0, WIND)
		two.advance(5.0, WIND)

	assert_array(_places(one)).is_equal(_places(two))


func test_clouds_go_with_the_wind() -> void:
	var drift := _drift()
	var cloud := drift.clouds[8]
	cloud.age = cloud.life * 0.4
	var before := cloud.at

	drift.advance(10.0, WIND)

	assert_vector(cloud.at - before).is_equal_approx(WIND * 0.2, Vector2.ONE * 0.0001)


func test_a_cloud_that_ends_comes_back_as_another_with_nothing_to_see() -> void:
	var drift := _drift()
	var cloud := drift.clouds[8]
	var was := cloud.seed_of
	cloud.age = cloud.life

	drift.advance(0.1, WIND)

	assert_float(cloud.seed_of).is_not_equal(was)
	assert_float(drift.wear(cloud)).is_greater(0.99)


func test_no_cloud_appears_or_vanishes_at_once() -> void:
	var drift := _drift()
	var step := 1.0 / 30.0
	for i in 3000:
		var before := {}
		for cloud in drift.clouds:
			before[cloud] = [cloud.seed_of, drift.wear(cloud)]
		drift.advance(step * 10.0, WIND)
		for cloud in drift.clouds:
			if cloud.seed_of == before[cloud][0]:
				assert_float(absf(drift.wear(cloud) - before[cloud][1])).is_less(0.05)
			else:
				assert_float(before[cloud][1]).is_greater(0.95)


func test_all_the_pictures_are_used_before_one_comes_back() -> void:
	var drift := _drift({"count": 6})
	var used := {}
	for cloud in drift.clouds:
		used[cloud.picture] = true

	assert_int(used.size()).is_equal(6)


func test_the_sky_never_gets_more_clouds_than_it_can_draw() -> void:
	var sky := ShaderMaterial.new()
	var drift := _drift({"count": 500})

	drift.show_on(sky)

	assert_int(drift.clouds.size()).is_equal(CloudDrift.MOST)
	assert_int(sky.get_shader_parameter("cloud_count")).is_less_equal(CloudDrift.MOST)


func test_without_pictures_the_sky_is_clear() -> void:
	var sky := ShaderMaterial.new()
	var drift := CloudDrift.new(SPEC, [], SEED)

	drift.advance(1.0, WIND)
	drift.show_on(sky)

	assert_int(sky.get_shader_parameter("cloud_count")).is_equal(0)
