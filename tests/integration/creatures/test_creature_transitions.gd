extends GdUnitTestSuite
## Between a walk and a blow the body crosses over: no bone jumps in one frame.

const CREATURES := [["hodag"], ["kappa"], ["humbaba"], ["tarantasio"]]
## Largest turn of a bone in the first frame of a blow, degrees. The clips
## themselves stay under 36 (see test_refined_bipeds).
const MAX_STEP := 36.0


# gdlint: disable=unused-argument
func test_a_blow_does_not_cut_in(id: String, test_parameters := CREATURES) -> void:
	var path := "res://src/gameplay/creatures/%s/%s.tscn" % [id, id]
	var creature := auto_free((load(path) as PackedScene).instantiate()) as Creature
	add_child(creature)
	await PhysicsTicks.run(self, 3)
	creature.set_physics_process(false)
	var animator := creature.get_node("CreatureAnimator") as CreatureAnimator
	animator.set_physics_process(false)
	var player := creature.get_node("Visual/Model").find_children("*", "AnimationPlayer")[0]
	var skeleton := (
		creature.get_node("Visual/Model").find_children("*", "Skeleton3D")[0] as Skeleton3D
	)
	(player as AnimationPlayer).callback_mode_process = (
		AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	)
	player.play(&"Walk", 0.0)
	player.speed_scale = 1.0
	player.advance(0.25)
	var before := _pose(skeleton)
	creature.attack_started.emit(creature.data.attacks[0])
	player.advance(1.0 / 60.0)
	var worst := 0.0
	var bone := ""
	var after := _pose(skeleton)
	for i in before.size():
		var turn := rad_to_deg(before[i].angle_to(after[i]))
		if turn > worst:
			worst = turn
			bone = skeleton.get_bone_name(i)
	(
		assert_float(worst)
		. override_failure_message("%s: %s gira di %.0f gradi in un fotogramma" % [id, bone, worst])
		. is_less(MAX_STEP)
	)


## Worn out, it still chases at its own pace, dragging itself.
# gdlint: disable=unused-argument
func test_a_worn_out_chase_limps(id: String, test_parameters := CREATURES) -> void:
	var path := "res://src/gameplay/creatures/%s/%s.tscn" % [id, id]
	var creature := auto_free((load(path) as PackedScene).instantiate()) as Creature
	add_child(creature)
	await PhysicsTicks.run(self, 3)
	var animator := creature.get_node("CreatureAnimator") as CreatureAnimator
	var chase := creature.data.run_speed * Creature.CRACKED_PACE
	assert_str(String(animator.tired_clip(0.0))).is_equal("TiredIdle")
	assert_str(String(animator.tired_clip(chase))).is_equal("TiredRun")
	assert_str(String(animator.tired_clip(chase * creature.data.phase_two_speed_scale))).is_equal(
		"TiredRun"
	)


func _pose(skeleton: Skeleton3D) -> Array[Quaternion]:
	var pose: Array[Quaternion] = []
	for i in skeleton.get_bone_count():
		pose.append(skeleton.get_bone_pose_rotation(i))
	return pose
