extends GdUnitTestSuite
## Blades in play: the test range that carries them, the four-hit chain and
## the circular heavy. The shared starting loadout must stay as it is (D-023).

const BLADE_RANGE := "res://src/levels/test_range/blade_range.tscn"
const PLAYER_STATS := "res://src/resources/player/player_stats.tres"

var _runner: GdUnitSceneRunner
var _player: Player


func before_test() -> void:
	_runner = scene_runner(BLADE_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_player.camera_rig.yaw = 0.0
	await PhysicsTicks.run(self, 20)


func test_range_carries_the_two_blades_only_here() -> void:
	assert_str(_player.current_weapon().display_name).is_equal("Serpent blade")
	_player.equip(1)
	assert_str(_player.current_weapon().display_name).is_equal("Reed sickle")
	var shared: PlayerStats = load(PLAYER_STATS)
	for weapon in shared.melee_weapons:
		assert_str(String(weapon.family.id)).is_not_equal("blade")


func test_repeated_lights_run_the_whole_four_hit_chain() -> void:
	var seen: Array[StringName] = []
	for i in 150:
		_player.input.attack_light_pressed = true
		await PhysicsTicks.run(self, 1)
		if _player.state == Player.State.ATTACK and not seen.has(_player._attack.id):
			seen.append(_player._attack.id)
		if seen.size() == 4:
			break
	assert_array(seen).is_equal(
		[&"blade_light_1", &"blade_light_2", &"blade_light_3", &"blade_light_4"]
	)


func test_heavy_is_a_sweep_around_wren() -> void:
	_player.weapon_drawn = true  # a sheathed blade makes the blow wait for the draw
	await PhysicsTicks.run(self, 70)
	_player.input.attack_heavy_pressed = true
	await PhysicsTicks.run(self, 4)
	assert_object(_player._attack).is_same(_player._heavy_attack)
	assert_bool(_player._attack.hit_centered).is_true()
	assert_str(String(PlayerAnimator.attack_state(_player._attack.anim, &"blade"))).is_equal(
		"blade_spin"
	)


func test_plain_cut_plays_the_blade_clip() -> void:
	(
		assert_str(String(PlayerAnimator.attack_state(_player._light_attacks[0].anim, &"blade")))
		. is_equal("blade_attack")
	)


func test_light_chain_mixes_cuts_and_a_full_turn() -> void:
	var states: Array[String] = []
	for move in _player._light_attacks:
		states.append(String(PlayerAnimator.attack_state(move.anim, &"blade")))
	assert_array(states).is_equal(["blade_attack", "blade_backhand", "blade_cleave", "blade_spin"])


func test_closing_turn_lasts_long_enough_to_read() -> void:
	assert_float(_player._light_attacks[3].total_time()).is_greater_equal(0.9)
