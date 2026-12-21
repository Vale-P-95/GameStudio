extends GdUnitTestSuite

const W := "res://src/resources/weapons/"

var _pole: WeaponFamily
var _sling: WeaponFamily
var _cap: WeaponPart
var _hook: WeaponPart
var _ash: WeaponPart
var _cord: WeaponPart
var _spine: Graft


func before_test() -> void:
	_pole = load(W + "families/pole.tres")
	_sling = load(W + "families/sling.tres")
	_cap = load(W + "parts/head_iron_cap.tres")
	_hook = load(W + "parts/head_billhook.tres")
	_ash = load(W + "parts/haft_ash_pole.tres")
	_cord = load(W + "parts/binding_waxed_cord.tres")
	_spine = load(W + "grafts/graft_hodag_spine.tres")


func _bench_with_basics() -> WeaponBench:
	var bench := WeaponBench.new()
	for part: Resource in [_cap, _hook, _ash, _cord, _spine]:
		bench.add(part)
	return bench


func test_build_consumes_parts_atomically() -> void:
	var bench := _bench_with_basics()
	var grafts: Array[Graft] = [_spine]
	var weapon := bench.build("Test pole", _pole, _cap, _ash, _cord, grafts)
	assert_object(weapon).is_not_null()
	assert_int(bench.count_of(&"head_iron_cap")).is_equal(0)
	assert_int(bench.count_of(&"haft_ash_pole")).is_equal(0)
	assert_int(bench.count_of(&"graft_hodag_spine")).is_equal(0)
	assert_int(bench.count_of(&"head_billhook")).is_equal(1)


func test_failed_build_consumes_nothing() -> void:
	var bench := _bench_with_basics()
	var two: Array[Graft] = [_spine, _spine]
	assert_object(bench.build("Greedy", _pole, _cap, _ash, _cord, two)).is_null()
	assert_str(bench.last_error).contains("graft_hodag_spine")
	assert_int(bench.count_of(&"head_iron_cap")).is_equal(1)
	assert_int(bench.count_of(&"graft_hodag_spine")).is_equal(1)


func test_build_rejects_wrong_family_and_slot() -> void:
	var bench := _bench_with_basics()
	assert_object(bench.build("Odd", _sling, _cap, _ash, _cord)).is_null()
	assert_object(bench.build("Odd", _pole, _ash, _cap, _cord)).is_null()
	assert_int(bench.count_of(&"head_iron_cap")).is_equal(1)


func test_disassemble_returns_everything() -> void:
	var bench := _bench_with_basics()
	var grafts: Array[Graft] = [_spine]
	var weapon := bench.build("Test pole", _pole, _cap, _ash, _cord, grafts)
	bench.disassemble(weapon)
	for id: StringName in [&"head_iron_cap", &"haft_ash_pole", &"binding_waxed_cord"]:
		assert_int(bench.count_of(id)).is_equal(1)
	assert_int(bench.count_of(&"graft_hodag_spine")).is_equal(1)


func test_graft_percentages_add_not_multiply() -> void:
	var weapon := Weapon.new()
	weapon.family = _pole
	weapon.head = _cap
	weapon.haft = _ash
	weapon.binding = _cord
	var g1 := Graft.new()
	g1.posture_pct = 50.0
	var g2 := Graft.new()
	g2.posture_pct = 50.0
	var grafts: Array[Graft] = [g1, g2]
	weapon.grafts = grafts
	# 12 * (1 + 1.0) = 24, not 12 * 1.5 * 1.5 = 27.
	assert_float(weapon.compute_stats().posture).is_equal_approx(_cord.posture * 2.0, 0.001)


func test_build_attack_scales_move_by_weapon() -> void:
	var weapon: Weapon = load(W + "pole_billhook.tres")
	var stats := weapon.compute_stats()
	var move: AttackData = _pole.heavy_move
	var attack := weapon.build_attack(move, stats)
	assert_float(attack.damage).is_equal_approx(stats.damage * move.damage, 0.001)
	assert_int(attack.hit_type).is_equal(CombatTypes.HitType.SLASH)
	# The moveset resource itself stays untouched.
	assert_float(move.damage).is_less(attack.damage)


func test_marsh_fork_is_valid_and_shows_its_whole_model() -> void:
	var weapon: Weapon = load(W + "marsh_fork.tres")
	assert_array(weapon.validate()).is_empty()
	assert_bool(weapon.shows_hero()).is_true()
	assert_int(weapon.compute_stats().hit_type).is_equal(weapon.head.hit_type)
