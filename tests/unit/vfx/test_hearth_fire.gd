extends GdUnitTestSuite
## HearthFire: the strength that flames, light and shadows share.


func test_strength_stays_in_range_and_moves() -> void:
	var lowest := INF
	var highest := -INF
	for i in 2000:
		var level := HearthFire.level_at(i * 0.05, 3)
		lowest = minf(lowest, level)
		highest = maxf(highest, level)
	assert_float(lowest).is_greater_equal(0.72)
	assert_float(highest).is_less_equal(1.22)
	assert_float(highest - lowest).is_greater(0.15)


func test_same_seed_and_time_give_the_same_fire() -> void:
	assert_float(HearthFire.level_at(12.5, 4)).is_equal(HearthFire.level_at(12.5, 4))
	assert_vector(HearthFire.sway_at(12.5, 4)).is_equal(HearthFire.sway_at(12.5, 4))
	assert_float(HearthFire.level_at(12.5, 4)).is_not_equal(HearthFire.level_at(12.5, 5))


func test_the_light_moves_only_a_little() -> void:
	for i in 500:
		assert_float(HearthFire.sway_at(i * 0.1, 2).length()).is_less(0.08)


func test_layers_can_be_turned_off() -> void:
	var fire: HearthFire = auto_free(HearthFire.new())
	fire.with_haze = false
	fire.with_smoke = false
	fire.with_sparks = false
	add_child(fire)
	assert_int(fire.get_child_count()).is_equal(1)
	assert_float(fire.level).is_between(0.72, 1.22)


func test_flames_and_chimney_smoke_are_gone_before_they_stop_being_drawn() -> void:
	var camera: Camera3D = auto_free(Camera3D.new())
	add_child(camera)
	camera.make_current()
	var fire: HearthFire = auto_free(HearthFire.new())
	fire.seen_from = 90.0
	add_child(fire)
	fire.set_process(false)
	var smoke: ChimneySmoke = auto_free(ChimneySmoke.new())
	add_child(smoke)
	smoke.set_process(false)
	var was := 1.0
	for step in 200:
		camera.global_position.z = step * 0.7
		fire._process(0.0)
		smoke._process(1.0)
		var shown := fire._flame.scale.x / fire._box.x
		assert_float(was - shown).is_between(-0.0001, 0.12)
		was = shown
		if camera.global_position.z > 89.0:
			assert_float(shown).is_less(0.01)
	assert_float(smoke._shown).is_less(0.02)
	assert_float(smoke._look.get_shader_parameter("density")).is_less(0.02)
	camera.global_position.z = 20.0
	# A fire out of sight looks for the camera only every LOOK_AGAIN seconds.
	fire._process(HearthFire.LOOK_AGAIN)
	smoke._process(1.0)
	assert_float(fire._flame.scale.x / fire._box.x).is_equal_approx(1.0, 0.001)
	assert_float(smoke._look.get_shader_parameter("density")).is_equal(ChimneySmoke.DENSITY)


func test_a_hearth_left_cold_shows_only_its_bed() -> void:
	var fire: HearthFire = auto_free(HearthFire.new())
	fire.lit = false
	fire.with_light = true
	add_child(fire)
	assert_int(fire.get_child_count()).is_equal(1)
	assert_str(String(fire.get_child(0).name)).is_equal("Bed")
	assert_bool(fire.is_processing()).is_false()


func test_beds_share_one_material_and_each_kind_has_its_model() -> void:
	var seen: Array[Mesh] = []
	for kind: HearthFire.Bed in HearthFire.Bed.values():
		var mesh := HearthFire.bed_mesh(kind)
		assert_object(mesh).is_not_null()
		assert_bool(seen.has(mesh)).is_false()
		assert_object(mesh.surface_get_material(0)).is_same(HearthFire._bed_material)
		seen.append(mesh)


func test_a_layout_can_colour_the_light_of_a_fire() -> void:
	var fire: HearthFire = auto_free(HearthFire.new())
	fire.with_light = true
	add_child(fire)
	fire.shine(Color.RED, 3.0, 12.0)
	assert_float(fire._light.omni_range).is_equal(12.0)
	assert_that(fire._light.light_color).is_equal(Color.RED)
