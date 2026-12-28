extends GdUnitTestSuite
## The clothes of Wren are seen in full and throw the shadow of their simplest version.

const LAYER := 1 << 12


func _ball(rings: int) -> MeshInstance3D:
	var shape := SphereMesh.new()
	shape.radial_segments = rings
	shape.rings = rings
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, shape.get_mesh_arrays())
	var drawn: MeshInstance3D = auto_free(MeshInstance3D.new())
	drawn.mesh = mesh
	add_child(drawn)
	return drawn


func test_a_heavy_mesh_leaves_its_shadow_to_a_twin() -> void:
	var drawn := _ball(64)
	var twin := PlainShadow.give(drawn, LAYER)
	assert_object(twin).is_not_same(drawn)
	assert_int(drawn.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	assert_int(twin.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
	assert_object(twin.mesh).is_same(drawn.mesh)
	assert_int(twin.layers & LAYER).is_equal(LAYER)


func test_giving_it_twice_leaves_one_twin() -> void:
	var drawn := _ball(64)
	var first := PlainShadow.give(drawn, LAYER)
	assert_object(PlainShadow.give(drawn, LAYER)).is_same(first)
	assert_int(drawn.get_child_count()).is_equal(1)


func test_a_light_mesh_throws_its_own_shadow() -> void:
	var drawn := _ball(8)
	assert_object(PlainShadow.give(drawn, LAYER)).is_same(drawn)
	assert_int(drawn.layers & LAYER).is_equal(LAYER)
	assert_int(drawn.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_ON)


func test_what_throws_no_shadow_still_throws_none() -> void:
	var drawn := _ball(64)
	drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	assert_object(PlainShadow.give(drawn)).is_null()
	assert_int(drawn.get_child_count()).is_equal(0)


func test_a_dressed_body_moves_its_twin_with_the_same_bones() -> void:
	var bones: Skeleton3D = auto_free(Skeleton3D.new())
	add_child(bones)
	var drawn := _ball(64)
	drawn.reparent(bones)
	drawn.skeleton = NodePath("..")
	var twin := PlainShadow.give(drawn)
	assert_object(twin.get_node(twin.skeleton)).is_same(bones)


func test_a_body_made_for_the_shadow_stays_unseen() -> void:
	var drawn := _ball(64)
	drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	assert_object(PlainShadow.give(drawn, LAYER)).is_same(drawn)
	assert_int(drawn.layers & LAYER).is_equal(LAYER)
	assert_int(drawn.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
	assert_int(drawn.get_child_count()).is_equal(0)
