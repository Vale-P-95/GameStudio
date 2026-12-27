extends GdUnitTestSuite

const KEYS := [
	{"hour": 0.0, "energy": 0.2, "sky_top": "#000000"},
	{"hour": 12.0, "energy": 1.4, "sky_top": "#FFFFFF"},
]


func test_sample_blends_between_keys_and_wraps_midnight() -> void:
	assert_float(DayNightCycle.sample(KEYS, 6.0)["energy"]).is_equal_approx(0.8, 0.001)
	assert_float(DayNightCycle.sample(KEYS, 18.0)["energy"]).is_equal_approx(0.8, 0.001)
	var noon: Color = DayNightCycle.sample(KEYS, 12.0)["sky_top"]
	assert_bool(noon.is_equal_approx(Color.WHITE)).is_true()


func test_sun_rises_in_the_east_and_sets_in_the_west() -> void:
	var morning: Vector3 = DayNightCycle.light_at(7.0, 60.0)["to_light"]
	var noon: Vector3 = DayNightCycle.light_at(12.0, 60.0)["to_light"]
	var evening: Vector3 = DayNightCycle.light_at(17.0, 60.0)["to_light"]
	assert_bool(morning.x > 0.5).is_true()
	assert_bool(evening.x < -0.5).is_true()
	assert_bool(noon.y > morning.y and noon.y > evening.y).is_true()


func test_light_fades_out_at_the_horizon_and_never_dips_below_it() -> void:
	for hour in [0.0, 5.99, 6.0, 12.0, 18.0, 23.0]:
		var light := DayNightCycle.light_at(hour, 60.0)
		assert_bool((light["to_light"] as Vector3).y > 0.05).is_true()
	assert_float(DayNightCycle.light_at(6.0, 60.0)["fade"]).is_equal_approx(0.0, 0.001)
	assert_float(DayNightCycle.light_at(12.0, 60.0)["fade"]).is_equal_approx(1.0, 0.001)


func test_night_amount_is_one_at_midnight_and_zero_at_noon() -> void:
	assert_float(DayNightCycle.night_amount(0.0)).is_equal_approx(1.0, 0.001)
	assert_float(DayNightCycle.night_amount(12.0)).is_equal_approx(0.0, 0.001)
	assert_float(DayNightCycle.night_amount(23.0)).is_equal_approx(1.0, 0.001)


func test_every_land_has_an_hour_for_each_day_preset() -> void:
	for path in [
		"res://src/levels/stillmere/data/stillmere_light_presets.json",
		"res://src/levels/cedar_deep/data/cedar_deep_light_presets.json",
	]:
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
		for name: String in data["day_cycle"]["preset_hours"]:
			assert_bool(data["presets"].has(name)).is_true()
		var keys := DayNightCycle.build_keys(data["presets"], data["day_cycle"])
		for key: Dictionary in keys:
			for field in ["light_color", "energy", "ambient_color", "fog_color", "fog_density"]:
				(
					assert_bool(key.has(field))
					. override_failure_message("%s: %s" % [path, field])
					. is_true()
				)


## A colour that only some hours have is dropped at the next hour without it: the sky jumps.
func test_no_land_drops_a_colour_from_one_hour_to_the_next() -> void:
	for land in DirAccess.get_directories_at("res://src/levels"):
		var path := "res://src/levels/%s/data/%s_light_presets.json" % [land, land]
		if not FileAccess.file_exists(path):
			continue
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
		var keys := DayNightCycle.build_keys(data["presets"], data["day_cycle"])
		var named := {}
		for key: Dictionary in keys:
			named.merge(key)
		for key: Dictionary in keys:
			for field: String in named:
				(
					assert_bool(key.has(field))
					. override_failure_message("%s, %s: %s" % [land, key["hour"], field])
					. is_true()
				)


func test_wind_strength_breathes_around_the_mean() -> void:
	var low := 10.0
	var high := 0.0
	for i in 200:
		var s := WindField.strength_at(i * 0.2, 1.0, 0.35, 17.0)
		low = minf(low, s)
		high = maxf(high, s)
	assert_bool(low > 0.6 and low < 0.9).is_true()
	assert_bool(high > 1.1 and high < 1.4).is_true()


func test_only_plants_sway() -> void:
	assert_float(WindVegetation.amplitude_for("reeds_green")).is_greater(0.0)
	assert_float(WindVegetation.amplitude_for("woods_trees")).is_greater(0.0)
	assert_float(WindVegetation.amplitude_for("rocks")).is_equal(0.0)
	assert_float(WindVegetation.amplitude_for("cut_stumps")).is_equal(0.0)


func test_waves_scale_with_the_wind_and_stay_small() -> void:
	var calm := WaterWaves.height(Vector2(3, 4), 2.0, Vector2.RIGHT, 0.0)
	assert_float(calm).is_equal(0.0)
	for i in 50:
		var h := WaterWaves.height(Vector2(i, i * 2), i * 0.3, Vector2.RIGHT, 1.0)
		assert_bool(absf(h) <= 0.1001).is_true()


func test_buoyancy_lifts_more_the_deeper_a_point_is() -> void:
	assert_float(Buoyancy.submerged(-1.0, 0.5)).is_equal(0.0)
	assert_float(Buoyancy.submerged(0.0, 0.5)).is_equal(0.5)
	assert_float(Buoyancy.submerged(1.0, 0.5)).is_equal(1.0)
	assert_float(Buoyancy.lift(1.0, 0.5, 10.0)).is_equal(5000.0)


func test_water_grid_is_dense_near_the_centre() -> void:
	var mesh := WaterMotion.graded_grid(100.0, 10)
	var verts: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	assert_int(verts.size()).is_equal(121)
	assert_bool(absf(verts[5].x) < 1.0).is_true()
	assert_float(verts[0].x).is_equal_approx(-100.0, 0.01)


func test_cell_nodes_use_the_rule_id_and_wind_materials_are_left_alone() -> void:
	var dressing: Node3D = auto_free(Node3D.new())
	var cell := MultiMeshInstance3D.new()
	cell.name = "a_1_2"
	cell.set_meta("rule_id", "marsh_grass")
	cell.multimesh = MultiMesh.new()
	cell.multimesh.mesh = BoxMesh.new()
	dressing.add_child(cell)
	var windy := MultiMeshInstance3D.new()
	windy.name = "reeds_green"
	windy.multimesh = cell.multimesh.duplicate()
	var own := ShaderMaterial.new()
	windy.material_override = own
	dressing.add_child(windy)
	assert_int(WindVegetation.apply(dressing)).is_equal(1)
	assert_bool(windy.material_override == own).is_true()


func test_light_shafts_are_strong_only_with_a_high_sun() -> void:
	assert_float(DayNightCycle.shaft_strength(12.0)).is_equal_approx(1.0, 0.001)
	assert_float(DayNightCycle.shaft_strength(19.0)).is_equal_approx(0.0, 0.001)
	assert_float(DayNightCycle.shaft_strength(0.0)).is_equal_approx(0.0, 0.001)
