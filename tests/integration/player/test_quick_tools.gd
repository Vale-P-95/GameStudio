extends GdUnitTestSuite
## Quick tools (piano del moveset, PR F, mosse 28-31; I-51).

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"
const BAIT := 0
const SMOKE := 1
const CUCUMBER := 2
const BANDAGE := 3

var _runner: GdUnitSceneRunner
var _player: Player
var _hodag: Creature


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_hodag = _runner.find_child("Hodag")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	await PhysicsTicks.run(self, 20)


func _ticks(seconds: float) -> int:
	return ceili(seconds * 60.0) + 3


func test_bandage_gesture_takes_its_time_then_restores_ink() -> void:
	_player.health.current = 40.0
	_player.input.tool_pressed = BANDAGE
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.TOOL)
	assert_int(_player.belt.charges(BANDAGE)).is_equal(2)
	var bandage := _player.belt.tool_at(BANDAGE)
	await PhysicsTicks.run(self, _ticks(bandage.gesture_time + bandage.heal_time))
	assert_int(_player.state).is_equal(Player.State.MOVE)
	assert_float(_player.health.current).is_equal_approx(40.0 + bandage.amount, 0.5)


func test_dodge_cancels_the_gesture_and_gives_the_charge_back() -> void:
	_player.input.tool_pressed = BANDAGE
	await PhysicsTicks.run(self, 10)
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.DODGE)
	assert_int(_player.belt.charges(BANDAGE)).is_equal(3)
	assert_bool(_player.tools.is_healing()).is_false()


func test_a_hit_interrupts_the_gesture_and_the_charge_is_lost() -> void:
	_player.input.tool_pressed = BANDAGE
	await PhysicsTicks.run(self, 10)
	var info := DamageInfo.new()
	info.amount = 5.0
	_player.get_node("Hurtbox").receive_hit(info)
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.HURT)
	assert_int(_player.belt.charges(BANDAGE)).is_equal(2)
	assert_bool(_player.tools.is_healing()).is_false()


func test_bait_lures_a_creature_that_smells_it() -> void:
	_player.global_position = _hodag.global_position + Vector3(0, 0.1, 8.0)
	await PhysicsTicks.run(self, 2)
	_player.input.tool_pressed = BAIT
	await PhysicsTicks.run(self, _ticks(_player.belt.tool_at(BAIT).gesture_time) + 2)
	var baits := _runner.scene().get_tree().get_nodes_in_group(Bait.GROUP)
	assert_int(baits.size()).is_equal(1)
	assert_object(_hodag.target()).is_same(baits[0])


func test_smoke_hides_wren_from_creatures() -> void:
	assert_bool(_player.is_targetable_by_creatures()).is_true()
	_player.input.tool_pressed = SMOKE
	await PhysicsTicks.run(self, _ticks(_player.belt.tool_at(SMOKE).gesture_time))
	var cloud: SmokeCloud = _runner.scene().get_tree().get_nodes_in_group(SmokeCloud.GROUP)[0]
	_player.global_position = cloud.global_position + Vector3.UP * 0.1
	await PhysicsTicks.run(self, 2)
	assert_bool(_player.is_targetable_by_creatures()).is_false()


func test_cucumber_means_nothing_to_a_hodag() -> void:
	_player.global_position = _hodag.global_position + Vector3(0, 0.1, 2.0)
	_hodag.bt_player.active = false
	await PhysicsTicks.run(self, 2)
	var before := _hodag.resolve.resolve
	_player.input.tool_pressed = CUCUMBER
	await PhysicsTicks.run(self, _ticks(_player.belt.tool_at(CUCUMBER).gesture_time))
	assert_float(_hodag.resolve.resolve).is_equal(before)
	assert_int(_player.belt.charges(CUCUMBER)).is_equal(1)


func test_an_empty_slot_does_nothing() -> void:
	for i in 3:
		_player.belt.spend(CUCUMBER)
	_player.input.tool_pressed = CUCUMBER
	await PhysicsTicks.run(self, 2)
	assert_int(_player.state).is_equal(Player.State.MOVE)
