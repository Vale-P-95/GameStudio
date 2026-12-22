extends GdUnitTestSuite


func _learn(ids: Array[StringName]) -> SkillTree:
	var skills := SkillTree.new()
	skills.unlocked.assign(ids)
	return skills


func test_without_skills_the_numbers_stay() -> void:
	var base: PlayerStats = PlayerStats.new()
	var stats := base.duplicate() as PlayerStats
	SkillEffects.apply(stats, base, SkillTree.new())
	for field in SkillEffects.STATS:
		assert_float(float(stats.get(field))).is_equal(float(base.get(field)))


func test_passives_scale_and_give_back_the_base_on_refund() -> void:
	var base: PlayerStats = PlayerStats.new()
	var stats := base.duplicate() as PlayerStats
	var skills := _learn([&"long_breath", &"cheap_dodge"])
	SkillEffects.apply(stats, base, skills)
	assert_float(stats.max_stamina).is_equal(base.max_stamina * 1.25)
	assert_float(stats.roll_cost).is_equal(base.roll_cost * 0.75)
	skills.refund_all()
	SkillEffects.apply(stats, base, skills)
	assert_float(stats.max_stamina).is_equal(base.max_stamina)


func test_every_mod_in_the_tree_is_read_by_someone() -> void:
	var known: Array[StringName] = SkillEffects.STATS.duplicate()
	known.append_array([&"tool_heal", &"bandage_time", &"smoke_time", &"gather_double"])
	var skills := SkillTree.new()
	for id in skills.ids():
		for key: String in skills.info(id).get("mods", {}):
			assert_bool(known.has(StringName(key))).is_true()


func test_a_tuned_tool_is_a_copy() -> void:
	var bandage := QuickToolData.new()
	bandage.kind = QuickToolData.Kind.BANDAGE
	var amount := bandage.amount
	var tuned := SkillEffects.tune_tool(bandage, _learn([&"better_remedies"]))
	assert_float(tuned.amount).is_equal_approx(amount * 1.4, 0.001)
	assert_float(bandage.amount).is_equal(amount)
	assert_object(SkillEffects.tune_tool(bandage, SkillTree.new())).is_same(bandage)
