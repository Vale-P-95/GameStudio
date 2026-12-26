## The brook of the hill hamlet (Brook): it follows the ground and never climbs.
extends GdUnitTestSuite

const COURSE := [[0, 0], [4, 10], [0, 20], [2, 30]]


## A slope with a wall of 2 m at z = 12 and a bump at z = 20.
func _terraces(_x: float, z: float) -> float:
	var ground := -z * 0.05 if z < 12.0 else -z * 0.05 - 2.0
	return ground + (0.6 if absf(z - 20.0) < 1.0 else 0.0)


func _built() -> Brook:
	var brook: Brook = auto_free(Brook.new())
	brook.setup(COURSE, 1.0, _terraces)
	return brook


func test_the_water_never_climbs() -> void:
	var arrays := _built().mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	assert_int(points.size()).is_greater(100)
	# UV.y is the distance from the spring: one level for each cross section, never higher.
	var levels: Dictionary[float, float] = {}
	for i in points.size():
		levels[uvs[i].y] = points[i].y
	var course := levels.keys()
	course.sort()
	for i in range(1, course.size()):
		assert_float(levels[course[i]]).is_less_equal(levels[course[i - 1]] + 0.001)


func test_only_the_drop_is_a_waterfall() -> void:
	var arrays := _built().mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	for i in points.size():
		if absf(points[i].z - 12.0) > 1.5:
			assert_float(colors[i].r).is_less(0.5)
	var falls := 0
	for color in colors:
		falls += 1 if color.r > 0.9 else 0
	assert_int(falls).is_greater(0)


func test_nothing_grows_or_lies_in_the_bed_of_a_brook() -> void:
	var brook: Brook = auto_free(Brook.new())
	brook.setup([[0.0, 0.0], [20.0, 0.0]], 4.0, func(_x: float, _z: float) -> float: return 0.0)
	var ground := LandGround.new()
	ground.run_water(brook)
	assert_bool(ground.is_under_water(10.0, 1.2)).is_true()
	assert_float(ground.bareness(10.0, 1.2)).is_equal(1.0)
	assert_bool(ground.is_under_water(10.0, 3.0)).is_false()
	assert_float(ground.bareness(10.0, 3.0)).is_equal(0.0)


func test_nothing_grows_in_a_basin_but_grass_reaches_its_rim() -> void:
	var ground := LandGround.new()
	ground.fill_basin(Rect2(-20.0, 5.0, 10.0, 8.0))
	assert_float(ground.bareness(-15.0, 9.0)).is_equal(1.0)
	assert_float(ground.bareness(-9.0, 9.0)).is_equal(0.0)
	assert_bool(ground.is_under_water(-15.0, 14.0)).is_false()
