## Integration tests: the containers and the hidden cache of Stillmere, opened and emptied
## (design/mechanics/scrigni-e-ricompense.md).
extends GdUnitTestSuite

const LAND := "stillmere"

var _finds: WeaponFinds
var _arsenal: Arsenal


func before_test() -> void:
	_arsenal = Arsenal.new()
	_finds = _build(_arsenal)


func _build(arsenal: Arsenal) -> WeaponFinds:
	var finds: WeaponFinds = auto_free(WeaponFinds.new())
	add_child(finds)
	finds.build(LAND, arsenal, func(_x: float, _z: float) -> float: return 1.0, 0.0, 2)
	return finds


func _of_kind(kind: String) -> Array[WeaponSpot]:
	return _finds.spots.filter(func(spot: WeaponSpot) -> bool: return spot.kind == kind)


func test_the_bundles_hold_the_coins_of_the_land() -> void:
	var stores := Stores.new()
	assert_int(_of_kind("bundle").size()).is_equal(4)
	for spot in _finds.spots:
		_finds.take(spot, stores)
	# "Purses found in the world": 40 a land (armi-oggetti-valuta.md §8).
	assert_int(stores.coins).is_equal(40)


func test_a_basket_gives_its_materials_once() -> void:
	var stores := Stores.new()
	assert_int(_of_kind("basket").size()).is_equal(6)
	for spot in _of_kind("basket"):
		assert_bool(spot.items.is_empty()).is_false()
		for id in spot.items:
			assert_object(ItemCatalog.new().get_material(id)).is_not_null()
	var basket := _of_kind("basket")[0]
	assert_bool(_finds.take(basket, stores)).is_true()
	assert_bool(_finds.take(basket, stores)).is_false()
	for id in basket.items:
		assert_int(stores.materials[id]).is_equal(basket.items[id])


func test_the_cache_is_told_by_its_sign_and_gives_its_weapon() -> void:
	var cache := _of_kind("cache")[0]
	assert_str(cache.prompt_key()).is_equal("UI.HUD.PULL_ROPE")
	assert_bool(cache._motes.visible).is_false()
	assert_object(cache.find_child("StillmereCacheSign", true, false)).is_not_null()
	_finds.take(cache, Stores.new())
	assert_bool(_arsenal.has(cache.weapon_id)).is_true()


func test_an_opened_container_is_open_and_empty_in_a_saved_game() -> void:
	var bundle := _of_kind("bundle")[0]
	_finds.take(bundle, Stores.new())
	var again := _build(_arsenal)
	for spot in again.spots:
		var coins := spot.find_child("Coins", true, false) as Node3D
		if coins != null:
			assert_bool(coins.visible).is_equal(spot.id != bundle.id)


func test_the_pit_of_the_cache_is_deep_enough_for_the_trap() -> void:
	var heights := Image.create(400, 400, false, Image.FORMAT_RF)
	heights.fill(Color(-0.3, 0.0, 0.0))
	WeaponFinds.dig(heights, LAND, 0.0)
	var cache := _of_kind("cache")[0]
	var at := Vector2i(roundi(cache.position.x), roundi(cache.position.z)) + Vector2i(200, 200)
	assert_float(heights.get_pixelv(at).r).is_less(-0.97)
	assert_float(heights.get_pixelv(at + Vector2i(4, 0)).r).is_equal_approx(-0.3, 0.001)


func test_a_casket_stays_in_the_world_open() -> void:
	var collection := Collection.new()
	var land: Collectibles = auto_free(Collectibles.new())
	add_child(land)
	land.build(LAND, collection, func(_x: float, _z: float) -> float: return 0.0, 0.0, 2)
	var kept := land.spots.filter(
		func(spot: CollectibleSpot) -> bool: return spot.prompt_key() == "UI.HUD.OPEN_CASKET"
	)
	assert_int(kept.size()).is_equal(4)
	assert_bool(land.collect(kept[0], SkillTree.new())).is_true()
	assert_bool((kept[0] as CollectibleSpot).visible).is_true()
