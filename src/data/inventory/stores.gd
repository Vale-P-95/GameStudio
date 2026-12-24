## Everything Wren owns: what is carried in the binder's kit and what waits at
## the refuge. No weight and no slots (D-057): the only limits are the kit's.
##
## Holds ids and counts, never resources, so saving is a plain Dictionary.
## Saved by GameSession under "stores".
class_name Stores
extends RefCounted

signal changed

const SaveRead := preload("res://src/core/save/save_read.gd")
var coins: int = 0
## Pantry of materials, unlimited.
var materials: Dictionary[StringName, int] = {}
## Units carried, within each consumable's kit limit.
var kit: Dictionary[StringName, int] = {}
## Units beyond the kit limit, kept at the refuge.
var spares: Dictionary[StringName, int] = {}
## Kit pouches sewn for each consumable.
var pouches: Dictionary[StringName, int] = {}
var grafts: Dictionary[StringName, int] = {}
## Loose weapon parts in the rack.
var parts: Array[PartInstance] = []
## Built weapons.
var weapons: Array[WeaponInstance] = []
## Quick-tool ids in the belt, in slot order. Empty: the default belt.
var belt_tools: Array[StringName] = []
## True once a new game has received its starting kit.
var stocked: bool = false

var _next_uid: int = 1


func next_uid() -> int:
	_next_uid += 1
	return _next_uid - 1


## A new part of `part_id` in the rack.
func add_part(part_id: StringName, grade: int = 1) -> PartInstance:
	var part := PartInstance.new()
	part.uid = next_uid()
	part.part_id = part_id
	part.grade = grade
	parts.append(part)
	changed.emit()
	return part


func part_count(part_id: StringName) -> int:
	return parts.filter(func(p: PartInstance) -> bool: return p.part_id == part_id).size()


## Removes and returns the best-graded loose part of `part_id`, or null.
func take_part(part_id: StringName) -> PartInstance:
	var best: PartInstance = null
	for part in parts:
		if part.part_id == part_id and (best == null or part.grade > best.grade):
			best = part
	if best != null:
		parts.erase(best)
		changed.emit()
	return best


func put_part(part: PartInstance) -> void:
	parts.append(part)
	changed.emit()


func add_material(id: StringName, count: int = 1) -> void:
	_add(materials, id, count)


func add_graft(id: StringName, count: int = 1) -> void:
	_add(grafts, id, count)


func add_coins(count: int) -> void:
	coins = maxi(coins + count, 0)
	changed.emit()


## True if the pantry and the purse cover the cost.
func can_pay(cost: Dictionary, price: int = 0) -> bool:
	if coins < price:
		return false
	for id: StringName in cost:
		if materials.get(id, 0) < int(cost[id]):
			return false
	return true


## Pays materials and coins in one step, or takes nothing.
func pay(cost: Dictionary, price: int = 0) -> bool:
	if not can_pay(cost, price):
		return false
	for id: StringName in cost:
		materials[id] = materials.get(id, 0) - int(cost[id])
	coins -= price
	changed.emit()
	return true


func kit_limit(item: ConsumableData) -> int:
	return mini(item.kit_base + pouches.get(item.id, 0), item.kit_max)


## Puts units in the kit; what does not fit goes to the refuge.
func add_consumable(item: ConsumableData, count: int = 1) -> void:
	var fits := clampi(kit_limit(item) - kit.get(item.id, 0), 0, count)
	_add(kit, item.id, fits)
	_add(spares, item.id, count - fits)


## Uses one carried unit. False if the kit has none.
func use_consumable(id: StringName) -> bool:
	if kit.get(id, 0) <= 0:
		return false
	_add(kit, id, -1)
	return true


## Crafts one unit at the bench. Takes nothing if the materials fall short.
func craft_consumable(item: ConsumableData) -> bool:
	if item.recipe.is_empty() or not pay(item.recipe):
		return false
	add_consumable(item)
	return true


## Sews one more pouch, up to the consumable's maximum.
func add_pouch(item: ConsumableData) -> bool:
	if kit_limit(item) >= item.kit_max:
		return false
	_add(pouches, item.id, 1)
	return true


## Reading at rest: free items fill to their limit, the others are topped up
## from the spares. Never above the limit.
func refill_at_rest(items: Array[ConsumableData]) -> void:
	for item in items:
		var missing := maxi(kit_limit(item) - kit.get(item.id, 0), 0)
		if item.refill != ConsumableData.Refill.FREE_AT_REST:
			missing = mini(missing, spares.get(item.id, 0))
			_add(spares, item.id, -missing)
		_add(kit, item.id, missing)


## The kit of a new game, once: the free items full and two baits.
func stock_starter(catalog: ItemCatalog) -> void:
	if stocked:
		return
	stocked = true
	refill_at_rest(catalog.consumables())
	var lure := catalog.get_consumable(&"lure")
	if lure != null:
		add_consumable(lure, maxi(2 - kit.get(lure.id, 0), 0))


func save_state() -> Dictionary:
	return {
		"coins": coins,
		"materials": _to_plain(materials),
		"kit": _to_plain(kit),
		"spares": _to_plain(spares),
		"pouches": _to_plain(pouches),
		"grafts": _to_plain(grafts),
		"parts": parts.map(func(p: PartInstance) -> Dictionary: return p.to_dict()),
		"weapons": weapons.map(func(w: WeaponInstance) -> Dictionary: return w.to_dict()),
		"next_uid": _next_uid,
		"belt_tools": belt_tools.map(func(id: StringName) -> String: return String(id)),
		"stocked": stocked,
	}


func load_state(state: Dictionary) -> void:
	coins = SaveRead.as_int(state.get("coins"))
	_read_counts(materials, state.get("materials"))
	_read_counts(kit, state.get("kit"))
	_read_counts(spares, state.get("spares"))
	_read_counts(pouches, state.get("pouches"))
	_read_counts(grafts, state.get("grafts"))
	parts.clear()
	for entry: Variant in SaveRead.as_array(state.get("parts")):
		if entry is Dictionary:
			parts.append(PartInstance.from_dict(entry))
	weapons.clear()
	for entry: Variant in SaveRead.as_array(state.get("weapons")):
		if entry is Dictionary:
			weapons.append(WeaponInstance.from_dict(entry))
	_next_uid = SaveRead.as_int(state.get("next_uid"), 1)
	belt_tools.clear()
	for id in SaveRead.as_texts(state.get("belt_tools")):
		belt_tools.append(StringName(id))
	stocked = SaveRead.as_bool(state.get("stocked"))
	changed.emit()


func _add(counts: Dictionary[StringName, int], id: StringName, count: int) -> void:
	if count == 0:
		return
	counts[id] = maxi(counts.get(id, 0) + count, 0)
	changed.emit()


static func _to_plain(counts: Dictionary[StringName, int]) -> Dictionary:
	var out := {}
	for id in counts:
		out[String(id)] = counts[id]
	return out


static func _read_counts(into: Dictionary[StringName, int], from: Variant) -> void:
	into.clear()
	var counts := SaveRead.as_dict(from)
	for id: Variant in counts:
		into[StringName(str(id))] = SaveRead.as_int(counts[id])
