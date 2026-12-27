extends GdUnitTestSuite
## The pose memory in the game: who has it, that nothing worn on the skin is left
## behind, and that the bones the fight relies on never give way.

const HODAG := "res://src/gameplay/creatures/hodag/hodag.tscn"


func _creature(path: String) -> Creature:
	var creature: Creature = auto_free((load(path) as PackedScene).instantiate())
	add_child(creature)
	return creature


func _meshes(creature: Creature) -> Array[MeshInstance3D]:
	return LivingMesh.skinned(creature.get_node("Visual/Model"))


func test_only_the_creatures_that_ask_for_it_have_it() -> void:
	assert_object(_creature(HODAG).living).is_not_null()
	var plain: Creature = auto_free((load(HODAG) as PackedScene).instantiate())
	plain.data = plain.data.duplicate()
	plain.data.living_flesh = false
	add_child(plain)
	assert_object(plain.living).is_null()


func test_the_map_is_made_at_import_and_keeps_the_levels_of_detail() -> void:
	var model: Node = auto_free(
		(load("res://assets/art/creatures/hodag/hodag_rigged.glb") as PackedScene).instantiate()
	)
	for mesh in LivingMesh.skinned(model):
		assert_bool(LivingMesh.is_mapped(mesh.mesh)).is_true()
	var body: MeshInstance3D = model.find_child("hodag", true, false)
	var data := RenderingServer.mesh_get_surface(body.mesh.get_rid(), 0)
	assert_int((data.get("lods", []) as Array).size()).is_greater(0)


func test_bellies_and_tails_give_way_heads_and_feet_do_not() -> void:
	assert_float(LivingMesh.softness_of("Spine_1", 0.5, 0.5, 1.0)).is_greater(0.5)
	assert_float(LivingMesh.softness_of("Spine_1", 0.5, 0.5, -1.0)).is_less(0.15)
	assert_float(LivingMesh.softness_of("Tail_3", 0.5, 0.5)).is_greater(0.5)
	assert_float(LivingMesh.softness_of("Head", 0.5, 0.5)).is_equal(0.0)
	assert_bool(LivingMesh.hangs_loose("forearm.L")).is_false()
	assert_float(LivingMesh.softness_of("Front_Foot_L", 0.5, 0.5)).is_equal(0.0)


func test_skin_line_and_warning_all_swing_together() -> void:
	var hodag := _creature(HODAG)
	for mesh in _meshes(hodag):
		assert_object((mesh.material_overlay as ShaderMaterial).shader).is_same(
			Creature.TELL_LIVING_SHADER
		)
		for surface in mesh.mesh.get_surface_count():
			var material := mesh.get_active_material(surface) as ShaderMaterial
			while material != null:
				assert_bool(LivingBody.LIVING.values().has(material.shader)).is_true()
				assert_object(material.get_shader_parameter(&"bone_data")).is_not_null()
				material = material.next_pass as ShaderMaterial


func test_the_memory_runs_after_every_other_layer() -> void:
	var hodag := _creature(HODAG)
	await await_idle_frame()
	var skeleton := hodag.living.skeleton
	assert_object(skeleton.get_child(-1)).is_same(hodag.living.memory)


func test_a_far_body_rests_and_wakes_without_a_jolt() -> void:
	var living := _creature(HODAG).living
	await await_idle_frame()
	living.set_resting(true)
	assert_bool(living.memory.active).is_false()
	living.set_resting(false)
	assert_bool(living.memory.active).is_true()
	living.memory.advance(1.0 / 60.0)
	var skeleton := living.skeleton
	for bone in skeleton.get_bone_count():
		var flesh := living.memory.lagged[bone].origin
		var at := PoseMemory.placed(skeleton) * skeleton.get_bone_global_pose(bone).origin
		assert_float(flesh.distance_to(at)).is_less(0.001)


func test_a_swinging_tail_keeps_its_length() -> void:
	var hodag := _creature(HODAG)
	var living := hodag.living
	await await_idle_frame()
	var skeleton := living.skeleton
	var memory := living.memory
	skeleton.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var most := 0.0
	for step in 60:
		skeleton.global_position += Vector3(0.1, 0.04, 0.0) if step < 20 else Vector3.ZERO
		memory.advance(1.0 / 60.0)
		var root := PoseMemory.placed(skeleton)
		for bone: int in memory.hanging:
			var parent := skeleton.get_bone_parent(bone)
			var still := (root * skeleton.get_bone_global_pose(bone)).origin
			most = maxf(most, memory.lagged[bone].origin.distance_to(still))
			if not parent in memory.hanging:
				continue
			var before := (root * skeleton.get_bone_global_pose(parent)).origin.distance_to(still)
			assert_float(memory.lagged[bone].origin.y).is_greater(
				minf(still.y, hodag.position.y) - 0.05
			)
			var now := memory.lagged[parent].origin.distance_to(memory.lagged[bone].origin)
			assert_float(now).is_equal_approx(before, 0.001)
	assert_float(most).is_greater(0.05)


func test_a_living_body_can_still_be_tinted() -> void:
	var hodag := _creature(HODAG)
	CreaturePaint.tint(hodag.get_node("Visual/Model"), Color.RED)
	var skin := _meshes(hodag)[0].get_active_material(0) as ShaderMaterial
	assert_that(skin.get_shader_parameter(&"tint")).is_equal(Color.RED)


func test_the_skin_bends_and_never_tears_between_rigid_and_loose() -> void:
	var model: Node = auto_free(
		(load("res://assets/art/creatures/kappa/kappa_rigged.glb") as PackedScene).instantiate()
	)
	var body: MeshInstance3D = model.find_child("kappa", true, false)
	var arrays := body.mesh.surface_get_arrays(0)
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var map: PackedByteArray = arrays[Mesh.ARRAY_CUSTOM0]
	var over := LivingMesh.EASE * body.mesh.get_aabb().size.length()
	var worst := 0.0
	for i in range(0, indices.size() - 1, 3):
		var a := indices[i]
		var b := indices[i + 1]
		var step := absf(map.decode_half(a * 8) - map.decode_half(b * 8))
		worst = maxf(worst, step - vertices[a].distance_to(vertices[b]) / over)
	assert_float(worst).is_less(0.01)


func test_the_meek_ones_have_it_too() -> void:
	var leshy: Leshy = (
		(load("res://src/gameplay/creatures/leshy/leshy.tscn") as PackedScene).instantiate()
	)
	add_child(auto_free(leshy))
	assert_object(leshy.living).is_not_null()
	var man: WildMan = (
		(load("res://src/gameplay/creatures/wild_man/wild_man.tscn") as PackedScene).instantiate()
	)
	add_child(auto_free(man))
	assert_object(man.living).is_not_null()


func test_the_squonk_swings_and_still_melts() -> void:
	var squonk := SquonkBody.new()
	add_child(auto_free(squonk))
	assert_object(squonk.living).is_not_null()
	var skin := squonk.find_child("Squonk", true, false) as MeshInstance3D
	var paint := skin.get_surface_override_material(0) as ShaderMaterial
	assert_object(paint.shader).is_same(SquonkBody.SKIN_LIVING)
	assert_object(paint.get_shader_parameter(&"bone_data")).is_not_null()
	squonk.set_melt(0.6)
	assert_float(paint.get_shader_parameter(&"melt")).is_equal_approx(0.6, 0.001)


func test_a_body_born_in_a_paused_game_keeps_its_shape() -> void:
	# Nothing has run yet: what was sent must be the pose of the bones, not zeros.
	var squonk: SquonkBody = auto_free(SquonkBody.new())
	var sent: Image = squonk.living._image
	for bone in sent.get_width():
		for row in 3:
			var still := Color(0.0, 0.0, 0.0, 0.0)
			still[row] = 1.0
			assert_that(sent.get_pixel(bone, row)).is_equal(still)


func test_the_kelpie_keeps_its_hooves_before_its_flesh() -> void:
	var kelpie: Kelpie = auto_free(Kelpie.new())
	add_child(kelpie)
	assert_object(kelpie.living).is_not_null()
	await await_idle_frame()
	# The flesh follows the pose that the footing leaves: its memory must come after it.
	var layers := kelpie.living.skeleton
	var footing := layers.get_node(^"Footing")
	assert_int(kelpie.living.memory.get_index()).is_greater(footing.get_index())
	assert_bool(kelpie.living.memory.hanging.is_empty()).is_false()


func test_the_tail_of_the_kelpie_streams_behind_it() -> void:
	# It was folded forward, through the belly, by a sign turned round in clip_kelpie.py.
	var kelpie: Kelpie = auto_free(Kelpie.new())
	add_child(kelpie)
	var bones := kelpie.living.skeleton
	var clips := kelpie.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	for gesture: String in ["gesti/Run", "gesti/Rear"]:
		for step in 4:
			clips.play(gesture)
			clips.seek(clips.get_animation(gesture).length * step / 4.0, true)
			var croup := bones.get_bone_global_pose(bones.find_bone("tail_01")).origin
			var tip := bones.get_bone_global_pose(bones.find_bone("tail_05")).origin
			assert_float(tip.z).is_less(croup.z)
