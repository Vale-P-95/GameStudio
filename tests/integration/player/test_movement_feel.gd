extends GdUnitTestSuite

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player
var _animator: PlayerAnimator


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_animator = _runner.find_child("PlayerAnimator")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	await PhysicsTicks.run(self, 20)


func after_test() -> void:
	OldWren.restore()


## Same test scene again, on the body that still has the paused moves.
func _reload_as_old_wren() -> void:
	_runner.scene().free()
	OldWren.use()
	await before_test()


func test_reversing_a_sprint_skids_then_turns() -> void:
	# The realistic Wren has no skid yet: she turns while she keeps moving.
	await _sprint_and_reverse()
	assert_int(_player.state).is_equal(Player.State.MOVE)
	# PAUSED MOVE: bring back to the realistic Wren when her skid exists.
	await _reload_as_old_wren()
	await _sprint_and_reverse()
	assert_int(_player.state).is_equal(Player.State.SKID)
	await PhysicsTicks.run(self, 20)
	assert_int(_player.state).is_equal(Player.State.MOVE)
	assert_float(_player.velocity.x).is_less(0.0)


func _sprint_and_reverse() -> void:
	_player.camera_rig.yaw = 0.0
	_player.input.sprint = true
	_player.input.move = Vector2(1, 0)
	await PhysicsTicks.run(self, 50)
	_player.input.move = Vector2(-1, 0)
	await PhysicsTicks.run(self, 2)


func test_walking_turn_does_not_skid() -> void:
	_player.camera_rig.yaw = 0.0
	_player.input.move = Vector2(1, 0)
	await PhysicsTicks.run(self, 40)
	_player.input.move = Vector2(-1, 0)
	await PhysicsTicks.run(self, 3)
	assert_int(_player.state).is_equal(Player.State.MOVE)


func test_jump_lands_with_a_signal() -> void:
	var state := {"landed": false}
	_player.landed.connect(func(_speed: float) -> void: state.landed = true)
	_player.input.jump_pressed = true
	await PhysicsTicks.run(self, 90)
	assert_bool(state.landed).is_true()


func test_body_follows_dodge_and_attack() -> void:
	# PAUSED MOVE (old clips and pole): bring back to the realistic Wren when she has it.
	await _reload_as_old_wren()
	_player.input.dodge_pressed = true
	await PhysicsTicks.run(self, 2)
	assert_str(String(_animator.current)).is_equal("roll")
	# Past the roll and its dodge-attack window, so the light is a plain thrust.
	var wait := _player.stats.roll_time + _player.stats.dodge_attack_window
	await PhysicsTicks.run(self, ceili(wait * 60.0) + 4)
	_player.input.attack_light_pressed = true
	await PhysicsTicks.run(self, 2)
	# The first pole light is a thrust (PR C moveset).
	assert_str(String(_animator.current)).is_equal("thrust")


func test_pole_rides_in_the_hand() -> void:
	# PAUSED MOVE (the pole): bring back to the realistic Wren when she has it.
	await _reload_as_old_wren()
	assert_str(String(_player.weapon_pivot.get_parent().name)).is_equal("PoleSocket")


func test_sprint_is_free_out_of_combat() -> void:
	var before := _player.stamina.current
	_player.input.sprint = true
	_player.input.move = Vector2(1, 0)
	await PhysicsTicks.run(self, 30)
	assert_bool(_player.is_in_combat()).is_false()
	assert_float(_player.stamina.current).is_equal(before)


func test_sprint_costs_stamina_once_a_creature_spots_wren() -> void:
	var creature: Creature = _runner.find_child("Hodag")
	creature.bt_player.blackboard.set_var(&"target", _player)
	var before := _player.stamina.current
	_player.input.sprint = true
	_player.input.move = Vector2(1, 0)
	await PhysicsTicks.run(self, 30)
	assert_bool(_player.is_in_combat()).is_true()
	assert_float(_player.stamina.current).is_less(before)
