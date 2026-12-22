extends GdUnitTestSuite


func test_tree_has_four_branches_and_88_points() -> void:
	var tree := SkillTree.new()
	var total := 0
	for id in tree.ids():
		total += tree.cost(id)
	assert_int(tree.ids().size()).is_equal(48)
	assert_int(total).is_equal(88)


func test_second_tier_opens_after_four_points_in_the_branch() -> void:
	var tree := SkillTree.new()
	tree.earn(&"test", 10)
	assert_bool(tree.unlock(&"sweep")).is_false()
	for id: StringName in [&"wide_parry", &"cheap_dodge", &"long_combo", &"steady_arm"]:
		assert_bool(tree.unlock(id)).is_true()
	assert_bool(tree.unlock(&"sweep")).is_true()
	assert_int(tree.available()).is_equal(4)


func test_a_source_pays_once_and_refund_is_free() -> void:
	var tree := SkillTree.new()
	assert_bool(tree.earn(&"page_kappa")).is_true()
	assert_bool(tree.earn(&"page_kappa")).is_false()
	assert_bool(tree.unlock(&"reed_step")).is_true()
	tree.refund_all()
	assert_int(tree.available()).is_equal(1)
	assert_bool(tree.is_unlocked(&"reed_step")).is_false()


func test_only_unlocked_actives_are_carried_and_survive_a_save() -> void:
	var tree := SkillTree.new()
	tree.earn(&"test", 10)
	for id: StringName in [&"wide_parry", &"cheap_dodge", &"long_combo", &"steady_arm", &"sweep"]:
		tree.unlock(id)
	assert_bool(tree.equip(0, &"wide_parry")).is_false()
	assert_bool(tree.equip(0, &"sweep")).is_true()
	assert_bool(tree.equip(1, &"sweep")).is_true()
	assert_str(String(tree.equipped[0])).is_empty()
	var again := SkillTree.new()
	again.load_state(JSON.parse_string(JSON.stringify(tree.save_state())))
	assert_str(String(again.equipped[1])).is_equal("sweep")
	assert_bool(again.is_unlocked(&"sweep")).is_true()
	assert_float(again.flow_cost(&"sweep")).is_equal(25.0)
