extends GdUnitTestSuite
## Getting back up near the fight (I-158).

const PLAYER := "res://src/gameplay/player/player.tscn"


func _at(x: float) -> Transform3D:
	return Transform3D(Basis.IDENTITY, Vector3(x, 0, 0))


func test_the_spot_is_the_ground_before_the_fight() -> void:
	var restart := FightRestart.new()
	restart.track(_at(1.0), true, false, 1.0)
	restart.track(_at(2.0), true, false, 1.0)
	restart.track(_at(3.0), true, false, 1.0)
	restart.track(_at(4.0), true, true, 1.0)
	restart.track(_at(9.0), true, true, 1.0)
	assert_float(restart.point_or(_at(0.0)).origin.x).is_equal(2.0)


func test_out_of_a_fight_the_spawn_is_used() -> void:
	var restart := FightRestart.new()
	restart.track(_at(1.0), true, false, 1.0)
	restart.track(_at(2.0), true, true, 1.0)
	restart.track(_at(3.0), true, false, 1.0)
	assert_float(restart.point_or(_at(0.0)).origin.x).is_equal(0.0)


func test_jump_skips_the_wait_and_the_veil_brings_her_back() -> void:
	var player: Player = (load(PLAYER) as PackedScene).instantiate()
	auto_free(player)
	add_child(player)
	player.read_device_input = false
	await PhysicsTicks.run(self, 2)
	player.health.spend(player.health.max_health)
	assert_int(player.state).is_equal(Player.State.DEAD)
	await PhysicsTicks.run(self, ceili(player.stats.respawn_skip_after * 60.0) + 2)
	player.input.jump_pressed = true
	await PhysicsTicks.run(self, 1)
	player.input.jump_pressed = false
	await get_tree().create_timer(1.6).timeout
	assert_int(player.state).is_equal(Player.State.MOVE)
	assert_float(player.health.current).is_equal(player.health.max_health)
