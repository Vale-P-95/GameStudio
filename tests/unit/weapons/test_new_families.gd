extends GdUnitTestSuite
## Maul, flail, hook and line, twin tools and crossbow
## (design/mechanics/armi-oggetti-valuta.md, section 4).

const W := "res://src/resources/weapons/"
const WEAPONS := {
	"binder_mallet": &"maul",
	"threshing_flail": &"flail",
	"fishers_hook": &"hook",
	"grapnel_line": &"hook",
	"binder_awl": &"twin",
	"needle_cutter": &"twin",
	"hunting_crossbow": &"crossbow",
}


func _weapon(id: String) -> Weapon:
	return load(W + id + ".tres")


func _victim(size := CreatureData.Size.LARGE) -> ResolveComponent:
	var creature: Creature = auto_free(Creature.new())
	creature.data = CreatureData.new()
	creature.data.size = size
	var resolve := ResolveComponent.new()
	resolve.name = "ResolveComponent"
	creature.add_child(resolve)
	resolve.reset()
	return resolve


func _info(effect: StringName) -> DamageInfo:
	var info := DamageInfo.new()
	info.effect = effect
	info.amount = 10.0
	return info


func test_every_weapon_is_valid_and_builds_its_attacks() -> void:
	for id: String in WEAPONS:
		var weapon := _weapon(id)
		assert_array(weapon.validate()).override_failure_message(id).is_empty()
		assert_str(String(weapon.family.id)).is_equal(String(WEAPONS[id]))
		assert_bool(weapon.shows_hero()).override_failure_message(id).is_true()
		for move: AttackData in weapon.family.light_moves + [weapon.family.heavy_move]:
			assert_float(weapon.build_attack(move).damage).is_greater(0.0)


func test_chains_and_stamina_match_the_catalogue() -> void:
	var expected := {"maul": [2, 16.0], "flail": [3, 13.0], "hook": [3, 9.0], "twin": [5, 6.0]}
	expected["crossbow"] = [1, 0.0]
	for id: String in expected:
		var family: WeaponFamily = load(W + "families/" + id + ".tres")
		assert_int(family.light_moves.size()).override_failure_message(id).is_equal(expected[id][0])
		assert_float(family.base_stamina_cost).is_equal(expected[id][1])


func test_family_traits_are_in_the_moves() -> void:
	for move in _weapon("threshing_flail").family.light_moves:
		assert_int(move.parts_per_target).is_equal(2)
	for move in _weapon("binder_awl").family.light_moves:
		assert_float(move.part_bonus).is_equal(1.5)
	assert_float(_weapon("binder_mallet").family.light_moves[0].poise_damage).is_equal(1.5)
	var cast := _weapon("fishers_hook").build_attack(_weapon("fishers_hook").family.heavy_move)
	assert_float(cast.reach).is_equal_approx(8.0, 0.1)


func test_drop_knocks_down_a_large_creature_with_low_posture() -> void:
	var victim := _victim()
	victim.poise = victim.max_poise * 0.25
	var info := _info(&"drop")
	WeaponEffects.before_hit(info, victim)
	victim.apply_damage(info)
	assert_bool(victim.is_stunned()).is_true()


func test_drop_leaves_a_steady_or_small_creature_standing() -> void:
	for victim: ResolveComponent in [_victim(), _victim(CreatureData.Size.SMALL)]:
		if (victim.get_parent() as Creature).data.size == CreatureData.Size.SMALL:
			victim.poise = victim.max_poise * 0.25
		var info := _info(&"drop")
		WeaponEffects.before_hit(info, victim)
		assert_float(info.poise_damage).is_equal(0.0)


func test_stitch_holds_the_posture_down_for_two_seconds() -> void:
	var victim := _victim()
	victim.damage_posture(20.0)
	var low := victim.poise
	WeaponEffects.after_hit(_info(&"stitch"), victim)
	victim.tick(1.9)
	assert_float(victim.poise).is_equal(low)
	victim.tick(0.2)
	victim.tick(0.5)
	assert_float(victim.poise).is_greater(low)


func test_heavy_bolt_ignores_twenty_defence_on_a_standing_part_only() -> void:
	var victim := _victim()
	victim.defense = 30.0
	var info := _info(&"")
	info.defense_pierce = 20.0
	var body := victim.damage_for(info)
	info.weak_point = true
	assert_float(victim.damage_for(info)).is_greater(body)


func test_barbed_bolts_pin_and_hunting_bolts_do_not_run_out() -> void:
	var family: WeaponFamily = load(W + "families/crossbow.tres")
	assert_bool(family.ammo[0].is_limited()).is_false()
	assert_str(String(family.ammo[1].effect)).is_equal("pin")
