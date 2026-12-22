extends GdUnitTestSuite
## Herb remedy and snare (design/mechanics/armi-oggetti-valuta.md, section 7).

const TOOLS_RANGE := "res://src/levels/test_range/tools_range.tscn"
const REMEDY := 0
const SNARE := 1
const BANDAGE := 3

var _runner: GdUnitSceneRunner
var _player: Player
var _hodag: Creature
var _kappa: Creature


func before_test() -> void:
	_runner = scene_runner(TOOLS_RANGE)
	_player = _runner.find_child("Player")
	_hodag = _runner.find_child("Hodag")
	_kappa = _runner.find_child("Kappa")
	_player.read_device_input = false
	_runner.find_child("CombatFeedback").enable_hitstop = false
	await PhysicsTicks.run(self, 20)


func _use(slot: int) -> void:
	_player.input.tool_pressed = slot
	await PhysicsTicks.run(self, _ticks(_player.belt.tool_at(slot).gesture_time))


func _ticks(seconds: float) -> int:
	return ceili(seconds * 60.0) + 3


func _snare_under(creature: Creature) -> Snare:
	var snare := Snare.create(_player.belt.tool_at(SNARE))
	_runner.scene().add_child(snare)
	snare.global_position = creature.global_position
	return snare


func test_remedy_gives_back_forty_percent_over_eight_seconds() -> void:
	_player.health.current = 20.0
	await _use(REMEDY)
	assert_int(_player.belt.charges(REMEDY)).is_equal(1)
	await PhysicsTicks.run(self, 240)
	assert_float(_player.health.current).is_between(35.0, 45.0)
	assert_bool(_player.tools.is_healing()).is_true()
	await PhysicsTicks.run(self, 250)
	assert_float(_player.health.current).is_equal_approx(60.0, 0.5)
	assert_bool(_player.tools.is_healing()).is_false()


func test_a_bandage_does_not_cancel_the_remedy() -> void:
	_player.health.current = 10.0
	await _use(REMEDY)
	await _use(BANDAGE)
	await PhysicsTicks.run(self, _ticks(8.0))
	var bandage := _player.belt.tool_at(BANDAGE)
	assert_float(_player.health.current).is_equal_approx(50.0 + bandage.amount, 0.5)


func test_wren_lays_the_snare_at_her_feet() -> void:
	_player.global_position = Vector3(0.0, 0.1, 9.0)
	await _use(SNARE)
	var snares := _runner.scene().get_tree().get_nodes_in_group(Snare.GROUP)
	assert_int(snares.size()).is_equal(1)
	assert_float(snares[0].global_position.distance_to(_player.global_position)).is_less(2.0)
	assert_int(_player.belt.charges(SNARE)).is_equal(0)


func test_a_small_creature_is_held_for_three_seconds_then_free() -> void:
	var snare := _snare_under(_kappa)
	await PhysicsTicks.run(self, 2)
	assert_bool(_kappa.resolve.is_held()).is_true()
	assert_bool(_kappa.resolve.is_stunned()).is_false()
	assert_bool(_kappa.start_attack(AttackData.new())).is_false()
	await PhysicsTicks.run(self, 160)
	assert_bool(_kappa.resolve.is_held()).is_true()
	await PhysicsTicks.run(self, 30)
	assert_bool(_kappa.resolve.is_held()).is_false()
	assert_bool(is_instance_valid(snare)).is_false()


func test_a_large_creature_leaves_the_snare_set() -> void:
	_hodag.bt_player.active = false
	var snare := _snare_under(_hodag)
	await PhysicsTicks.run(self, 5)
	assert_bool(_hodag.resolve.is_held()).is_false()
	assert_bool(is_instance_valid(snare)).is_true()
