extends GdUnitTestSuite

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	await PhysicsTicks.run(self, 5)


func test_active_weapon_model_rides_in_the_hand() -> void:
	var models := _player.weapon_pivot.get_children().filter(
		func(n: Node) -> bool: return n.is_in_group(WeaponVisual.GROUP)
	)
	assert_int(models.size()).is_equal(1)
	assert_bool(_player.weapon_pivot.get_node("PoleMesh").visible).is_false()


func test_switching_moves_the_other_pole_to_the_back() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var back := rig.slot(rig.back_bone)
	var first: String = back.get_child(0).name
	_player.input.switch_weapon_pressed = true
	await PhysicsTicks.run(self, 3)
	assert_str(String(back.get_child(back.get_child_count() - 1).name)).is_not_equal(first)
