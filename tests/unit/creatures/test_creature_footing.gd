extends GdUnitTestSuite
## The feet of a creature stand on the ground while the body moves over them.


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
