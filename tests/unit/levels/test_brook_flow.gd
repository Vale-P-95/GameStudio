extends GdUnitTestSuite


func _brook(look: Dictionary) -> Brook:
	var brook: Brook = auto_free(Brook.new())
	var course := [[0.0, 0.0], [6.0, 2.0], [12.0, 0.0]]
	brook.setup(course, 2.0, func(_x: float, _z: float) -> float: return 0.0, look)
	return brook


func test_a_river_with_a_flow_map_runs_on_the_lake_shader() -> void:
	var brook := _brook({"flow": "hill_brook", "mirror": 0.25})
	var material := brook.material_override as ShaderMaterial
	assert_str(material.shader.resource_path).ends_with("storybook_water_plain.gdshader")
	assert_float(material.get_shader_parameter("flow_length")).is_greater(12.0)
	assert_float(material.get_shader_parameter("reflection_strength")).is_equal(0.0)
	assert_object(material.get_shader_parameter("flow_map")).is_not_null()


func test_only_a_bright_mirror_pays_for_a_copy_of_the_screen() -> void:
	var bright := _brook({"flow": "hill_brook", "mirror": 0.8}).material_override as ShaderMaterial
	assert_str(bright.shader.resource_path).ends_with("storybook_water.gdshader")
	assert_float(bright.get_shader_parameter("reflection_strength")).is_equal_approx(0.8, 0.001)
	assert_str(StorybookAtmosphere.WATER_PLAIN.code).not_contains("WATER_MIRROR\n")


func test_the_ribbon_has_tangents_for_the_ripples() -> void:
	var brook := _brook({})
	var arrays := brook.mesh.surface_get_arrays(0)
	assert_bool(arrays[Mesh.ARRAY_TANGENT] != null).is_true()
