extends GdUnitTestSuite
## The body's answer to a blow and the tell that gathers before one.

const KAPPA := "res://src/gameplay/creatures/kappa/kappa.tscn"

var _creature: Creature
var _reaction: HitReaction


func before_test() -> void:
	_creature = auto_free((load(KAPPA) as PackedScene).instantiate())
	add_child(_creature)
	_creature.bt_player.set_active(false)
	_reaction = _creature.find_children("*", "HitReaction", true, false)[0]


func _blow(heavy: bool) -> DamageInfo:
	var info := DamageInfo.new()
	info.direction = Vector3.BACK
	info.heavy = heavy
	info.hitstop = 0.08
	return info


func test_a_blow_marks_the_air_and_the_body_settles_where_it_was() -> void:
	var model: Node3D = _creature.visual.get_node("Model")
	var rest := model.transform
	_reaction.hit(_blow(true))
	assert_int(_reaction.fx.live_marks()).is_equal(1)
	assert_float(_reaction.flash).is_equal(1.0)
	await PhysicsTicks.run(self, 4)
	assert_bool(model.transform.is_equal_approx(rest)).is_false()
	await PhysicsTicks.run(self, 120)
	assert_float(model.rotation.x).is_equal_approx(rest.basis.get_euler().x, 0.01)
	assert_float(model.position.distance_to(rest.origin)).is_less(0.005)


func test_the_outline_gathers_light_through_the_windup() -> void:
	var attack: AttackData = load("res://src/resources/attacks/kappa_shove.tres")
	assert_bool(_creature.start_attack(attack)).is_true()
	await PhysicsTicks.run(self, 6)
	var early := _reaction.charge
	await PhysicsTicks.run(self, 12)
	assert_float(_reaction.charge).is_greater(early)
	assert_float(_creature.strike_in).is_greater(0.0)


func test_each_creature_throws_off_what_it_is_made_of() -> void:
	assert_int(_creature.data.surface).is_equal(CreatureData.Surface.SHELL)
