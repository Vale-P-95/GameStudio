extends GdUnitTestSuite
## The hill whose steep sides are turf (`ground.turf_hill`) with rock only where it is sheerest.

const DRESSING := "res://src/levels/hollow_plains/data/hollow_plains_dressing.json"


func _bank(x: float, _z: float) -> float:
	return clampf(x, 0.0, 8.0) * 1.5


## Pieces of rock on a bank of slope 1.5 when only the ground steeper than `least` is rock.
func _rocks_above(least: float) -> int:
	var layout := StillmereLayout.new()
	layout.data = {"paths": {}, "objects": []}
	var spec: Dictionary = LandDressing.load_rules(DRESSING)["cliffs"].duplicate(true)
	spec["steeper"] = [[-40.0, 40.0, -40.0, 40.0, least]]
	var cliffs: CliffDressing = auto_free(CliffDressing.new())
	cliffs.build(spec, {}, layout, 80.0, _bank)
	return cliffs.placed()


func test_the_grass_of_a_hill_holds_on_steeper_banks_and_only_there() -> void:
	var hill := Vector3(-400.0, -370.0, 80.0)
	assert_vector(MeadowMap.flat_at(-400.0, -300.0, hill)).is_equal(MeadowMap.TURF_FLAT)
	assert_vector(MeadowMap.flat_at(-400.0, -280.0, hill)).is_equal(MeadowMap.FLAT)
	# A land without such a hill keeps the usual slopes, even at its centre.
	assert_vector(MeadowMap.flat_at(0.0, 0.0, Vector3.ZERO)).is_equal(MeadowMap.FLAT)


func test_rock_leaves_the_lesser_banks_to_the_turf() -> void:
	assert_int(_rocks_above(0.0)).is_greater(3)
	assert_int(_rocks_above(3.0)).is_equal(0)


func test_the_castle_hill_has_turf_and_its_rock_starts_higher() -> void:
	var rules := LandDressing.load_rules(DRESSING)
	var hill: Array = rules["ground"]["turf_hill"]
	var area: Array = rules["cliffs"]["steeper"][0]
	assert_float(float(hill[0])).is_between(float(area[0]), float(area[1]))
	assert_float(float(hill[1])).is_between(float(area[2]), float(area[3]))
	assert_float(float(area[4])).is_greater(float(rules["cliffs"]["min_slope"]))
