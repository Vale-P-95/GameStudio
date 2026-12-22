extends GdUnitTestSuite
## The underline on a breakable part (piano del combattimento, A1).

var _resolve: ResolveComponent
var _part: BreakablePart
var _book: Bestiary


func before_test() -> void:
	_book = GameSession.bestiary
	GameSession.bestiary = Bestiary.new()
	var body: Node3D = auto_free(Node3D.new())
	add_child(body)
	_resolve = ResolveComponent.new()
	_resolve.max_poise = 100.0
	_resolve.poise_regen = 0.0
	body.add_child(_resolve)
	_resolve.reset()
	_part = BreakablePart.new()
	_part.max_hp = 1000.0
	_part.resolve = _resolve
	_part.creature_id = &"hodag"
	_part.line_id = &"spines"
	body.add_child(_part)


func after_test() -> void:
	GameSession.bestiary = _book


func _hit(heavy := false, poise := 10.0) -> void:
	var info := DamageInfo.new()
	info.amount = 1.0
	info.poise_damage = poise
	info.heavy = heavy
	_part.damage_part(info)


func test_three_hits_underline_an_unknown_part() -> void:
	var mark := PartUnderline.of(_resolve)
	_hit()
	_hit()
	assert_object(mark.underlined).is_null()
	_hit()
	assert_object(mark.underlined).is_same(_part)


func test_two_hits_are_enough_when_the_line_is_known() -> void:
	GameSession.bestiary.add_line(&"hodag", &"spines")
	_hit()
	_hit()
	assert_object(PartUnderline.of(_resolve).underlined).is_same(_part)


func test_a_heavy_blow_spends_it_and_writes_the_line() -> void:
	for i in 3:
		_hit()
	var before := _resolve.poise
	_hit(true, 20.0)
	assert_float(before - _resolve.poise).is_equal_approx(30.0, 0.001)
	assert_object(PartUnderline.of(_resolve).underlined).is_null()
	assert_bool(GameSession.bestiary.has_line(&"hodag", &"spines")).is_true()


func test_a_light_hit_keeps_it_until_it_fades() -> void:
	for i in 3:
		_hit()
	var mark := PartUnderline.of(_resolve)
	_hit()
	assert_object(mark.underlined).is_same(_part)
	mark.tick(PartUnderline.DURATION + 0.1)
	assert_object(mark.underlined).is_null()
	assert_bool(GameSession.bestiary.has_line(&"hodag", &"spines")).is_false()
