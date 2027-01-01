extends GdUnitTestSuite
## The combat tree's active skills (piano del combattimento B2): held Passage
## plus an attack, paid in Flow, struck with the weapon in hand.

const PLAYER := "res://src/gameplay/player/player.tscn"
const BLOWS: Array[StringName] = [&"charged_lunge", &"sweep", &"knockdown_blow", &"page_strike"]

var _player: Player


func before_test() -> void:
	# PAUSED MOVE: the realistic Wren does not have the active skills yet. Bring these tests to her
	# when it is back.
	OldWren.use()
	var world: Node3D = auto_free(Node3D.new())
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(60, 1, 60)
	shape.shape = box
	shape.position.y = -0.5
	body.add_child(shape)
	world.add_child(body)
	_player = (load(PLAYER) as PackedScene).instantiate()
	world.add_child(_player)
	add_child(world)
	_player.read_device_input = false
	var tree := GameSession.skills
	tree.load_state({"points": 40})
	for id in tree.ids():
		if tree.info(id).get("branch") == "combat":
			tree.unlock(id)
	await PhysicsTicks.run(self, 20)


func after_test() -> void:
	OldWren.restore()
	GameSession.skills.load_state({})


func _use(id: StringName) -> void:
	assert_bool(GameSession.skills.equip(0, id)).is_true()
	_player.flow.add(_player.flow.max_flow)
	_player.input.skill_slot = 0
	await PhysicsTicks.run(self, 1)
	_player.input.skill_slot = -1


func test_each_blow_costs_its_flow_and_strikes() -> void:
	for id in BLOWS.filter(func(b: StringName) -> bool: return b != &"page_strike"):
		var struck: Array[StringName] = []
		var on_attack := func(a: AttackData) -> void: struck.append(a.id)
		_player.attack_started.connect(on_attack)
		await _use(id)
		_player.attack_started.disconnect(on_attack)
		assert_array(struck).contains_exactly([StringName("skill_%s" % id)])
		var spent := _player.flow.max_flow - _player.flow.current
		assert_float(spent).is_equal(GameSession.skills.flow_cost(id))
		await PhysicsTicks.run(self, 110)


func test_every_blow_builds_for_every_weapon_with_a_clip() -> void:
	for weapon: Weapon in _player.stats.melee_weapons:
		for id in BLOWS:
			var blow := ActiveSkills.build(id, weapon, weapon.compute_stats())
			assert_str(String(blow.anim)).is_not_empty()
			assert_float(blow.damage).is_greater(0.0)


func test_without_flow_nothing_happens() -> void:
	GameSession.skills.equip(0, &"sweep")
	_player.flow.add(-_player.flow.max_flow)
	_player.input.skill_slot = 0
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.MOVE)


func test_the_ink_dance_makes_dodges_free() -> void:
	await _use(&"ink_dance")
	var before := _player.stamina.current
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 1)
	assert_int(_player.state).is_equal(Player.State.DODGE)
	assert_float(_player.stamina.current).is_greater_equal(before)


func test_the_passage_button_chords_only_with_a_skill_carried() -> void:
	var input := PlayerInput.new()
	input.skills_armed = true
	Input.action_press("passage")
	Input.action_press("attack_heavy")
	await get_tree().physics_frame
	input.read_device(0.016)
	assert_int(input.skill_slot).is_equal(1)
	assert_bool(input.attack_heavy_pressed).is_false()
	Input.action_release("attack_heavy")
	Input.action_release("passage")
	await get_tree().physics_frame
	input.read_device(0.016)
	assert_bool(input.passage_pressed).is_false()


## The whole way round: points from new pages, the bench's skill screen, a
## chord on the pad or keyboard, a blow in the fight.
func test_a_skill_learnt_at_the_bench_is_used_in_the_fight() -> void:
	var tree := GameSession.skills
	tree.load_state({})
	for page in 6:
		tree.on_creature_catalogued(StringName("test_page_%d" % page))
	var bench: BenchPanel = auto_free(BenchPanel.new())
	var tools: Array[QuickToolData] = []
	bench.setup(Stores.new(), ItemCatalog.new(), QuickToolBelt.new(tools), tools, tree)
	add_child(bench)
	var panel := bench.open_skills()
	for id: StringName in [&"wide_parry", &"cheap_dodge", &"long_combo", &"steady_arm", &"sweep"]:
		assert_bool(panel.learn(id)).is_true()
	panel.cycle_slot(1)
	panel.close()
	bench.close()
	assert_str(String(tree.equipped[1])).is_equal("sweep")

	var struck: Array[StringName] = []
	_player.attack_started.connect(func(a: AttackData) -> void: struck.append(a.id))
	_player.flow.add(_player.flow.max_flow)
	_player.read_device_input = true
	await get_tree().physics_frame
	Input.action_press("passage")
	Input.action_press("attack_heavy")
	await PhysicsTicks.run(self, 4)
	Input.action_release("attack_heavy")
	Input.action_release("passage")
	await PhysicsTicks.run(self, 4)
	assert_array(struck).contains_exactly([&"skill_sweep"])
