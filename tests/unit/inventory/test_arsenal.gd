## Unit tests for the land weapons Wren owns, finds and buys (armi-oggetti-valuta.md §14, §15).
extends GdUnitTestSuite

## Lands with no weapons of their own yet, apart from the prize of the hidden cache.
const ONLY_CACHES: Array[String] = ["cedar_deep", "hollow_plains", "narrows", "scrivenhold"]

var _arsenal: Arsenal
var _stores: Stores
var _bestiary: Bestiary
var _rewards: PageRewards


func before_test() -> void:
	_arsenal = Arsenal.new()
	_stores = Stores.new()
	_bestiary = Bestiary.new()
	_rewards = PageRewards.new(_arsenal, _stores, _bestiary, GameSession.data)


func _complete(creature: StringName) -> void:
	for line in GameSession.data.get_creature(creature).page_lines:
		_bestiary.add_line(creature, line.id)
	_bestiary.catalogue(creature)


func _major(land: String) -> Dictionary:
	for row: Dictionary in WeaponFindsData.land(land)["shop"]["goods"]:
		if row.get("major", false):
			return row
	return {}


func test_finds_every_land_weapon_has_one_source() -> void:
	for land: String in WeaponFindsData.table()["lands"]:
		var sources := WeaponFindsData.sources(land)
		var rows := 0
		var entry := WeaponFindsData.land(land)
		var caches := WeaponFindsData.containers(land).filter(
			func(row: Dictionary) -> bool: return row.has("weapon")
		)
		for list: Array in [entry["finds"], entry["chests"], entry["shop"]["goods"], caches]:
			rows += list.size()
			rows += list.filter(func(row: Dictionary) -> bool: return row.has("also")).size()
		# No id twice, and three major pieces to choose from.
		assert_int(sources.size()).is_equal(rows)
		assert_int(sources.values().count("major")).is_equal(3)
		for id in sources:
			assert_object(WeaponFindsData.weapon(id)).is_not_null()
			assert_bool(String(id).begins_with(land.trim_prefix("eight_"))).is_true()


func test_finds_leave_out_no_weapon_of_the_playable_families() -> void:
	var placed: Array[StringName] = []
	for land: String in WeaponFindsData.table()["lands"].keys() + ONLY_CACHES:
		placed.append_array(WeaponFindsData.sources(land).keys())
	for file in DirAccess.get_files_at("res://src/resources/weapons/regional"):
		var id := StringName(file.trim_suffix(".remap").get_basename())
		if file.trim_suffix(".remap").get_extension() != "tres" or placed.has(id):
			continue
		var family := String(WeaponFindsData.weapon(id).family.id)
		assert_str(family).override_failure_message("%s has no source" % id).is_empty()


func test_finds_still_life_sets_exist() -> void:
	for land: String in WeaponFindsData.table()["lands"]:
		for row: Dictionary in WeaponFindsData.land(land)["finds"]:
			assert_bool(WeaponSpot.SETS.has(row["set"])).is_true()


func test_arsenal_add_twice_keeps_one() -> void:
	assert_bool(_arsenal.add(&"stillmere_boathook")).is_true()
	assert_bool(_arsenal.add(&"stillmere_boathook")).is_false()
	assert_int(_arsenal.owned.size()).is_equal(1)


func test_arsenal_cycle_melee_never_puts_one_weapon_in_both_slots() -> void:
	_arsenal.add(&"stillmere_boathook")
	_arsenal.cycle_melee(0)
	assert_str(String(_arsenal.melee[0])).is_equal("stillmere_boathook")
	_arsenal.cycle_melee(1)
	assert_str(String(_arsenal.melee[1])).is_empty()


func test_arsenal_slings_go_on_the_hip_only() -> void:
	_arsenal.add(&"stillmere_sack_sling")
	_arsenal.add(&"stillmere_longbow")
	assert_array(_arsenal.choices(true)).contains_exactly([&"", &"stillmere_sack_sling"])
	assert_array(_arsenal.choices(false)).contains_exactly([&"", &"stillmere_longbow"])
	_arsenal.cycle_ranged()
	assert_str(String(_arsenal.ranged)).is_equal("stillmere_sack_sling")


func test_arsenal_save_and_load_give_the_same_state() -> void:
	_arsenal.enter("floe")
	_arsenal.add(&"floe_halberd")
	_arsenal.cycle_melee(0)
	_arsenal.open(&"chest_ice_cave")
	var saved: Dictionary = JSON.parse_string(JSON.stringify(_arsenal.save_state()))
	var again := Arsenal.new()
	again.load_state(saved)
	assert_dict(again.save_state()).is_equal(_arsenal.save_state())
	again.load_state({})
	assert_array(again.owned).is_empty()
	assert_int(again.melee.size()).is_equal(Arsenal.MELEE_SLOTS)


func test_buy_takes_the_coins_once() -> void:
	var row: Dictionary = WeaponFindsData.land("stillmere")["shop"]["goods"][0]
	assert_bool(_rewards.buy("stillmere", row)).is_false()
	_stores.add_coins(100)
	assert_bool(_rewards.buy("stillmere", row)).is_true()
	assert_int(_stores.coins).is_equal(100 - int(row["price"]))
	assert_bool(_rewards.buy("stillmere", row)).is_false()
	assert_int(_stores.coins).is_equal(100 - int(row["price"]))


func test_price_grows_with_the_lands_played_not_with_their_name() -> void:
	_arsenal.enter("floe")
	_arsenal.enter("stillmere")
	var row := _major("floe")
	assert_int(_rewards.price("floe", row)).is_equal(int(row["price"]))
	row = _major("stillmere")
	assert_int(_rewards.price("stillmere", row)).is_equal(roundi(row["price"] * 1.25))


func test_page_is_paid_once() -> void:
	assert_int(_rewards.pay_page(&"hodag")).is_equal(10)
	assert_int(_rewards.pay_page(&"hodag")).is_equal(0)
	assert_int(_stores.coins).is_equal(10)
	assert_int(_rewards.pay_page(&"nobody")).is_equal(0)


func test_complete_page_gives_a_bundle_once_and_a_discount() -> void:
	var row := _major("stillmere")
	_complete(&"hodag")
	assert_int(_rewards.price("stillmere", row)).is_equal(roundi(row["price"] * 0.95))
	assert_dict(_rewards.give_bundles("stillmere")).is_not_empty()
	assert_dict(_rewards.give_bundles("stillmere")).is_empty()
	assert_int(_stores.materials[&"waxed_thread"]).is_equal(2)


func test_complete_land_gives_one_free_major_piece() -> void:
	for id: String in WeaponFindsData.land("stillmere")["pages"]:
		_complete(StringName(id))
	var row := _major("stillmere")
	assert_int(_rewards.price("stillmere", row)).is_equal(0)
	assert_bool(_rewards.buy("stillmere", row)).is_true()
	assert_bool(_rewards.has_free_piece("stillmere")).is_false()


func test_fit_equips_the_chosen_and_gives_back_the_own() -> void:
	var player: Player = auto_free(Player.new())
	# Out of the tree nobody adopts the ink veil, so it would stay as an orphan.
	auto_free(player.get("_veil"))
	player.stats = load("res://src/resources/player/player_stats.tres")
	var own: PlayerStats = player.stats
	ArsenalFit.note_own(player)
	_arsenal.add(&"stillmere_boathook")
	_arsenal.melee[0] = &"stillmere_boathook"
	var chosen := ArsenalFit.loadout(player, _arsenal)
	assert_object(chosen["melee"][0]).is_same(WeaponFindsData.weapon(&"stillmere_boathook"))
	assert_object(chosen["melee"][1]).is_same(own.melee_weapons[1])
	_arsenal.melee[0] = &""
	assert_array(ArsenalFit.loadout(player, _arsenal)["melee"]).is_equal(own.melee_weapons)
