extends GdUnitTestSuite
## Blade family (design/mechanics/armi-oggetti-valuta.md, section 4): numbers
## of the catalogue and the two blades that use them.

const W := "res://src/resources/weapons/"

var _blade: WeaponFamily
var _serpent: Weapon
var _sickle: Weapon


func before_test() -> void:
	_blade = load(W + "families/blade.tres")
	_serpent = load(W + "serpent_blade.tres")
	_sickle = load(W + "reed_sickle.tres")


func test_both_blades_are_valid() -> void:
	for weapon: Weapon in [_serpent, _sickle]:
		assert_array(weapon.validate()).override_failure_message(weapon.display_name).is_empty()
		assert_str(String(weapon.family.id)).is_equal("blade")


func test_chain_and_stamina_match_the_catalogue() -> void:
	assert_int(_blade.light_moves.size()).is_equal(4)
	assert_float(_blade.base_stamina_cost).is_equal(8.0)
	for move in _blade.light_moves:
		assert_float(move.stamina_cost).is_equal(1.0)


func test_fourth_hit_of_the_chain_deals_a_fifth_more() -> void:
	for i in 3:
		assert_float(_blade.light_moves[i].damage).is_equal(1.0)
	assert_float(_blade.light_moves[3].damage).is_equal_approx(1.2, 0.001)


func test_blade_chain_is_quicker_and_shorter_than_the_pole() -> void:
	var pole: WeaponFamily = load(W + "families/pole.tres")
	var blade_total := 0.0
	var pole_total := 0.0
	for i in pole.light_moves.size():
		var blade_move := _blade.light_moves[i]
		var pole_move := pole.light_moves[i]
		var seconds := _length(blade_move) / blade_move.tempo
		blade_total += seconds
		pole_total += _length(pole_move)
		# The opening cut follows the approved reference video closely, so it
		# alone is a little slower than the pole's: the chain as a whole is not.
		if i > 0:
			assert_float(seconds).is_less(_length(pole_move))
		assert_float(blade_move.reach).is_less(pole_move.reach)
	assert_float(blade_total).is_less(pole_total)


func test_every_special_move_is_filled_in() -> void:
	for move: AttackData in [
		_blade.heavy_move,
		_blade.heavy_followup_move,
		_blade.running_move,
		_blade.air_move,
		_blade.dodge_move,
		_blade.counter_move,
		_blade.page_strike_move,
	]:
		assert_object(move).is_not_null()
	assert_bool(_blade.heavy_move.hit_centered).is_true()
	assert_bool(_blade.page_strike_move.page_strike).is_true()


func test_serpent_blade_hits_harder_than_the_sickle() -> void:
	var serpent := _serpent.compute_stats()
	var sickle := _sickle.compute_stats()
	assert_float(serpent.damage).is_equal(12.0)
	assert_float(sickle.damage).is_equal(9.0)
	assert_float(serpent.stamina_cost).is_equal_approx(8.0 * 0.9, 0.001)


func test_stock_parts_show_the_hero_model() -> void:
	for weapon: Weapon in [_serpent, _sickle]:
		assert_object(weapon.hero_scene).is_not_null()
		assert_object(weapon.head).is_same(weapon.hero_head)
		assert_object(weapon.haft).is_same(weapon.hero_haft)
		assert_object(weapon.binding).is_same(weapon.hero_binding)


func test_trail_stops_at_the_tip_of_each_blade() -> void:
	assert_vector(_serpent.get_trail_span()).is_equal(_blade.trail_span)
	assert_float(_sickle.get_trail_span().y).is_less(_serpent.get_trail_span().y)
	assert_float(_serpent.get_trail_span().y).is_less(0.95)


func _length(move: AttackData) -> float:
	return move.windup + move.active + move.recovery
