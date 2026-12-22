extends GdUnitTestSuite
## Marking ammunition in play: the key loads it, the ball marks the creature,
## clay leaves a trail to follow and colour shows on the maps.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _hodag: Creature
var _stones: Array[SlingStone] = []


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_hodag = _runner.find_child("Hodag")
	_hodag.bt_player.active = false
	_stones.clear()
	_player.stone_thrown.connect(func(stone: SlingStone) -> void: _stones.append(stone))
	await PhysicsTicks.run(self, 20)


func _press_ammo_key() -> void:
	_player.input.sling_ammo_pressed = true
	await PhysicsTicks.run(self, 1)
	_player.input.sling_ammo_pressed = false


func _quick_shot() -> SlingStone:
	_stones.clear()
	_player.input.sling_pressed = true
	await PhysicsTicks.run(self, 12)
	return _stones[0]


func _ammo(id: String) -> SlingAmmoData:
	return load("res://src/resources/ammo/%s.tres" % id)


func test_the_key_has_a_keyboard_and_a_pad_binding() -> void:
	var events := InputMap.action_get_events(&"sling_ammo")
	assert_bool(events.any(func(e: InputEvent) -> bool: return e is InputEventKey)).is_true()
	(
		assert_bool(events.any(func(e: InputEvent) -> bool: return e is InputEventJoypadButton))
		. is_true()
	)


func test_the_key_loads_clay_and_a_shot_spends_one() -> void:
	await _press_ammo_key()
	var clay := _ammo("clay_shot")
	assert_object(_player.pouch.current()).is_same(clay)
	var stone: SlingStone = await _quick_shot()
	assert_object(stone.ammo).is_same(clay)
	assert_int(_player.pouch.count(clay)).is_equal(clay.shots_per_rest - 1)
	# Clay hits for 4 where the river stone hits for 6.
	assert_float(stone.attack.damage).is_equal_approx(
		_player.shooter.quick_attack.damage * 4.0 / 6.0, 0.01
	)


func test_the_kind_can_change_while_aiming() -> void:
	_player.input.sling_pressed = true
	_player.input.sling_held = true
	await PhysicsTicks.run(self, 30)
	await _press_ammo_key()
	assert_bool(_player.is_aiming()).is_true()
	assert_object(_player.pouch.current()).is_same(_ammo("clay_shot"))


func test_a_ball_that_hits_marks_the_creature() -> void:
	var colour := _ammo("colour_ball")
	var from := _hodag.get_lock_on_point() + Vector3(0.0, 0.0, 5.0)
	var ball := SlingStone.create(
		_player, _player.shooter.quick_attack, Vector3.FORWARD, 28.0, colour
	)
	_hodag.get_parent().add_child(ball)
	ball.global_position = from
	await PhysicsTicks.run(self, 30)
	assert_object(CreatureMark.find(_hodag, &"colour_ball")).is_not_null()
	assert_int(CreatureMark.on_map(_hodag.get_tree()).size()).is_equal(1)


func test_clay_leaves_a_trail_only_while_the_creature_walks() -> void:
	var mark := CreatureMark.apply(_hodag, _ammo("clay_shot"), _hodag.get_lock_on_point())
	await PhysicsTicks.run(self, 10)
	assert_int(mark.smear_count()).is_equal(0)
	for i in 5:
		_hodag.global_position.x += CreatureMark.SMEAR_STEP + 0.1
		await PhysicsTicks.run(self, 2)
	assert_int(mark.smear_count()).is_greater_equal(4)
	assert_array(CreatureMark.on_map(_hodag.get_tree())).is_empty()


func test_a_second_hit_renews_the_mark_and_time_ends_it() -> void:
	var clay := _ammo("clay_shot")
	var mark := CreatureMark.apply(_hodag, clay, _hodag.get_lock_on_point())
	mark.time_left = 10.0
	assert_object(CreatureMark.apply(_hodag, clay, _hodag.get_lock_on_point())).is_same(mark)
	assert_float(mark.time_left).is_equal(clay.mark_time)
	mark.time_left = 0.01
	await PhysicsTicks.run(self, 4)
	assert_object(CreatureMark.find(_hodag, &"clay_shot")).is_null()


func test_the_stain_leaves_the_tell_overlay_as_it_was() -> void:
	var meshes := _hodag.visual.find_children("*", "MeshInstance3D", true, false)
	var before := meshes.map(func(m: MeshInstance3D) -> Material: return m.material_overlay)
	var clay := CreatureMark.apply(_hodag, _ammo("clay_shot"), _hodag.get_lock_on_point())
	var colour := CreatureMark.apply(_hodag, _ammo("colour_ball"), _hodag.get_lock_on_point())
	await PhysicsTicks.run(self, 2)
	clay.time_left = 0.0
	colour.time_left = 0.0
	await PhysicsTicks.run(self, 4)
	for i in meshes.size():
		var overlay := (meshes[i] as MeshInstance3D).material_overlay
		assert_object(overlay).is_same(before[i])
		if overlay != null:
			assert_object(overlay.next_pass).is_null()
