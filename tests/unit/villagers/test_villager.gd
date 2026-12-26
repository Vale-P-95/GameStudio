## The villagers (Villager): every figure loads dressed, shares the clips and
## walks at the speed of its own legs.
extends GdUnitTestSuite

const CLIPS_USED: Array[StringName] = [
	&"Idle",
	&"Walk",
	&"Idle_Talking",
	&"Sitting_Idle",
	&"Sitting_Talking",
	&"Idle_Staff",
	&"Walk_Staff"
]


func _placed(figure: StringName, clip: StringName = &"") -> Villager:
	var villager: Villager = auto_free(Villager.create(figure, clip))
	add_child(villager)
	return villager


func test_there_are_thirty_two_figures() -> void:
	assert_int(Villager.figures().size()).is_equal(32)


func test_every_figure_has_skeleton_clips_and_materials() -> void:
	for figure in Villager.figures():
		var villager := _placed(StringName(figure))
		assert_int(villager.skeleton.get_bone_count()).is_equal(53)
		for clip in CLIPS_USED:
			(
				assert_bool(villager.animator.has_animation(clip))
				. override_failure_message("%s misses %s" % [figure, clip])
				. is_true()
			)
		for node in villager.model.find_children("*", "MeshInstance3D", true, false):
			var mesh := node as MeshInstance3D
			for surface in mesh.mesh.get_surface_count():
				var material := mesh.get_active_material(surface) as ShaderMaterial
				assert_object(material.get_shader_parameter(&"skin_tex")).is_not_null()
				# The farthest version has no line: it would be thinner than a pixel. Nor has the
				# one that only casts the shadow.
				var lined := not mesh.name.ends_with("LOD2") and mesh.name != &"Shadow"
				assert_bool(material.next_pass != null).is_equal(lined)


func test_the_figures_share_one_clip_library() -> void:
	var pim := _placed(&"pim")
	var boatman := _placed(&"boatman")
	assert_object(pim.animator.get_animation_library(&"")).is_same(
		boatman.animator.get_animation_library(&"")
	)


func test_distance_versions_follow_each_other() -> void:
	var villager := _placed(&"herder")
	var ends: Array[float] = []
	for level in 3:
		var mesh := villager.model.find_child("Body_LOD%d" % level, true, false) as MeshInstance3D
		if level > 0:
			assert_float(mesh.visibility_range_begin).is_equal(ends[level - 1])
		ends.append(mesh.visibility_range_end)
	# There LevelBlend takes the figure away.
	assert_float(ends[2]).is_equal(100.0)


func test_the_shadow_is_cast_by_one_light_version_at_every_distance() -> void:
	var villager := _placed(&"herder")
	var casters: Array[MeshInstance3D] = []
	for mesh: MeshInstance3D in villager.model.find_children("*", "MeshInstance3D", true, false):
		if mesh.name != &"Tool" and mesh.cast_shadow != mesh.SHADOW_CASTING_SETTING_OFF:
			casters.append(mesh)
	(
		assert_array(casters.map(func(mesh: Node) -> String: return mesh.name))
		. contains_exactly_in_any_order(["Shadow", "Body_LOD2"])
	)
	var far := villager.model.find_child("Body_LOD2", true, false) as MeshInstance3D
	var near := villager.model.find_child("Shadow", true, false) as MeshInstance3D
	assert_float(near.visibility_range_end).is_equal(far.visibility_range_begin)


func test_the_tool_shows_only_when_a_clip_holds_it() -> void:
	var villager := _placed(&"boatman", &"Idle_Staff")
	var tool := villager.model.find_child("Tool", true, false) as Node3D
	assert_bool(tool.visible).is_true()
	villager.play(&"Sitting_Idle")
	assert_bool(tool.visible).is_false()


func test_an_unknown_clip_is_refused() -> void:
	assert_bool(_placed(&"pim").play(&"Fly")).is_false()


func test_a_shorter_leg_walks_slower() -> void:
	assert_float(_placed(&"pim").walk_speed()).is_less(_placed(&"boatman").walk_speed())


func test_a_seated_villager_faces_the_table() -> void:
	var villager := _placed(&"rack_woman")
	var top := Vector3(2.0, 0.5, 1.1)
	villager.sit(top, Vector3(0.0, 0.0, -1.0))
	# The models look along +Z.
	var gaze := villager.global_basis.z
	assert_vector(gaze).is_equal_approx(Vector3.FORWARD, Vector3.ONE * 0.001)
	assert_float(villager.global_position.y).is_equal_approx(top.y - villager.seat_height(), 0.001)


func test_heads_and_hands_are_in_proportion() -> void:
	var pim := _placed(&"pim")
	var head := pim.skeleton.find_bone(Villager.HEAD_BONE)
	assert_float(pim.skeleton.get_bone_pose_scale(head).x).is_equal_approx(0.78, 0.001)
	var boatman := _placed(&"boatman")
	var hand := boatman.skeleton.find_bone(Villager.HAND_BONES[0])
	assert_float(boatman.skeleton.get_bone_pose_scale(hand).x).is_equal_approx(0.85, 0.001)
