## Levels of detail of the seaweed on the shore of the harbour.
extends GdUnitTestSuite

const UNTIL: PackedFloat32Array = [8.0, 25.0]


func test_every_distance_has_a_level() -> void:
	for step in 400:
		var distance := step * 0.1
		var drawn := 0
		for level in 3:
			var reach := TideCorner.level_range(level, UNTIL)
			if distance >= reach.x and (reach.y == 0.0 or distance < reach.y):
				drawn += 1
		assert_int(drawn).is_greater(0)


func test_last_level_never_ends() -> void:
	assert_float(TideCorner.level_range(2, UNTIL).y).is_equal(0.0)


func test_each_patch_of_seaweed_measures_from_its_own_middle() -> void:
	var built: Node3D = auto_free(Node3D.new())
	for patch in 2:
		for level in 3:
			var drawn := MeshInstance3D.new()
			drawn.name = "alghe_l%d_%d" % [level, patch]
			var box := BoxMesh.new()
			box.size = Vector3.ONE * (2.0 + 0.1 * level)
			drawn.mesh = box
			built.add_child(drawn)
			drawn.position = Vector3(30.0 * patch + 0.05 * level, 0.0, 0.0)
	TideCorner.join_seaweed(built)
	for patch in 2:
		var middles: Array[Vector3] = []
		for level in 3:
			var drawn := built.get_node("alghe_l%d_%d" % [level, patch]) as MeshInstance3D
			middles.append(drawn.transform * drawn.custom_aabb.get_center())
			assert_float(drawn.custom_aabb.size.x).is_less(4.0)
		assert_vector(middles[0]).is_equal_approx(middles[2], Vector3.ONE * 0.001)
		assert_float(middles[0].x).is_equal_approx(30.0 * patch, 0.2)
