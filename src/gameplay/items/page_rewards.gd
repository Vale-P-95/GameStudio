## What people give Wren for the pages of the creatures they live with
## (design/mechanics/armi-oggetti-valuta.md §14): coins for a page in the Bestiary,
## a bundle and a discount for a complete one, a free piece for a complete land.
## Each is given once; what was given is noted in the Arsenal.
class_name PageRewards
extends RefCounted

var _arsenal: Arsenal
var _stores: Stores
var _bestiary: Bestiary
var _registry: DataRegistry


func _init(arsenal: Arsenal, stores: Stores, bestiary: Bestiary, registry: DataRegistry) -> void:
	_arsenal = arsenal
	_stores = stores
	_bestiary = bestiary
	_registry = registry


## Pays for a page put back in the Bestiary. Returns the coins given, 0 if none.
func pay_page(creature: StringName) -> int:
	var land := WeaponFindsData.land_of(creature)
	if land == "" or _arsenal.pages_paid.has(creature):
		return 0
	_arsenal.pages_paid.append(creature)
	var coins := WeaponFindsData.scaled(_rules()["page_coins"], _arsenal.enter(land))
	_stores.add_coins(coins)
	return coins


## True when the page is in the Bestiary with every line written.
func is_page_complete(creature: StringName) -> bool:
	var data := _registry.get_creature(creature)
	if data == null or _bestiary.state_of(creature) != Bestiary.State.CATALOGUED:
		return false
	return data.page_lines.all(
		func(line: PageLineData) -> bool: return _bestiary.has_line(creature, line.id)
	)


func complete_pages(land: String) -> Array[StringName]:
	var out: Array[StringName] = []
	for id: String in WeaponFindsData.land(land).get("pages", []):
		if is_page_complete(StringName(id)):
			out.append(StringName(id))
	return out


func is_land_complete(land: String) -> bool:
	var pages: Array = WeaponFindsData.land(land).get("pages", [])
	return not pages.is_empty() and complete_pages(land).size() == pages.size()


## The bundles of the complete pages not yet thanked for: material id -> count.
func give_bundles(land: String) -> Dictionary[StringName, int]:
	var given: Dictionary[StringName, int] = {}
	var bundle: Dictionary = WeaponFindsData.land(land).get("bundle", {})
	for creature in complete_pages(land):
		if _arsenal.pages_gifted.has(creature):
			continue
		_arsenal.pages_gifted.append(creature)
		for id: String in bundle:
			given[StringName(id)] = given.get(StringName(id), 0) + int(bundle[id])
			_stores.add_material(StringName(id), int(bundle[id]))
	return given


## Price of a row of the shop today: major pieces cost less with complete pages,
## and one is free when the land is complete.
func price(land: String, row: Dictionary) -> int:
	var major: bool = row.get("major", false)
	if major and has_free_piece(land):
		return 0
	var full := float(row["price"])
	if major:
		var pages := mini(complete_pages(land).size(), int(_rules()["discount_max_pages"]))
		full *= 1.0 - pages * float(_rules()["discount_pct"]) / 100.0
	return WeaponFindsData.scaled(full, _arsenal.enter(land))


func has_free_piece(land: String) -> bool:
	return is_land_complete(land) and not _arsenal.free_made.has(land)


## Buys a row of the shop. False without the coins or if it is already owned.
func buy(land: String, row: Dictionary) -> bool:
	var free: bool = row.get("major", false) and has_free_piece(land)
	if not _arsenal.buy(StringName(row["weapon"]), price(land, row), _stores):
		return false
	if free:
		_arsenal.free_made.append(land)
	return true


static func _rules() -> Dictionary:
	return WeaponFindsData.table()["page_rewards"]
