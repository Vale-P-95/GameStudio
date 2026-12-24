## The ground that feels who walks on it: how the grass shader is written again and what the
## compute shader is given.
extends GdUnitTestSuite


func test_the_grass_shader_still_has_the_lines_the_field_needs() -> void:
	var code := GrassRing.SHADER.code
	var touched := TouchField.with_touch(code)
	assert_bool(touched != code).is_true()
	assert_int(touched.count("uniform sampler2D touch_map")).is_equal(1)
	assert_int(touched.count("textureLod(touch_map")).is_equal(1)


func test_the_rewritten_grass_shader_compiles_with_its_new_inputs() -> void:
	var shader := Shader.new()
	shader.code = TouchField.with_touch(GrassRing.SHADER.code)
	var names := shader.get_shader_uniform_list().map(
		func(entry: Dictionary) -> String: return entry["name"]
	)
	assert_array(names).contains(["touch_map", "touch_window", "sway"])


func test_a_shader_without_those_lines_is_left_alone() -> void:
	assert_str(TouchField.with_touch("shader_type spatial;")).is_equal("shader_type spatial;")


func test_dressing_a_material_keeps_its_colours() -> void:
	var paint := GrassRing.make_material({"sway": 0.3, "colours": {"tip": "ff0000"}}, {})
	var field: TouchField = auto_free(TouchField.new())
	assert_bool(field.dress(paint)).is_true()
	assert_float(paint.get_shader_parameter("sway")).is_equal_approx(0.3, 0.0001)
	assert_that(paint.get_shader_parameter("tip_color")).is_equal(Color.RED)


func test_the_buffer_has_always_the_same_length() -> void:
	var one := PackedFloat32Array([1, 2, 3, 4, 5, 6, 0, 0])
	var full := TouchField.packed([one], [])
	assert_int(full.size()).is_equal(TouchField.packed([], []).size())
	assert_int(full.size()).is_equal((TouchField.MOST_BODIES + TouchField.MOST_GUSTS) * 32)
	assert_float(full.decode_float(16)).is_equal(5.0)


func test_every_blade_knows_where_its_foot_is() -> void:
	var arrays := GrassMeshes.patch("meadow").surface_get_arrays(0)
	var feet: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	assert_int(feet.size()).is_equal(points.size())
	for i in points.size():
		if points[i].y == 0.0:
			assert_float(feet[i].distance_to(Vector2(points[i].x, points[i].z))).is_less(0.05)
