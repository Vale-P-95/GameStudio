extends GdUnitTestSuite


func test_a_leaf_that_sways_lets_its_copy_go() -> void:
	var swaying := _painted("shader_type spatial; void vertex() { VERTEX.x += sin(TIME); }")
	var leaf := _model(swaying)
	assert_array(ShadowTwins.new().release(_shown([leaf]))).contains_exactly([leaf])
	assert_object(leaf.shadow_mesh).is_null()


func test_a_plain_model_keeps_its_copy() -> void:
	var stone := _model(StandardMaterial3D.new())
	var bare := _model(null)
	assert_array(ShadowTwins.new().release(_shown([stone, bare]))).is_empty()
	assert_object(stone.shadow_mesh).is_not_null()
	assert_object(bare.shadow_mesh).is_not_null()


func test_one_user_that_reads_the_copy_is_enough_to_keep_it() -> void:
	var cloth := StandardMaterial3D.new()
	cloth.cull_mode = BaseMaterial3D.CULL_DISABLED
	var shared := _model(cloth)
	var root := _shown([shared, shared])
	(root.get_child(1) as MeshInstance3D).material_override = StandardMaterial3D.new()
	assert_array(ShadowTwins.new().release(root)).is_empty()
	assert_object(shared.shadow_mesh).is_not_null()


func test_the_engine_rule_is_read_from_the_paint() -> void:
	var twins := ShadowTwins.new()
	var head := "shader_type spatial; "
	for cutting: String in [
		"void fragment() { discard; }",
		"void fragment() { ALPHA_SCISSOR_THRESHOLD = 0.5; }",
		"render_mode cull_disabled, specular_disabled; void fragment() {}",
		"render_mode world_vertex_coords; void fragment() {}",
	]:
		(
			assert_bool(twins.reads_twin(_painted(head + cutting)))
			. override_failure_message(cutting)
			. is_false()
		)
	for plain: String in [
		"void fragment() { ALBEDO = VERTEX; }",
		"void vertex() { if (VERTEX.y == 0.0) { COLOR.r = 1.0; } }",
		"\n// VERTEX = vec3(0.0);\nvoid fragment() {}",
	]:
		(
			assert_bool(twins.reads_twin(_painted(head + plain)))
			. override_failure_message(plain)
			. is_true()
		)


func test_the_shore_paints_are_followed_into_their_includes() -> void:
	var twins := ShadowTwins.new()
	var leaves := load("res://assets/art/environments/narrows_riva/foglie_porto.gdshader") as Shader
	var material := ShaderMaterial.new()
	material.shader = leaves
	assert_bool(twins.reads_twin(material)).is_false()


func _painted(code: String) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = Shader.new()
	material.shader.code = code
	return material


func _model(material: Material) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, BoxMesh.new().get_mesh_arrays())
	mesh.surface_set_material(0, material)
	mesh.shadow_mesh = ArrayMesh.new()
	return mesh


func _shown(models: Array[ArrayMesh]) -> Node3D:
	var root: Node3D = auto_free(Node3D.new())
	for model: ArrayMesh in models:
		var shown := MeshInstance3D.new()
		shown.mesh = model
		root.add_child(shown)
	return root
