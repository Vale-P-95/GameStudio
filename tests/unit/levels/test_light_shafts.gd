## The painted light shafts must point at the sun that the sky draws, at every hour.
extends GdUnitTestSuite

const FEET: Array[Vector3] = [Vector3.ZERO, Vector3(12.0, 3.0, -7.0)]
const HEIGHT := 38.0
## The day of Cedar Deep: height of its noon sun.
const NOON := 40.0


func _shafts(light_dir: Vector3) -> LightShafts:
	var parent: Node3D = auto_free(Node3D.new())
	add_child(parent)
	return StorybookAtmosphere.build_light_shafts(
		parent, PackedVector3Array(FEET), light_dir, HEIGHT, Color.WHITE
	)


func test_light_shafts_follow_the_sun_through_the_day() -> void:
	var shafts := _shafts(Vector3.DOWN)
	var sun: DirectionalLight3D = auto_free(DirectionalLight3D.new())
	add_child(sun)
	shafts.sun = sun
	for hour: float in [6.5, 8.5, 12.5, 16.0, 18.5]:
		var to_light: Vector3 = DayNightCycle.light_at(hour, NOON)["to_light"]
		sun.basis = Basis.looking_at(-to_light, Vector3.UP)
		shafts._process(0.0)
		for i in FEET.size():
			var shaft := shafts.get_child(i) as Node3D
			assert_float(shaft.basis.y.angle_to(to_light)).is_less(0.001)
			# Still standing on its own ground point.
			var foot := shaft.transform * Vector3(0.0, -HEIGHT * 0.5, 0.0)
			assert_vector(foot).is_equal_approx(FEET[i], Vector3.ONE * 0.001)


func test_light_shafts_follow_the_sun_on_a_turned_parent() -> void:
	var shafts := _shafts(Vector3.DOWN)
	(shafts.get_parent() as Node3D).rotation = Vector3(0.2, 1.3, -0.1)
	var sun: DirectionalLight3D = auto_free(DirectionalLight3D.new())
	add_child(sun)
	var to_light: Vector3 = DayNightCycle.light_at(9.0, NOON)["to_light"]
	sun.basis = Basis.looking_at(-to_light, Vector3.UP)
	shafts.sun = sun
	shafts._process(0.0)
	var shaft := shafts.get_child(0) as Node3D
	assert_float(shaft.global_basis.y.angle_to(to_light)).is_less(0.001)


func test_light_shafts_grow_under_a_low_sun_and_never_lie_flat() -> void:
	assert_float(LightShafts.stretch_of(Vector3.UP)).is_equal_approx(1.0, 0.001)
	assert_float(LightShafts.stretch_of(Vector3(0.95, 0.3, 0.0))).is_equal_approx(
		LightShafts.LONGEST, 0.001
	)
	var axis := LightShafts.axis_of(Vector3(1.0, -0.2, 0.0))
	assert_float(axis.y).is_equal_approx(LightShafts.FLATTEST, 0.001)
