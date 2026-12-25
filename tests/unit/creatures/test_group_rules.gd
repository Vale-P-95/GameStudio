extends GdUnitTestSuite
## Who attacks next in a fight with more than one creature
## (design/mechanics/scontri-di-gruppo.md).

const WaitTurn := preload("res://src/gameplay/creatures/tasks/bt_wait_turn.gd")
const FIGHTERS: Array = [
	["hodag"], ["kappa"], ["mapinguari"], ["sasabonsam"], ["tarantasio"], ["humbaba"]
]


func _rules() -> GroupRules:
	return load(GroupRules.PATH)


func test_one_attacker_in_the_first_three_lands_and_two_from_the_fourth() -> void:
	for land: String in ["", "stillmere", "cedar_deep", "hollow_plains"]:
		assert_int(_rules().limit_for(land)).override_failure_message(land).is_equal(1)
	for land: String in ["eight_vales", "narrows", "floe", "scrivenhold"]:
		assert_int(_rules().limit_for(land)).override_failure_message(land).is_equal(2)


func test_the_creature_on_screen_goes_before_the_hidden_one() -> void:
	var seen := _rules().claim(true, 6.0, 6.0, false, 1.0, false)
	var hidden := _rules().claim(false, 6.0, 6.0, false, 1.0, false)
	assert_float(seen).is_greater(hidden)


func test_a_struck_creature_goes_before_a_patient_one() -> void:
	var struck := _rules().claim(true, 6.0, 6.0, true, 0.5, false)
	var patient := _rules().claim(true, 6.0, 6.0, false, 4.0, false)
	assert_float(struck).is_greater(patient)


func test_waiting_long_enough_beats_being_out_of_the_screen() -> void:
	var forgotten := _rules().claim(false, 9.0, 6.0, false, 12.0, false)
	var fresh := _rules().claim(true, 3.0, 6.0, false, 1.0, true)
	assert_float(forgotten).is_greater(fresh)


# gdlint: disable=unused-argument
func test_every_fighter_has_its_own_temper(id: String, test_parameters := FIGHTERS) -> void:
	var data: CreatureData = load("res://src/resources/creatures/%s.tres" % id)
	assert_object(data.group_temper).is_not_null()
	assert_float(data.group_temper.near).is_less(data.group_temper.ring)
	assert_float(data.group_temper.ring).is_less(data.leash_range)


func test_the_ring_goes_round_at_its_radius() -> void:
	var centre := Vector3(3, 0, -2)
	var at := centre + Vector3(0, 1, 9)
	for side: float in [-1.0, 1.0]:
		var goal: Vector3 = WaitTurn.ring_point(centre, at, 5.0, side)
		assert_float(Vector2(goal.x - centre.x, goal.z - centre.z).length()).is_equal_approx(
			5.0, 0.001
		)
		assert_float(goal.y).is_equal(at.y)
		assert_float(signf(goal.x - centre.x)).is_equal(side)
