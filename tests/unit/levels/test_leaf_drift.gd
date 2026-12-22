extends GdUnitTestSuite

const SPEC := {"amount": 12, "colors": ["#A8A84A", "#C49A3C", "#7C8F45"]}


func test_leaves_fly_downwind_and_fall() -> void:
	var drift: LeafDrift = auto_free(LeafDrift.create(SPEC))

	drift.blow(Vector2(0.0, 1.0), 2.0)

	var motion := drift.process_material as ParticleProcessMaterial
	assert_float(motion.direction.z).is_greater(0.5)
	assert_float(motion.direction.y).is_less(0.0)
	assert_int(drift.amount).is_equal(12)
