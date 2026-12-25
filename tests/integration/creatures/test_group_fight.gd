extends GdUnitTestSuite
## Several creatures against Wren (design/mechanics/scontri-di-gruppo.md): never more
## attacks together than the rules allow, and nobody stands in line.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"
const HODAG := "res://src/gameplay/creatures/hodag/hodag.tscn"
const STILL := 0.3

var _runner: GdUnitSceneRunner
var _player: Player
var _pack: Array[Creature] = []


func before_test() -> void:
	GameSession.onboarding.load_state({"first_parry": true, "first_defeat": true})
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	_runner.find_child("Hodag").queue_free()
	_runner.find_child("Kappa").queue_free()
	_player.global_position = Vector3(-22, 0.1, -20)
	_pack.clear()


func _add_hodags(count: int) -> void:
	for i in count:
		var hodag: Creature = (load(HODAG) as PackedScene).instantiate()
		hodag.position = _player.global_position + Vector3(6, 0, 0).rotated(Vector3.UP, TAU * i / 3)
		_runner.scene().add_child(hodag)
		hodag.rng.seed = i + 1
		hodag.bt_player.blackboard.set_var(&"target", _player)
		_pack.append(hodag)
	await PhysicsTicks.run(self, 2)


func _attacking() -> int:
	return _pack.filter(func(c: Creature) -> bool: return AttackTurns.threatens(c)).size()


func test_three_hodags_attack_one_at_a_time_and_all_get_a_turn() -> void:
	await _add_hodags(3)
	var most := 0
	var attackers := {}
	for tick in 60 * 25:
		_player.health.reset()
		await get_tree().physics_frame
		most = maxi(most, _attacking())
		for hodag in _pack:
			if hodag.is_attacking():
				attackers[hodag] = true
	assert_int(most).is_equal(1)
	assert_int(attackers.size()).is_equal(3)


func test_who_waits_keeps_moving() -> void:
	await _add_hodags(3)
	var waiting := 0
	var moving := 0
	for tick in 60 * 15:
		_player.health.reset()
		await get_tree().physics_frame
		for hodag in _pack:
			if tick > 90 and not hodag.is_attacking():
				waiting += 1
				moving += int(Vector2(hodag.velocity.x, hodag.velocity.z).length() > STILL)
	assert_float(float(moving) / waiting).is_greater(0.4)


func test_a_stunned_attacker_gives_its_turn_back() -> void:
	await _add_hodags(2)
	var first: Creature = null
	for tick in 60 * 8:
		_player.health.reset()
		await get_tree().physics_frame
		for hodag in _pack:
			if hodag.is_attacking():
				first = hodag
		if first != null:
			break
	assert_object(first).is_not_null()
	first.resolve.damage_posture(first.data.max_poise + 1.0)
	var other := _pack[0] if _pack[1] == first else _pack[1]
	var struck := {"yes": false}
	other.attack_started.connect(func(_a: AttackData) -> void: struck.yes = true)
	for tick in 60 * 6:
		_player.health.reset()
		await get_tree().physics_frame
	assert_bool(struck.yes).is_true()


func test_a_lone_hodag_never_waits() -> void:
	await _add_hodags(1)
	var turns := AttackTurns.around(_player, _pack[0])
	assert_bool(turns.ask(_pack[0], -10.0)).is_true()
	assert_int(turns.limit).is_equal(1)
