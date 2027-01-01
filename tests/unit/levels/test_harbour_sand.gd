## The ground the prints of the harbour sand can touch: outside it a shader need not look for them.
extends GdUnitTestSuite

const SHORE := "res://assets/art/environments/narrows_riva/riva_porto.glb"


func test_box_holds_every_print_and_its_reach() -> void:
	var prints := PackedVector4Array([Vector4(1.0, 5.0, 0.0, 1.0), Vector4(-2.0, 3.0, 1.0, -1.0)])

	var box := HarbourSand.box_of(prints)

	var reach := HarbourSand.PRINT_REACH
	assert_vector(Vector2(box.x, box.y)).is_equal_approx(
		Vector2(-2.0 - reach, 3.0 - reach), Vector2.ONE * 0.001
	)
	assert_vector(Vector2(box.z, box.w)).is_equal_approx(
		Vector2(1.0 + reach, 5.0 + reach), Vector2.ONE * 0.001
	)


func test_reach_covers_what_the_shader_looks_at() -> void:
	# The shader leaves a print beyond a squared distance of 0.07, and looks 5 mm to each side.
	assert_float(HarbourSand.PRINT_REACH).is_greater(sqrt(0.07) + 0.005)


func test_box_of_no_print_holds_nothing() -> void:
	var box := HarbourSand.box_of(PackedVector4Array())

	assert_bool(box.x > box.z and box.y > box.w).is_true()


func test_the_beach_ends_as_the_bed_goes_on() -> void:
	# The bed has no colours: far from the pools, no gravel. Anything else there draws a line (E-310).
	var shore: Node = auto_free(load(SHORE).instantiate())
	var beach := shore.find_child(HarbourShore.SAND, true, false) as MeshInstance3D
	var drawn := beach.mesh.surface_get_arrays(0)
	var places: PackedVector3Array = drawn[Mesh.ARRAY_VERTEX]
	var colours: PackedColorArray = drawn[Mesh.ARRAY_COLOR]
	var edge := 0
	var wrong := 0
	for i in places.size():
		var at := places[i]
		if at.x > -1.9 and at.x < 59.9 and at.z < 39.9:
			continue
		edge += 1
		if colours[i].r < 0.49 or colours[i].b > 0.01:
			wrong += 1
	assert_int(edge).is_greater(100)
	assert_int(wrong).is_equal(0)
