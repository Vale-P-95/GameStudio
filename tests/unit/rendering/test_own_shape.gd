extends GdUnitTestSuite
## Trees that share a model still stand each with its own figure: every part of a tree must get
## the same numbers, or the shadow and the far blocks would leave the crown.


func test_every_tree_of_the_woods_has_a_figure_of_its_own() -> void:
	for model: String in ["tree_cedar_column_a", "tree_oak_a", "tree_thorn_a", "tree_pine_frost_a"]:
		var shape := TreeLibrary.own_shape_of(model)
		assert_float(shape.w).override_failure_message("%s has no height" % model).is_greater(2.0)
		assert_float(shape.y).is_greater(0.0)


func test_climbers_and_logs_keep_their_shape() -> void:
	for model: String in ["tree_ivy_wall_a", "tree_cedar_log_a", "tree_cedar_root_arch_a"]:
		assert_vector(TreeLibrary.own_shape_of(model)).is_equal(Vector4.ZERO)


func test_the_bole_of_a_giant_that_carries_houses_does_not_move() -> void:
	assert_float(TreeLibrary.own_shape_of("tree_cedar_giant_a").w).is_less(-20.0)


func test_a_tree_and_its_shadow_share_the_figure() -> void:
	var spec := {"model": "tree_oak_a", "atlas": "oak"}
	var tree: MeshInstance3D = auto_free(TreeLibrary.build(spec, Transform3D.IDENTITY))
	var shape: Variant = tree.get_instance_shader_parameter("own_shape")
	assert_vector(shape as Vector4).is_equal(TreeLibrary.own_shape_of("tree_oak_a"))
	var shadow := tree.get_node("Shadow") as GeometryInstance3D
	assert_vector(shadow.get_instance_shader_parameter("own_shape") as Vector4).is_equal(
		shape as Vector4
	)
	assert_float(tree.extra_cull_margin).is_greater(0.0)


func test_a_tree_may_stay_as_it_was_built() -> void:
	var spec := {"model": "tree_oak_a", "atlas": "oak", "own_shape": false}
	var tree: MeshInstance3D = auto_free(TreeLibrary.build(spec, Transform3D.IDENTITY))
	assert_that(tree.get_instance_shader_parameter("own_shape")).is_null()


func test_bark_and_leaves_move_by_the_same_rule() -> void:
	for shader: String in ["storybook_bark", "storybook_leaves", "crown_leaves"]:
		var code := FileAccess.get_file_as_string("res://assets/art/shaders/%s.gdshader" % shader)
		assert_str(code).contains("own_figure(VERTEX, MODEL_MATRIX)")


func test_the_foot_of_a_tree_follows_the_slope() -> void:
	var hill := func(x: float, _z: float) -> float: return x * 0.3
	var at := Transform3D(Basis(Vector3.UP, 1.1).scaled(Vector3.ONE * 1.4), Vector3(10, 3, 4))
	var set_down := TreeLibrary.rooted(at, "tree_oak_a", hill)
	# A point of the root plate lands on the hill, and the trunk still points up.
	var tip := set_down * Vector3(2.0, 0.0, 1.0)
	assert_float(tip.y - set_down.origin.y).is_equal_approx((tip.x - 10.0) * 0.3, 0.01)
	assert_vector(set_down.basis.y).is_equal_approx(at.basis.y, Vector3.ONE * 0.001)


func test_a_tree_on_the_edge_of_the_land_stays_as_it_is() -> void:
	var nothing := func(_x: float, _z: float) -> float: return NAN
	var at := Transform3D(Basis.IDENTITY, Vector3(1, 2, 3))
	assert_that(TreeLibrary.rooted(at, "tree_oak_a", nothing)).is_equal(at)
