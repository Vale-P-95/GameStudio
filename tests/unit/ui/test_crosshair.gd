extends GdUnitTestSuite
## Sling crosshair colours and the stone's drop lead (piano animazioni e
## controlli, PR 5).


func test_nothing_hit_is_a_plain_crosshair() -> void:
	assert_int(Crosshair.kind_for(null)).is_equal(Crosshair.Kind.NONE)


func test_a_creature_hurtbox_turns_it_red() -> void:
	var hurtbox := auto_free(Hurtbox.new()) as Hurtbox
	assert_int(Crosshair.kind_for(hurtbox)).is_equal(Crosshair.Kind.CREATURE)


func test_an_unbroken_part_turns_it_gold_and_a_broken_one_red() -> void:
	var hurtbox := auto_free(Hurtbox.new()) as Hurtbox
	var part := auto_free(BreakablePart.new()) as BreakablePart
	part.hp = 10.0
	hurtbox.damageable = part
	assert_int(Crosshair.kind_for(hurtbox)).is_equal(Crosshair.Kind.WEAK_PART)
	part.hp = 0.0
	assert_int(Crosshair.kind_for(hurtbox)).is_equal(Crosshair.Kind.CREATURE)


func test_drop_lead_lifts_far_targets_more() -> void:
	var origin := Vector3.ZERO
	var near := SlingStone.lead_for_drop(origin, Vector3(0, 0, -5), 28.0)
	var far := SlingStone.lead_for_drop(origin, Vector3(0, 0, -40), 28.0)
	assert_float(near.y).is_greater(0.0)
	assert_float(far.y).is_greater(near.y)
	assert_float(far.z).is_equal(-40.0)


func test_shoulder_offset_turns_with_the_view() -> void:
	var right := PlayerCamera.shoulder_offset(Vector3(0.6, 0.0, 0.0), 0.0)
	var turned := PlayerCamera.shoulder_offset(Vector3(0.6, 0.0, 0.0), PI / 2.0)
	assert_vector(right).is_equal_approx(Vector3(0.6, 0, 0), Vector3.ONE * 0.001)
	assert_vector(turned).is_equal_approx(Vector3(0, 0, -0.6), Vector3.ONE * 0.001)


func test_nibs_close_in_as_the_aim_charges() -> void:
	var crosshair := Crosshair.new()
	assert_float(crosshair.nib_gap(1.0)).is_less(crosshair.nib_gap(0.0))
	assert_float(crosshair.nib_gap(2.0)).is_equal(crosshair.nib_gap(1.0))
	var nib := crosshair.nib_points(Vector2.ZERO, Vector2.UP, crosshair.nib_gap(0.0))
	assert_int(nib.size()).is_equal(4)
	assert_float(nib[2].y).is_equal(-crosshair.radius)
	crosshair.free()
