## The walls as they are drawn, that only the camera meets (CameraWalls).
extends GdUnitTestSuite


func _piece() -> Node3D:
	var model := auto_free(Node3D.new()) as Node3D
	var holder := Node3D.new()
	holder.position = Vector3(0.0, 2.0, 0.0)
	model.add_child(holder)
	for part: String in ["WallBack", "Base"]:
		var view := MeshInstance3D.new()
		view.name = part
		view.mesh = BoxMesh.new()
		view.position = Vector3(1.0, 0.0, 0.0) if part == "Base" else Vector3.ZERO
		holder.add_child(view)
	return model


func test_only_the_camera_meets_them() -> void:
	var body: StaticBody3D = auto_free(CameraWalls.new().body_of(_piece()))
	assert_int(body.collision_layer).is_equal(CameraArm.DRAWN_LAYER)
	assert_int(body.collision_mask).is_equal(0)
	assert_int(body.get_child_count()).is_equal(2)
	assert_vector((body.get_child(0) as Node3D).position).is_equal(Vector3(0.0, 2.0, 0.0))


func test_the_filter_leaves_the_furniture_out() -> void:
	var walls := func(part: String) -> bool: return part.begins_with("Wall")
	var body: StaticBody3D = auto_free(CameraWalls.new().body_of(_piece(), walls))
	assert_int(body.get_child_count()).is_equal(1)


func test_a_grate_is_one_box_around_all_its_bars() -> void:
	var body: StaticBody3D = auto_free(CameraWalls.new().box_of(_piece()))
	assert_int(body.get_child_count()).is_equal(1)
	var only := body.get_child(0) as CollisionShape3D
	assert_vector((only.shape as BoxShape3D).size).is_equal_approx(
		Vector3(2.0, 1.0, 1.0), Vector3.ONE * 0.001
	)
	assert_vector(only.position).is_equal_approx(Vector3(0.5, 2.0, 0.0), Vector3.ONE * 0.001)


func test_what_may_stand_before_the_lens_dissolves_and_the_walls_do_not() -> void:
	var model := _piece()
	InteriorRoom.dress(model)
	var wall := model.find_child("WallBack", true, false) as MeshInstance3D
	var base := model.find_child("Base", true, false) as MeshInstance3D
	var plain := wall.get_surface_override_material(0) as ShaderMaterial
	var near := base.get_surface_override_material(0) as ShaderMaterial
	assert_str(plain.shader.resource_path).ends_with("interior_kit.gdshader")
	assert_str(near.shader.resource_path).ends_with("interior_kit_near.gdshader")
	assert_str((near.next_pass as ShaderMaterial).shader.resource_path).ends_with(
		"interior_ink_near.gdshader"
	)
	# The two are the same surface: only the shader differs.
	for uniform: Dictionary in plain.shader.get_shader_uniform_list():
		var named := StringName(uniform["name"])
		assert_that(near.get_shader_parameter(named)).is_equal(plain.get_shader_parameter(named))
