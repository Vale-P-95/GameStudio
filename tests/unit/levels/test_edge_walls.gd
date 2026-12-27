extends GdUnitTestSuite


func test_the_four_walls_stand_just_inside_the_edge() -> void:
	var walls: EdgeWalls = auto_free(EdgeWalls.new(200.0, 64))
	assert_int(walls.collision_layer).is_equal(64)
	var inner: Array[float] = []
	for wall: CollisionShape3D in walls.get_children():
		var at := wall.position
		var away := maxf(absf(at.x), absf(at.z))
		inner.append(away - EdgeWalls.THICKNESS / 2.0)
	assert_int(inner.size()).is_equal(4)
	for distance in inner:
		assert_float(distance).is_equal_approx(100.0 - EdgeWalls.INSET, 0.01)
