extends GdUnitTestSuite
## A swing that reaches two parts of the same creature (the blade's Sweep,
## design/mechanics/armi-oggetti-valuta.md, section 4).

var _resolve: ResolveComponent
var _receiver: Node
var _hitbox: Hitbox


func before_test() -> void:
	_receiver = auto_free(Node.new())
	add_child(_receiver)
	_resolve = auto_free(ResolveComponent.new())
	_resolve.max_resolve = 100.0
	_resolve.skin = CombatTypes.SkinType.SOFT
	_resolve.defense = 0.0
	add_child(_resolve)
	_resolve.reset()
	_hitbox = auto_free(Hitbox.new())
	add_child(_hitbox)


func _part(ranged_only := false) -> Hurtbox:
	var part: BreakablePart = auto_free(BreakablePart.new())
	part.max_hp = 40.0
	part.resolve = _resolve
	part.ranged_only = ranged_only
	add_child(part)
	return _hurtbox(part)


func _hurtbox(damageable: Node) -> Hurtbox:
	var hurtbox: Hurtbox = auto_free(Hurtbox.new())
	hurtbox.damageable = damageable
	hurtbox.receiver = _receiver
	add_child(hurtbox)
	return hurtbox


## One swing over `hurtboxes`, twice, as two physics ticks would do.
func _swing(parts_per_target: int, hurtboxes: Array[Hurtbox]) -> void:
	var attack := AttackData.new()
	attack.damage = 10.0
	attack.parts_per_target = parts_per_target
	_hitbox.activate(attack)
	for i in 2:
		for hurtbox in hurtboxes:
			_hitbox._try_hit(hurtbox)


func _hp(hurtbox: Hurtbox) -> float:
	return (hurtbox.damageable as BreakablePart).hp


func test_a_normal_swing_hurts_one_part() -> void:
	var a := _part()
	var b := _part()
	_swing(1, [a, b])
	assert_float(_hp(a)).is_equal(30.0)
	assert_float(_hp(b)).is_equal(40.0)


func test_a_sweep_hurts_two_parts_once_each_and_not_a_third() -> void:
	var a := _part()
	var b := _part()
	var c := _part()
	_swing(2, [a, b, c])
	assert_float(_hp(a)).is_equal(30.0)
	assert_float(_hp(b)).is_equal(30.0)
	assert_float(_hp(c)).is_equal(40.0)


func test_a_sweep_lowers_resolve_once() -> void:
	_swing(1, [_part()])
	var one_hit := 100.0 - _resolve.resolve
	_resolve.reset()
	_swing(2, [_part(), _part()])
	assert_float(100.0 - _resolve.resolve).is_equal_approx(one_hit, 0.001)


func test_a_part_only_stones_can_hurt_does_not_use_up_the_sweep() -> void:
	var body := _hurtbox(_resolve)
	var sac := _part(true)
	var tail := _part()
	_swing(2, [body, sac, tail])
	assert_float(_hp(sac)).is_equal(40.0)
	assert_float(_hp(tail)).is_equal(30.0)


func test_the_blade_sweep_reaches_two_parts() -> void:
	var blade: WeaponFamily = load("res://src/resources/weapons/families/blade.tres")
	assert_int(blade.heavy_move.parts_per_target).is_equal(2)
	for move in blade.light_moves:
		assert_int(move.parts_per_target).is_equal(1)
