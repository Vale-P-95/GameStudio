extends GdUnitTestSuite
## The sling's ammunition: one key steps through the kinds with shots left
## (D-060), spending, falling back to stones, and the Stores as the supply.

const AMMO := "res://src/resources/ammo/%s.tres"

var _stone: SlingAmmoData
var _clay: SlingAmmoData
var _colour: SlingAmmoData
var _pouch: SlingPouch


func before_test() -> void:
	_stone = load(AMMO % "river_stone")
	_clay = load(AMMO % "clay_shot")
	_colour = load(AMMO % "colour_ball")
	_pouch = SlingPouch.new([_stone, _clay, _colour] as Array[SlingAmmoData])


func test_the_key_steps_through_the_kinds_and_back_to_stones() -> void:
	assert_object(_pouch.current()).is_same(_stone)
	_pouch.cycle()
	assert_object(_pouch.current()).is_same(_clay)
	_pouch.cycle()
	assert_object(_pouch.current()).is_same(_colour)
	_pouch.cycle()
	assert_object(_pouch.current()).is_same(_stone)


func test_stones_never_run_out() -> void:
	for i in 50:
		assert_object(_pouch.take()).is_same(_stone)
	assert_int(_pouch.count(_stone)).is_equal(-1)


func test_the_last_ball_goes_back_to_stones_and_the_key_skips_the_empty_kind() -> void:
	_pouch.cycle()
	for i in _clay.shots_per_rest:
		assert_object(_pouch.take()).is_same(_clay)
	assert_object(_pouch.current()).is_same(_stone)
	_pouch.cycle()
	assert_object(_pouch.current()).is_same(_colour)
	_pouch.refill()
	assert_int(_pouch.count(_clay)).is_equal(_clay.shots_per_rest)


func test_an_empty_pouch_throws_nothing_and_has_no_kind() -> void:
	var empty := SlingPouch.new()
	assert_object(empty.current()).is_null()
	assert_object(empty.take()).is_null()
	assert_bool(empty.cycle()).is_false()


func test_bound_to_the_stores_shots_come_out_of_the_kit() -> void:
	var catalog := ItemCatalog.new()
	var stores := Stores.new()
	_pouch.bind_stores(stores, catalog)
	assert_bool(_pouch.cycle()).is_false()
	stores.add_consumable(catalog.get_consumable(&"clay_shot"), 2)
	assert_bool(_pouch.cycle()).is_true()
	_pouch.take()
	assert_int(stores.kit[&"clay_shot"]).is_equal(1)
	_pouch.take()
	assert_object(_pouch.current()).is_same(_stone)


func test_shots_per_rest_and_marks_match_the_design_table() -> void:
	var catalog := ItemCatalog.new()
	for ammo: SlingAmmoData in [_clay, _colour]:
		var item := catalog.get_consumable(ammo.consumable_id)
		assert_int(ammo.shots_per_rest).is_equal(item.kit_base)
	assert_float(_clay.mark_time).is_equal(180.0)
	assert_float(_colour.mark_time).is_equal(600.0)
	assert_bool(_clay.leaves_trail and not _clay.shows_on_map).is_true()
	assert_bool(_colour.shows_on_map and not _colour.leaves_trail).is_true()
	assert_float(_clay.head.damage).is_equal(4.0)


func test_badge_tallies_fill_one_row_then_the_next() -> void:
	assert_array(SlingAmmoBadge.tally_rows(3, 10)).is_equal([3])
	assert_array(SlingAmmoBadge.tally_rows(13, 10)).is_equal([10, 3])
	assert_array(SlingAmmoBadge.tally_rows(-1, 10)).is_empty()


func test_minimap_holds_a_far_mark_at_the_rim() -> void:
	var near := Minimap.mark_offset(Vector3(4.0, 0.0, 0.0), Vector3.ZERO, 2.0, 60.0)
	var far := Minimap.mark_offset(Vector3(0.0, 0.0, -500.0), Vector3.ZERO, 2.0, 60.0)
	assert_vector(near).is_equal_approx(Vector2(8.0, 0.0), Vector2.ONE * 0.001)
	assert_vector(far).is_equal_approx(Vector2(0.0, -60.0), Vector2.ONE * 0.001)
