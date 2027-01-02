extends GdUnitTestSuite
## The hung fish fades only when it stands between the lens and Wren.

const RACK := AABB(Vector3(-2.0, 0.0, -0.1), Vector3(4.0, 2.0, 0.2))


func test_it_fades_only_between_the_lens_and_her() -> void:
	var racks: Array[AABB] = [RACK]
	var lens := Vector3(0.0, 1.8, 2.5)
	assert_bool(LensVeil.hides(racks, lens, Vector3(0.0, 0.0, -1.0))).is_true()
	assert_bool(LensVeil.hides(racks, lens, Vector3(0.0, 0.0, 1.0))).is_false()
	assert_bool(LensVeil.hides(racks, Vector3(5.0, 1.8, 2.5), Vector3(5.0, 0.0, -1.0))).is_false()


func test_the_fish_carries_its_veil_and_gets_it_back() -> void:
	var fish := load(LensVeil.FISH) as ShaderMaterial
	assert_object(fish.next_pass).is_not_null()
	var veil := LensVeil.new()
	add_child(veil)
	veil.setup(null, veil)
	assert_object(fish.next_pass).override_failure_message("drawn at rest").is_null()
	remove_child(veil)
	veil.free()
	assert_object(fish.next_pass).is_not_null()
