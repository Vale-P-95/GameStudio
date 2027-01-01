extends GdUnitTestSuite
## The bow as a weapon in the hands: X and the attack buttons draw it, letting
## go shoots, arrows are counted and can be taken back.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"
const BOW := "res://src/resources/weapons/hunting_bow.tres"

var _runner: GdUnitSceneRunner
var _player: Player
var _arrows: Array[SlingStone] = []


func before_test() -> void:
	# PAUSED MOVE: the realistic Wren does not have the bow yet. Bring these tests to her
	# when it is back.
	OldWren.use()
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_player.camera_rig.yaw = 0.0
	_player.camera_rig.pitch = 0.0
	_player.stats = _player.stats.duplicate()
	var carried: Array[Weapon] = [load(BOW), _player.stats.melee_weapons[0]]
	_player.stats.melee_weapons = carried
	_player.equip(0)
	_arrows.clear()
	_player.stone_thrown.connect(func(shot: SlingStone) -> void: _arrows.append(shot))
	await PhysicsTicks.run(self, 20)


func after_test() -> void:
	OldWren.restore()


func test_the_bow_is_held_in_the_left_hand_with_a_full_quiver() -> void:
	assert_object(_bow()).is_not_null()
	assert_int(_quiver_arrows()).is_equal(8)


func test_a_full_draw_hits_about_twice_as_hard_and_flies_faster() -> void:
	await _aim(100)
	assert_float(_player.sling_charge()).is_equal(1.0)
	assert_float(_bow().draw).is_equal_approx(1.0, 0.01)
	assert_bool(_bow().has_arrow()).is_true()
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 2)
	assert_int(_arrows.size()).is_equal(1)
	assert_float(_arrows[0].attack.damage).is_equal_approx(18.0, 0.01)
	assert_float(_arrows[0].speed).is_greater(50.0)
	await await_idle_frame()
	assert_float(_bow().draw).is_equal(0.0)
	assert_int(_quiver_arrows()).is_equal(7)


func test_the_fingers_stay_on_the_string_through_the_whole_draw() -> void:
	var rig: Skeleton3D = _player.find_children("*", "Skeleton3D", true, false)[0]
	var fingers: Array[BoneAttachment3D] = []
	for bone in StringHand.HOOK:
		var mount := BoneAttachment3D.new()
		mount.bone_name = bone
		rig.add_child(mount)
		fingers.append(mount)
	var animator: PlayerAnimator = _player.find_children("*", "PlayerAnimator", true, false)[0]
	_player.input.sling_pressed = true
	_player.input.sling_held = true
	await PhysicsTicks.run(self, 22)
	# Standing, then sidestepping, from the first pull to the full draw.
	var worst := 0.0
	for tick in 100:
		_player.input.move = Vector2(1, 0) if tick > 50 else Vector2.ZERO
		await PhysicsTicks.run(self, 1)
		await await_idle_frame()
		var hand := fingers[0].global_position.lerp(fingers[1].global_position, 0.5)
		worst = maxf(worst, hand.distance_to(_bow().string_point()))
	assert_float(worst).is_less(0.015)
	assert_str(animator.current).is_equal("archer_aim")
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 3)
	assert_float(_bow().draw).is_equal(0.0)


func test_the_attack_buttons_shoot_too() -> void:
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 25)
	assert_int(_arrows.size()).is_equal(1)
	await PhysicsTicks.run(self, 40)
	_player.input.attack_heavy_pressed = true
	_player.input.attack_heavy_held = true
	await PhysicsTicks.run(self, 40)
	assert_bool(_player.is_aiming()).is_true()
	_player.input.attack_heavy_held = false
	await PhysicsTicks.run(self, 2)
	assert_int(_arrows.size()).is_equal(2)


func test_the_guard_lowers_the_bow_and_keeps_the_arrow() -> void:
	await _aim(40)
	_player.input.block_held = true
	await PhysicsTicks.run(self, 3)
	_player.input.block_held = false
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 10)
	assert_int(_arrows.size()).is_equal(0)
	assert_int(_player.shooter.quiver.count(_player.shooter.quiver.current())).is_equal(8)


func test_an_empty_quiver_shoots_nothing() -> void:
	var quiver := _player.shooter.quiver
	for i in 12:
		quiver.take()
	await _aim(40)
	assert_float(_bow().draw).is_equal(0.0)
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 3)
	assert_int(_arrows.size()).is_equal(0)


func test_with_the_other_weapon_in_hand_the_same_key_is_the_sling() -> void:
	_player.equip(1)
	await _aim(80)
	_player.input.sling_held = false
	await PhysicsTicks.run(self, 2)
	assert_int(_arrows.size()).is_equal(1)
	assert_object(_arrows[0].ammo).is_same(_player.pouch.current())


func test_an_arrow_stands_where_it_struck_and_comes_back() -> void:
	var quiver := _player.shooter.quiver
	var shot := SlingStone.create(
		_player, _player.shooter.aimed_attack, Vector3.DOWN, 57.0, quiver.take()
	)
	shot.quiver = quiver
	_player.get_parent().add_child(shot)
	shot.global_position = _player.global_position + Vector3(4.0, 3.0, 0.0)
	await PhysicsTicks.run(self, 8)
	assert_bool(is_instance_valid(shot)).is_false()
	var spent := _runner.scene().find_children("*", "SpentArrow", true, false)
	assert_int(spent.size()).is_equal(1)
	assert_int(quiver.count(quiver.kinds[0])).is_equal(7)
	_player.global_position = (spent[0] as Node3D).global_position
	await PhysicsTicks.run(self, 3)
	assert_int(quiver.count(quiver.kinds[0])).is_equal(8)


func _aim(ticks: int) -> void:
	_player.input.sling_pressed = true
	_player.input.sling_held = true
	await PhysicsTicks.run(self, ticks)
	await await_idle_frame()


func _bow() -> BowVisual:
	for node in _player.find_children("*", "Node3D", true, false):
		if node is BowVisual and (node as Node3D).is_visible_in_tree():
			return node
	return null


func _quiver_arrows() -> int:
	return (
		_player
		. find_children("QuiverArrow*", "MeshInstance3D", true, false)
		. filter(func(n: Node) -> bool: return (n as Node3D).visible)
		. size()
	)
