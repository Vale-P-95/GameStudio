extends GdUnitTestSuite
## A fight is not one attack over and over (design/mechanics/incontri-e-bestiario.md, "Poi").

const CREATURES: Array = [["hodag"], ["kappa"], ["tarantasio"], ["mapinguari"], ["humbaba"]]
const TURNS := 200
const DRAWS_SEED := 7


func _data(id: String) -> CreatureData:
	return load("res://src/resources/creatures/%s.tres" % id) as CreatureData


# gdlint: disable=unused-argument
func test_every_chain_leads_to_an_attack_of_the_same_creature(
	id: String, test_parameters := CREATURES
) -> void:
	for attack in _data(id).attacks:
		for next in attack.follow_ups:
			var chained := _data(id).get_attack(next)
			assert_object(chained).is_not_null()
			assert_str(String(next)).is_not_equal(String(attack.id))


func test_tarantasio_uses_all_the_moves_of_each_phase() -> void:
	var data := _data("tarantasio")
	var rng := RandomNumberGenerator.new()
	rng.seed = DRAWS_SEED
	for phase: int in [1, 2, 3]:
		var used := {}
		var cooldowns := {}
		var last: AttackData = null
		var repeats := 0
		for turn in TURNS:
			var attack := AttackSelector.next(
				data.attacks,
				9.0,
				phase,
				cooldowns,
				last,
				data.follow_chance,
				rng.randf(),
				rng.randf()
			)
			repeats += int(attack == last)
			for id: StringName in cooldowns:
				cooldowns[id] -= attack.total_time() + 0.9
			cooldowns[attack.id] = attack.cooldown
			used[attack.id] = int(used.get(attack.id, 0)) + 1
			last = attack
		# Only when the others are resting.
		assert_int(repeats).is_less(TURNS * 15 / 100)
		assert_int(used.size()).is_equal(3)
		for id: StringName in used:
			assert_int(used[id]).is_between(TURNS / 20, TURNS * 6 / 10)
