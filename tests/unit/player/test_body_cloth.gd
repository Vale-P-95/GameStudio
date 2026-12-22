extends GdUnitTestSuite
## The coat tails of a dressed body: its CLOTH-* bones are copied onto Wren's
## skeleton and swung there (equipment_rig.gd, cloth_rig.gd).


func _skeleton(bones: Array) -> Skeleton3D:
	var skeleton: Skeleton3D = auto_free(Skeleton3D.new())
	for entry: Array in bones:
		var bone := skeleton.add_bone(entry[0])
		if entry[1] != "":
			skeleton.set_bone_parent(bone, skeleton.find_bone(entry[1]))
		skeleton.set_bone_rest(bone, Transform3D(Basis(), entry[2]))
		skeleton.reset_bone_pose(bone)
	return skeleton


func _outfit(drop: float) -> Skeleton3D:
	return _skeleton(
		[
			["DEF-hips", "", Vector3.UP],
			["CLOTH-root", "DEF-hips", Vector3.ZERO],
			["CLOTH-1.1", "CLOTH-root", Vector3(0.1, 0.0, 0.1)],
			["CLOTH-1.2", "CLOTH-1.1", Vector3(0.0, drop, 0.0)],
		]
	)


func test_cloth_bones_are_copied_under_the_same_parents() -> void:
	var body := _skeleton([["DEF-hips", "", Vector3.UP]])
	ClothRig.copy_bones(_outfit(-0.3), body)
	var tail := body.find_bone("CLOTH-1.2")
	assert_int(body.get_bone_count()).is_equal(4)
	assert_str(body.get_bone_name(body.get_bone_parent(tail))).is_equal("CLOTH-1.1")
	assert_vector(body.get_bone_rest(tail).origin).is_equal(Vector3(0.0, -0.3, 0.0))


func test_a_second_outfit_moves_the_bones_instead_of_adding_more() -> void:
	var body := _skeleton([["DEF-hips", "", Vector3.UP]])
	ClothRig.copy_bones(_outfit(-0.3), body)
	ClothRig.copy_bones(_outfit(-0.2), body)
	assert_int(body.get_bone_count()).is_equal(4)
	var rest := body.get_bone_rest(body.find_bone("CLOTH-1.2"))
	assert_vector(rest.origin).is_equal(Vector3(0.0, -0.2, 0.0))


func test_a_body_without_chains_gets_no_springs() -> void:
	var body := _skeleton([["DEF-hips", "", Vector3.UP]])
	var plain := _skeleton([["DEF-hips", "", Vector3.UP]])
	var owner_node: Node = auto_free(Node.new())
	assert_object(ClothRig.attach_body(owner_node, plain, body, Accessory.new())).is_null()
