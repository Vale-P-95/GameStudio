extends GdUnitTestSuite


func _field() -> WaterRippleField:
	var field: WaterRippleField = auto_free(WaterRippleField.new())
	field.surface = func(_at: Vector3) -> float: return 1.0
	return field


func test_a_ring_is_gone_after_two_seconds() -> void:
	var field := _field()
	field.add(Vector3(1.0, 0.0, 2.0))
	field.advance(1.9)
	assert_int(field.rings().size()).is_equal(1)
	field.advance(0.2)
	assert_int(field.rings().size()).is_equal(0)


func test_the_oldest_ring_gives_way() -> void:
	var field := _field()
	for i in WaterRippleField.MAX_RIPPLES + 2:
		field.add(Vector3(i, 0.0, 0.0))
	assert_int(field.rings().size()).is_equal(WaterRippleField.MAX_RIPPLES)
	assert_float(field.rings()[0].x).is_equal(2.0)


func test_a_wading_creature_leaves_rings_as_it_walks() -> void:
	var field := _field()
	for i in 6:
		field.track(1, Vector3(i * 0.5, 0.5, 0.0))
	assert_int(field.rings().size()).is_equal(2)


func test_dry_feet_leave_no_rings() -> void:
	var field := _field()
	for i in 6:
		field.track(1, Vector3(i * 0.5, 1.5, 0.0))
	assert_int(field.rings().size()).is_equal(0)


func test_the_water_material_hears_of_the_rings_and_of_their_end() -> void:
	var field := _field()
	field.material = ShaderMaterial.new()
	field.material.shader = preload("res://assets/art/shaders/storybook_water.gdshader")
	field.add(Vector3.ZERO)
	field.advance(0.1)
	assert_int(field.material.get_shader_parameter("ripple_count")).is_equal(1)
	field.advance(5.0)
	assert_int(field.material.get_shader_parameter("ripple_count")).is_equal(0)
