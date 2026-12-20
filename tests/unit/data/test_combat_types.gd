extends GdUnitTestSuite


func test_type_table_extremes() -> void:
	var t := CombatTypes
	assert_float(t.type_multiplier(t.HitType.SLASH, t.SkinType.SOFT)).is_equal(2.0)
	assert_float(t.type_multiplier(t.HitType.SLASH, t.SkinType.ARMORED)).is_equal(0.5)
	assert_float(t.type_multiplier(t.HitType.BLUNT, t.SkinType.ARMORED)).is_equal(2.0)
	assert_float(t.type_multiplier(t.HitType.PIERCE, t.SkinType.TOUGH)).is_equal(2.0)


func test_defense_scale_at_zero_and_at_k() -> void:
	assert_float(CombatTypes.defense_scale(0.0)).is_equal(1.0)
	assert_float(CombatTypes.defense_scale(CombatTypes.DEFENSE_K)).is_equal(0.5)


func test_defense_never_makes_immune() -> void:
	assert_float(CombatTypes.defense_scale(100000.0)).is_greater(0.0)


func test_compute_damage_combines_type_and_defense() -> void:
	var dmg := CombatTypes.compute_damage(
		20.0, CombatTypes.HitType.BLUNT, CombatTypes.SkinType.SOFT, CombatTypes.DEFENSE_K
	)
	assert_float(dmg).is_equal_approx(5.0, 0.0001)
