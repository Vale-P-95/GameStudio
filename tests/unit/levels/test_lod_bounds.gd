extends GdUnitTestSuite
## The levels of detail of an object share one centre, so there is no distance without any.


func _level(parent: Node3D, offset: float) -> MeshInstance3D:
	var mesh := BoxMesh.new()
	var part := MeshInstance3D.new()
	part.mesh = mesh
	part.position = Vector3(offset, 0.0, 0.0)
	parent.add_child(part)
	return part


func _centre(part: MeshInstance3D) -> Vector3:
	return part.transform * part.custom_aabb.get_center()


func test_levels_measure_from_the_same_point() -> void:
	var root: Node3D = auto_free(Node3D.new())
	var near := _level(root, 0.0)
	var far := _level(root, 0.2)
	far.scale = Vector3(1.0, 2.0, 1.0)

	LodBounds.share(root, [near, far])

	assert_vector(_centre(near)).is_equal_approx(_centre(far), Vector3.ONE * 0.001)


func test_shared_box_holds_every_level() -> void:
	var root: Node3D = auto_free(Node3D.new())
	var near := _level(root, -3.0)
	var far := _level(root, 3.0)

	LodBounds.share(root, [near, far], 0.5)

	assert_float(near.custom_aabb.size.x).is_equal_approx(8.0, 0.001)
