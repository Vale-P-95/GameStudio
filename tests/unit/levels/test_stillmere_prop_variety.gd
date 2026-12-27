extends GdUnitTestSuite

const AT := Vector3(-168.0, 1.07, 68.3)


func test_a_loose_prop_takes_its_size_and_turn_from_its_place() -> void:
	var size := PropVariety.size_at("marsh_fish_traps", AT)
	assert_vector(PropVariety.size_at("marsh_fish_traps", AT)).is_equal(size)
	assert_vector(PropVariety.size_at("marsh_fish_traps", AT + Vector3(7, 0, 3))).is_not_equal(size)
	assert_float(size.x).is_between(0.84, 1.16)
	assert_float(size.y).is_between(0.83, 1.17)


func test_built_pieces_and_walls_keep_their_measures() -> void:
	for piece: String in ["marsh_house_two", "marsh_pier_4", "marsh_retain_250"]:
		assert_vector(PropVariety.size_at(piece, AT)).is_equal(Vector3.ONE)
		assert_vector(PropVariety.turn_at(piece, AT)).is_equal(Vector3.ZERO)


func test_boats_do_not_lean() -> void:
	var turn := PropVariety.turn_at("marsh_reed_boat", AT)
	assert_float(turn.x).is_equal(0.0)
	assert_float(turn.z).is_equal(0.0)


func test_every_new_boat_stays_level() -> void:
	for piece: String in PropVariety.LOOSE:
		if not "_boat" in piece:
			continue
		var turn := PropVariety.turn_at(piece, AT)
		assert_vector(Vector2(turn.x, turn.z)).is_equal(Vector2.ZERO)


func test_the_house_with_a_flue_smokes_at_its_mouth() -> void:
	var house: StaticBody3D = auto_free(StillmereLevels.single("marsh_house_two"))
	var smokes := house.find_children("*", "GPUParticles3D", false, false)
	assert_int(smokes.size()).is_equal(1)
	assert_float((smokes[0] as Node3D).position.y).is_greater(8.0)


func test_the_houses_wear_the_surfaces_of_the_kit() -> void:
	var house: StaticBody3D = auto_free(StillmereLevels.single("marsh_house_two"))
	var kit := 0
	for part: MeshInstance3D in house.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var paint := part.get_active_material(i)
			if paint != null and paint.resource_name == KitLibrary.SOLID_MATERIAL:
				assert_object(paint).is_instanceof(ShaderMaterial)
				kit += 1
	assert_int(kit).is_greater(0)


func test_a_worn_rock_keeps_its_own_drawing() -> void:
	var mesh := KitLibrary.mesh("marsh_crag", 0)
	# Every shade of wear, on places that differ.
	for step in 12:
		var body: Node3D = auto_free(Node3D.new())
		var part := MeshInstance3D.new()
		part.mesh = mesh
		body.add_child(part)
		PropVariety.weather(body, "marsh_crag", Vector3(step * 3.7, 0.0, step * 1.9))
		for i in mesh.get_surface_count():
			var before := mesh.surface_get_material(i) as ShaderMaterial
			if before != null and before.resource_name == KitLibrary.SOLID_MATERIAL:
				var worn := part.get_active_material(i) as ShaderMaterial
				assert_object(worn.shader).is_same(before.shader)
