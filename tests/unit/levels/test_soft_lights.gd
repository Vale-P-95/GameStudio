extends GdUnitTestSuite
## Lights, gleams and small folk that the hour or the distance brings and takes away: they come
## and go a little at each frame (docs/tech/pop-in.md).

const STEP := 1.0 / 60.0
const DAY := 12.0
const NIGHT := 22.0


func _flat(_x: float, _z: float) -> float:
	return 0.0


func _market() -> LittleFolkMarket:
	var market: LittleFolkMarket = auto_free(LittleFolkMarket.create(_flat))
	add_child(market)
	market.set_process(false)
	return market


func test_the_market_lights_up_and_its_fairies_grow_without_a_jump() -> void:
	var market := _market()
	market.advance(STEP, 5.0, DAY)
	assert_bool(market._lamps[0].visible).is_false()
	assert_bool(market.fairies[0].visible).is_false()
	for hour: float in [NIGHT, DAY]:
		for i in ceili(LittleFolkMarket.LIGHTING / STEP) + 1:
			var energy := market._lamps[0].light_energy
			var shown := market.fairies[0].shown
			market.advance(STEP, 5.0, hour)
			assert_float(absf(market._lamps[0].light_energy - energy)).is_less(0.03)
			assert_float(absf(market.fairies[0].shown - shown)).is_less(0.03)
		var open := hour == NIGHT
		assert_bool(market._lamps[0].visible).is_equal(open)
		assert_bool(market.fairies[0].visible).is_equal(open)


func test_a_market_found_at_night_is_already_lit() -> void:
	var market := _market()
	market.advance(STEP, 5.0, NIGHT)
	assert_float(market._lamps[0].light_energy).is_equal_approx(LittleFolkMarket.LAMP_ENERGY, 0.001)
	assert_float(market.fairies[0].shown).is_equal(1.0)


func test_a_fairy_shrinks_with_the_distance_and_keeps_its_size_in_flight() -> void:
	assert_float(FairyRing.shown_from(60.0, 60.0, 75.0)).is_equal(1.0)
	assert_float(FairyRing.shown_from(67.5, 60.0, 75.0)).is_equal_approx(0.5, 0.001)
	assert_float(FairyRing.shown_from(75.0, 60.0, 75.0)).is_equal(0.0)
	var fairy := _market().fairies[0]
	fairy.shown = 0.4
	assert_float(fairy.basis.get_scale().x).is_equal_approx(0.4, 0.001)
	fairy.fly(STEP)
	assert_float(fairy.basis.get_scale().x).is_equal_approx(0.4, 0.001)
	fairy.shown = 0.0
	assert_bool(fairy.visible).is_false()


func test_the_false_lights_and_the_true_way_come_and_go_softly() -> void:
	var marsh: MarshLights = auto_free(MarshLights.create(_flat))
	add_child(marsh)
	marsh.set_process(false)
	marsh.advance(STEP, null, DAY)
	assert_bool(marsh.lights[0].visible).is_false()
	assert_bool(marsh.way.visible).is_false()
	marsh.advance(STEP, null, NIGHT)
	marsh.advance(STEP, null, NIGHT)
	assert_float(marsh._glow.light_energy).is_between(0.001, 0.05)
	_run(marsh, MarshLights.LIGHTING)
	assert_float(marsh._glow.light_energy).is_equal_approx(MarshLights.GLOW_ENERGY, 0.001)
	assert_float(marsh.lights[1].scale.x).is_equal_approx(0.85, 0.001)
	marsh._show(MarshLights.State.REVEALED)
	assert_bool(marsh.lights[0].visible).is_true()
	marsh.advance(STEP, null, NIGHT)
	assert_float(marsh.way._pieces[0].scale.x).is_less(0.05)
	assert_bool(marsh.way._pieces[-1].visible).is_false()
	_run(marsh, MarshLights.WAY_TIME)
	assert_bool(marsh.lights[0].visible).is_false()
	assert_float(marsh.way._pieces[-1].scale.x).is_equal(1.0)


func _run(marsh: MarshLights, seconds: float) -> void:
	for i in ceili(seconds / STEP) + 1:
		marsh.advance(STEP, null, NIGHT)


func test_the_halos_of_the_lamps_outlive_their_own_fade() -> void:
	var code: String = (load(LampGlow.SHADER) as Shader).code
	var line := RegEx.create_from_string("halo_fade = vec2\\([\\d.]+, ([\\d.]+)\\)").search(code)
	var gone := line.get_string(1).to_float()
	assert_float(gone).is_greater(0.0)
	for seen: float in [LanternPost.GLOW_SEEN, CommonTable.GLOW_SEEN]:
		assert_float(seen * DrawDistance.FARTHER).is_greater(gone)


func test_distant_specks_of_plain_paint_fade_by_themselves() -> void:
	var motes: CPUParticles3D = auto_free(CollectibleSpot.make_motes())
	assert_int(motes.visibility_range_fade_mode).is_equal(
		GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	)
	assert_float(motes.visibility_range_end_margin).is_greater(0.0)


func test_the_flame_burns_in_the_lantern_that_hangs_from_the_arm() -> void:
	var glass := LampGlow.glass_offset("marsh_lamp_post", 0.0)
	assert_vector(glass).is_equal_approx(LanternPost.FLAME, Vector3.ONE * 0.02)
	var turned := LampGlow.glass_offset("marsh_lamp_post", 90.0)
	assert_vector(turned).is_equal_approx(Vector3(glass.z, glass.y, 0.0), Vector3.ONE * 0.001)
	var on_top := LampGlow.glass_offset("forest_lantern_post", 90.0)
	assert_float(Vector2(on_top.x, on_top.z).length()).is_equal_approx(0.0, 0.001)
