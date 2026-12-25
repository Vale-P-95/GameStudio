## The land weapons Wren owns and which ones she carries: two for the hands and a
## sling. Also what was already opened and paid, so nothing is given twice (§14).
##
## Holds ids only. An empty slot carries Wren's own starting weapon. Saved by
## GameSession under "arsenal".
class_name Arsenal
extends RefCounted

signal changed

const SaveRead := preload("res://src/core/save/save_read.gd")
const MELEE_SLOTS := 2

var owned: Array[StringName] = []
## Weapon ids in Wren's two melee slots; empty: the one she started with.
var melee: Array[StringName] = [&"", &""]
## Sling carried; empty: the one she started with.
var ranged: StringName = &""
## Finds and chests already taken.
var opened: Array[StringName] = []
## Lands in the order they were first entered: prices follow it.
var lands: Array[String] = []
## Creatures whose page has been paid for, and those whose gift was given.
var pages_paid: Array[StringName] = []
var pages_gifted: Array[StringName] = []
## Lands whose artisan has already made the free piece.
var free_made: Array[String] = []


## Position of `land` among those played, noting it the first time.
func enter(land: String) -> int:
	if not lands.has(land):
		lands.append(land)
	return lands.find(land)


func has(id: StringName) -> bool:
	return owned.has(id)


## Puts a weapon in the rack. False if it was already there.
func add(id: StringName) -> bool:
	if has(id):
		return false
	owned.append(id)
	changed.emit()
	return true


## Notes that the find or chest `spot` was taken. False if it already was.
func open(spot: StringName) -> bool:
	if opened.has(spot):
		return false
	opened.append(spot)
	return true


## Weapons that can go in a slot, the starting one first (as an empty id).
func choices(for_ranged: bool) -> Array[StringName]:
	var out: Array[StringName] = [&""]
	for id in owned:
		var weapon := WeaponFindsData.weapon(id)
		if weapon != null and is_sling(weapon) == for_ranged:
			out.append(id)
	return out


## Puts the next owned weapon in melee slot `slot`, skipping the one in the other.
func cycle_melee(slot: int) -> void:
	var options := choices(false)
	var at := options.find(melee[slot])
	for step in range(1, options.size() + 1):
		var id := options[(at + step) % options.size()]
		if id == &"" or not melee.has(id):
			melee[slot] = id
			break
	changed.emit()


func cycle_ranged() -> void:
	var options := choices(true)
	ranged = options[(options.find(ranged) + 1) % options.size()]
	changed.emit()


## Buys `id`, once. False without the coins or if it is already owned.
func buy(id: StringName, price: int, stores: Stores) -> bool:
	if has(id) or not stores.pay({}, price):
		return false
	return add(id)


## Slings hang on the hip; bows and everything else take a melee slot.
static func is_sling(weapon: Weapon) -> bool:
	return weapon.family != null and weapon.family.id == &"sling"


func save_state() -> Dictionary:
	return {
		"owned": _plain(owned),
		"melee": _plain(melee),
		"ranged": String(ranged),
		"opened": _plain(opened),
		"lands": lands.duplicate(),
		"pages_paid": _plain(pages_paid),
		"pages_gifted": _plain(pages_gifted),
		"free_made": free_made.duplicate(),
	}


func load_state(state: Dictionary) -> void:
	_read(owned, state.get("owned"))
	_read(melee, state.get("melee"))
	melee.resize(MELEE_SLOTS)
	ranged = StringName(SaveRead.as_text(state.get("ranged")))
	_read(opened, state.get("opened"))
	lands.assign(SaveRead.as_texts(state.get("lands")))
	_read(pages_paid, state.get("pages_paid"))
	_read(pages_gifted, state.get("pages_gifted"))
	free_made.assign(SaveRead.as_texts(state.get("free_made")))
	changed.emit()


static func _plain(ids: Array[StringName]) -> Array:
	return ids.map(func(id: StringName) -> String: return String(id))


static func _read(into: Array[StringName], from: Variant) -> void:
	into.clear()
	for id in SaveRead.as_texts(from):
		into.append(StringName(id))
