extends GdUnitTestSuite
## Low sweeps are jumped over (piano del combattimento, B1).

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	await PhysicsTicks.run(self, 20)


func _sweep() -> DamageInfo:
	var info := DamageInfo.new()
	info.amount = 10.0
	info.jumpable = true
	info.parryable = false
	info.direction = -_player.facing()
	return info


func test_on_the_ground_the_sweep_hits() -> void:
	assert_bool(_player.filter_hit(_sweep())).is_true()


func test_in_the_air_the_sweep_passes_under() -> void:
	_player.input.jump_pressed = true
	await PhysicsTicks.run(self, 8)
	assert_bool(_player.is_on_floor()).is_false()
	assert_bool(_player.filter_hit(_sweep())).is_false()
	assert_bool(_player.is_perfect_window_open()).is_false()


func test_the_tail_sweep_shows_a_ground_line_while_it_winds_up() -> void:
	var hodag: Creature = _runner.find_child("Hodag")
	hodag.bt_player.active = false
	var sweep: AttackData = load("res://src/resources/attacks/t_tail_sweep.tres")
	assert_bool(sweep.jumpable).is_true()
	assert_bool(hodag.start_attack(sweep)).is_true()
	await PhysicsTicks.run(self, 2)
	var mark: LowSweepMark = hodag.get_node("LowSweepMark")
	assert_bool(mark.visible).is_true()
	await PhysicsTicks.run(self, ceili(sweep.windup * 60.0) + 4)
	await get_tree().process_frame
	assert_bool(mark.visible).is_false()
