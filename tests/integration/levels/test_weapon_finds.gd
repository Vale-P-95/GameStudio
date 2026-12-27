## Integration tests: the land weapons standing in a level, taken and carried
## (armi-oggetti-valuta.md §15).
extends GdUnitTestSuite

const GROUND := 3.0

var _finds: WeaponFinds
var _arsenal: Arsenal


func before_test() -> void:
	_arsenal = Arsenal.new()
	_finds = auto_free(WeaponFinds.new())
	add_child(_finds)
	_finds.build("floe", _arsenal, func(_x: float, _z: float) -> float: return GROUND, -INF, 2)


func _spot(id: StringName) -> WeaponSpot:
	for spot in _finds.spots:
		if spot.id == id:
			return spot
	return null


func test_every_find_shows_its_weapon_on_the_ground() -> void:
	var entry := WeaponFindsData.land("floe")
	var placed: int = entry["finds"].size() + entry["chests"].size()
	placed += WeaponFindsData.containers("floe").size()
	assert_int(_finds.spots.size()).is_equal(placed)
	for spot in _finds.spots:
		assert_float(spot.position.y).is_equal_approx(GROUND, 0.001)
		if spot._held != null and not spot.is_chest:
			# Neither sunk nor floating: it starts at the ground, on its log or in its bag.
			var box := WeaponSpot.bounds(spot._held)
			assert_float(box.position.y).is_between(-0.11, 0.3)


func test_chest_opens_once_and_gives_its_weapon() -> void:
	var stores := Stores.new()
	var chest := _spot(&"chest_snowbank")
	assert_bool(_finds.take(chest, stores)).is_true()
	assert_bool(_arsenal.has(&"floe_longbow")).is_true()
	assert_bool(_finds.take(chest, stores)).is_false()


func test_the_coins_of_the_land_are_all_in_its_bundles() -> void:
	var stores := Stores.new()
	for spot in _finds.spots:
		_finds.take(spot, stores)
	# "Purses found in the world": 40 a land (armi-oggetti-valuta.md §8).
	assert_int(stores.coins).is_equal(40)


func test_taken_find_is_gone_when_the_land_is_built_again() -> void:
	_finds.take(_spot(&"find_floe_cleaver"), Stores.new())
	var again: WeaponFinds = auto_free(WeaponFinds.new())
	add_child(again)
	again.build("floe", _arsenal, func(_x: float, _z: float) -> float: return 0.0, -INF, 2)
	for spot in again.spots:
		if spot.id == &"find_floe_cleaver":
			assert_bool(spot._held.visible).is_false()


func test_stall_shows_the_major_pieces_and_its_keeper() -> void:
	for i in WeaponStall.SHOW.size():
		assert_object(_finds.stall.get_node_or_null("Show%d" % i)).is_not_null()
	assert_object(_finds.stall.keeper.animator).is_not_null()
