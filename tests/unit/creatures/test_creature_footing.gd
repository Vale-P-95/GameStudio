extends GdUnitTestSuite
## The feet of a creature stand on the ground while the body moves over them.

const DELTA := 1.0 / 60.0


func test_the_knee_keeps_the_bones_and_its_side() -> void:
	var hip := Vector3(0, 1, 0)
	var knee := Vector3(0, 0.55, 0.2)
	var foot := Vector3(0, 0.1, 0)
	var goal := Vector3(0.1, 0.2, 0.15)
	var bent := CreatureFooting.bend(hip, knee, foot, goal)
	assert_float(bent.distance_to(hip)).is_equal_approx(knee.distance_to(hip), 0.001)
	assert_float(bent.distance_to(goal)).is_equal_approx(knee.distance_to(foot), 0.001)
	assert_float(bent.z).is_greater(0.1)


func test_a_goal_too_far_straightens_the_leg_without_stretching_it() -> void:
	var hip := Vector3(0, 1, 0)
	var knee := Vector3(0, 0.55, 0.2)
	var foot := Vector3(0, 0.1, 0)
	var bent := CreatureFooting.bend(hip, knee, foot, Vector3(0, -3, 0))
	assert_float(bent.distance_to(hip)).is_equal_approx(knee.distance_to(hip), 0.001)
	assert_float(Vector2(bent.x, bent.z).length()).is_less(0.05)


func test_a_blow_is_felt_above_the_legs_only() -> void:
	for bone: String in ["spine_01", "chest", "neck", "head", "upper_arm.L", "tail_03", "jaw"]:
		assert_bool(HitLayer.is_above_legs(bone)).is_true()
	for bone: String in ["root", "hips", "thigh.L", "shin.R", "foot.L", "toe.R", "hind_lower.L"]:
		assert_bool(HitLayer.is_above_legs(bone)).is_false()


func test_the_twist_of_a_blow_comes_quick_and_goes_slow() -> void:
	assert_float(HitLayer.twist_at(0.0)).is_equal(0.0)
	assert_float(HitLayer.twist_at(HitLayer.TWIST_PEAK)).is_equal_approx(1.0, 0.001)
	assert_float(HitLayer.twist_at(0.3)).is_between(0.2, 0.8)
	assert_float(HitLayer.twist_at(1.2)).is_less(0.02)


# gdlint: disable=unused-argument
func test_a_standing_foot_stays_when_the_body_shifts(
	id: String, test_parameters := [["hodag"], ["humbaba"], ["tarantasio"], ["mapinguari"]]
) -> void:
	var path := "res://src/gameplay/creatures/%s/%s.tscn" % [id, id]
	var creature := auto_free((load(path) as PackedScene).instantiate()) as Creature
	add_child(creature)
	creature.bt_player.set_active(false)
	await PhysicsTicks.run(self, 20)
	var skeleton := creature.visual.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var footing := skeleton.get_node("Footing") as CreatureFooting
	assert_int(footing.legs.size()).is_greater_equal(2)
	for leg in footing.legs:
		assert_int(leg.mode).is_equal(CreatureFooting.Mode.PLANTED)
	var spot := footing.legs[0].spot
	# A shove smaller than what makes it step.
	creature.set_physics_process(false)
	creature.global_position.x += footing.legs[0].length * 0.05
	await PhysicsTicks.run(self, 4)
	assert_vector(footing.legs[0].spot).is_equal(spot)
	assert_float(footing.legs[0].offset.length()).is_greater(0.0)


func test_a_leg_near_its_length_resists_little_by_little() -> void:
	var hip := Vector3(0, 1, 0)
	assert_vector(CreatureFooting.soften(hip, Vector3(0, 0.2, 0), 0.9, 0.98)).is_equal(
		Vector3(0, 0.2, 0)
	)
	var last := 0.9
	for far: float in [0.92, 0.98, 1.1, 1.5]:
		var reached := hip.distance_to(
			CreatureFooting.soften(hip, hip + Vector3.DOWN * far, 0.9, 0.98)
		)
		assert_float(reached).is_between(last, 0.98)
		last = reached


func test_toes_that_point_down_bend_until_they_are_out_of_the_ground() -> void:
	var points := PackedVector3Array([Vector3(0, -0.15, 0.2), Vector3(0, -0.05, 0.1)])
	var angle := CreatureFooting.toe_bend(
		Transform3D.IDENTITY, points, Vector3.BACK, Vector3.UP, 0.05
	)
	assert_float(angle).is_greater(0.1)
	var turn := Basis(Vector3.BACK.cross(Vector3.UP), angle)
	for point in points:
		assert_float((turn * point).y).is_greater_equal(-0.0501)
	# Already clear: nothing to do.
	(
		assert_float(
			CreatureFooting.toe_bend(Transform3D.IDENTITY, points, Vector3.BACK, Vector3.UP, 0.2)
		)
		. is_equal(0.0)
	)


# gdlint: disable=unused-argument
func test_no_sole_goes_into_the_ground_when_a_body_sets_off(
	id: String, test_parameters := [["hodag"], ["humbaba"], ["tarantasio"], ["mapinguari"]]
) -> void:
	var ground := auto_free(StaticBody3D.new()) as StaticBody3D
	ground.collision_layer = 1
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	ground.add_child(shape)
	add_child(ground)
	var path := "res://src/gameplay/creatures/%s/%s.tscn" % [id, id]
	var creature := auto_free((load(path) as PackedScene).instantiate()) as Creature
	add_child(creature)
	creature.bt_player.set_active(false)
	var skeleton := creature.visual.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var footing := skeleton.get_node("Footing") as CreatureFooting
	for leg in footing.legs:
		assert_array(leg.under_foot).is_not_empty()
	await PhysicsTicks.run(self, 20)
	var deepest := {"at": 0.0}
	skeleton.skeleton_updated.connect(
		func() -> void:
			var frame := skeleton.global_transform
			for leg in footing.legs:
				leg.swing = 0.0
				var ankle := frame * skeleton.get_bone_global_pose(leg.foot).origin
				var deep := footing._sunk(skeleton, leg, frame, ankle, creature.global_position.y)
				deepest.at = maxf(deepest.at, deep / leg.length)
	)
	for i in 60:
		creature.move_toward_point(
			creature.global_position + creature.facing() * 20.0, creature.data.walk_speed, DELTA
		)
		await PhysicsTicks.run(self, 1)
	# It was a fifth of the leg for the giant.
	assert_float(deepest.at).is_less(0.03)


func test_a_foot_the_leg_no_longer_reaches_steps_instead_of_sliding() -> void:
	var footing := auto_free(CreatureFooting.new()) as CreatureFooting
	var leg := CreatureFooting.Leg.new()
	leg.strain = 1.05
	assert_bool(footing._is_dragged(leg, 0.1)).is_false()
	footing.weight = CreatureWeight.new()
	assert_bool(footing._is_dragged(leg, 0.1)).is_true()
	# Where the clip itself wants the foot far, a step would change nothing.
	assert_bool(footing._is_dragged(leg, 0.01)).is_false()
	leg.strain = 0.9
	assert_bool(footing._is_dragged(leg, 0.1)).is_false()


func test_a_foot_does_not_stand_when_the_body_goes_too_fast_for_its_leg() -> void:
	var footing := auto_free(CreatureFooting.new()) as CreatureFooting
	footing.weight = CreatureWeight.new()
	footing.in_gait = true
	var leg := CreatureFooting.Leg.new()
	footing._velocity = Vector3(0, 0, CreatureFooting.TOO_FAST * leg.length * 1.1)
	footing._walk(leg, Vector3.ZERO, 0.0, Transform3D.IDENTITY, DELTA)
	assert_int(leg.mode).is_equal(CreatureFooting.Mode.FREE)
	footing._velocity *= 0.5
	footing._walk(leg, Vector3.ZERO, 0.0, Transform3D.IDENTITY, DELTA)
	assert_int(leg.mode).is_equal(CreatureFooting.Mode.PLANTED)
