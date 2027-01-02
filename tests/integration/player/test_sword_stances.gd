extends GdUnitTestSuite
## Standing with the sword in hand (D-156): on guard after a blow or when danger is near, at ease
## otherwise, and back to the sheath only from there. The feet step, they do not slide.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"
const GUARD_TIME := 0.8
const SHEATHE_TIME := 0.5
## Toes this low are on the ground (m).
const ON_GROUND := 0.04

var _player: Player
var _wren: RealWren
var _toes: Dictionary[String, Vector3] = {}
var _slid := 0.0


func before_test() -> void:
	_player = scene_runner(TEST_RANGE).find_child("Player")
	_player.read_device_input = false
	_player.stats.sword_guard_time = GUARD_TIME
	_player.stats.sword_sheathe_time = SHEATHE_TIME
	_wren = _player.real_wren
	await PhysicsTicks.run(self, 20)


## Runs until the clip is `id`; false when it does not come in `most` ticks.
func _wait_clip(id: StringName, most: int) -> bool:
	for tick in most:
		if _wren.clip == id:
			return true
		await PhysicsTicks.run(self, 1)
	return false


func _strike() -> void:
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 1)
	_player.input.attack_light_pressed = false


func _watch_feet() -> void:
	_toes.clear()
	_slid = 0.0
	_wren.skeleton.skeleton_updated.connect(_measure_feet)


func _measure_feet() -> void:
	var skeleton := _wren.skeleton
	for side: String in ["L", "R"]:
		var bone := skeleton.find_bone("DEF-toe." + side)
		var at := (skeleton.global_transform * skeleton.get_bone_global_pose(bone)).origin
		var low := at.y - _player.global_position.y < ON_GROUND
		if low and _toes.has(side):
			_slid += Vector2(at.x - _toes[side].x, at.z - _toes[side].z).length()
		if low:
			_toes[side] = at
		else:
			_toes.erase(side)


func test_drawn_with_its_key_she_stands_at_ease_and_keeps_it_out() -> void:
	_player.weapon_drawn = true
	assert_bool(await _wait_clip(SwordStance.AT_EASE, 90)).is_true()
	await PhysicsTicks.run(self, 90)
	assert_bool(_player.weapon_drawn).is_true()


func test_after_a_blow_on_guard_then_at_ease_then_the_sheath() -> void:
	_player.weapon_drawn = true
	await PhysicsTicks.run(self, 80)
	await _strike()
	assert_bool(await _wait_clip(SwordStance.ON_GUARD, 90)).is_true()
	assert_bool(await _wait_clip(SwordStance.AT_EASE, 180)).is_true()
	assert_bool(_player.weapon_drawn).is_true()
	await PhysicsTicks.run(self, 40)
	assert_bool(_player.weapon_drawn).is_false()


func test_while_danger_is_near_she_stays_on_guard() -> void:
	_player.weapon_drawn = true
	await PhysicsTicks.run(self, 80)
	_wren.stance.alert = true
	assert_bool(await _wait_clip(SwordStance.ON_GUARD, 60)).is_true()
	await PhysicsTicks.run(self, 120)
	assert_str(String(_wren.clip)).is_equal(String(SwordStance.ON_GUARD))
	_wren.stance.alert = false
	assert_bool(await _wait_clip(SwordStance.AT_EASE, 120)).is_true()


func test_from_a_blow_to_the_guard_the_feet_do_not_slide() -> void:
	_player.weapon_drawn = true
	await PhysicsTicks.run(self, 80)
	await _strike()
	assert_bool(await _wait_clip(SwordStance.ON_GUARD, 90)).is_true()
	_watch_feet()
	await PhysicsTicks.run(self, 60)
	assert_float(_slid).is_less(0.03)


func test_sheathing_from_the_guard_the_feet_do_not_slide() -> void:
	_player.weapon_drawn = true
	_wren.stance.alert = true
	await PhysicsTicks.run(self, 150)
	_watch_feet()
	_player.weapon_drawn = false
	await PhysicsTicks.run(self, 90)
	assert_str(String(_wren.clip)).is_equal(String(SwordStance.AT_REST))
	assert_float(_slid).is_less(0.03)


func test_at_ease_the_left_hand_holds_the_sheath_and_on_guard_it_leaves_it() -> void:
	var hand := _wren.skeleton.get_node(^"SheathHand") as SheathHand
	_player.weapon_drawn = true
	assert_bool(await _wait_clip(SwordStance.AT_EASE, 90)).is_true()
	for tick in 60:
		await PhysicsTicks.run(self, 1)
		assert_float(hand.away).is_less(0.003)
	_wren.stance.alert = true
	assert_bool(await _wait_clip(SwordStance.ON_GUARD, 60)).is_true()
	assert_float(hand.away).is_greater(0.08)


func test_sheathing_from_at_ease_the_left_hand_stays_on_the_sheath_until_the_blade_is_in() -> void:
	var hand := _wren.skeleton.get_node(^"SheathHand") as SheathHand
	_player.weapon_drawn = true
	assert_bool(await _wait_clip(SwordStance.AT_EASE, 90)).is_true()
	await PhysicsTicks.run(self, 30)
	_player.weapon_drawn = false
	await PhysicsTicks.run(self, 1)
	var most := 0.0
	while _wren._hand_sword.visible:
		most = maxf(most, hand.away)
		await PhysicsTicks.run(self, 1)
	assert_float(most).is_less(0.003)
	await PhysicsTicks.run(self, 90)
	assert_float(hand.away).is_greater(0.05)
