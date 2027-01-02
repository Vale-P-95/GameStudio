extends GdUnitTestSuite
## An orchard plant picked by hand: what she holds, and how the plant leaves the ground.

const PLANTS := ["orto_herbs_a", "orto_tidewort_a", "orto_limpetwort_a", "orto_holly_b"]


func _plant(model: String) -> GatherPoint:
	var point := GatherPoint.create(&"herbs", 1, 1, GatherPoint.MODELS % model)
	add_child(point)
	return auto_free(point)


func test_the_hand_holds_stems_and_not_the_plant_with_its_soil() -> void:
	for model: String in PLANTS:
		var point := _plant(model)
		assert_object(point.in_hand).override_failure_message(model).is_not_same(point.look)
		assert_bool(point.in_hand.visible).is_false()
		for node in point.in_hand.find_children("*", "MeshInstance3D", true, false):
			var size := (node as MeshInstance3D).mesh.get_aabb().size
			assert_float(size[size.max_axis_index()]).is_between(0.1, 0.45)


func test_a_picked_plant_closes_before_it_is_gone() -> void:
	var point := _plant("orto_holly_b")
	point.set_taken(true)
	assert_bool(point.visible).is_true()
	await await_millis(300)
	assert_bool(point.visible).is_false()
	point.set_taken(false)
	assert_bool(point.visible).is_true()
	assert_vector(point.look.scale).is_equal_approx(Vector3.ONE, Vector3.ONE * 0.001)
