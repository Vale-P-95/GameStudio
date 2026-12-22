## Four quick-tool slots with charges that refill at a rest (I-51).
## Pure state: the player decides when a gesture starts and lands.
##
## Once bound to the Stores (D-057) a tool's charges are the kit units of its
## consumable, and a rest restocks them within the kit's limits. Unbound (test
## range, unit tests) each tool has its own charges per rest.
class_name QuickToolBelt
extends RefCounted

signal changed

const SLOTS := 4

var tools: Array[QuickToolData] = []
var _charges: Array[int] = []
var _stores: Stores
var _catalog: ItemCatalog


func _init(slot_tools: Array[QuickToolData] = []) -> void:
	equip(slot_tools)


## Puts `slot_tools` in the slots, with full charges.
func equip(slot_tools: Array[QuickToolData]) -> void:
	tools = slot_tools.duplicate()
	tools.resize(SLOTS)
	_charges.resize(SLOTS)
	if _stores == null:
		refill()
	else:
		changed.emit()


## From now on the charges come out of `stores`.
func bind_stores(stores: Stores, catalog: ItemCatalog) -> void:
	_stores = stores
	_catalog = catalog
	stores.changed.connect(_on_stores_changed)
	changed.emit()


## Tool in `slot` (0-3), or null.
func tool_at(slot: int) -> QuickToolData:
	return tools[slot] if slot >= 0 and slot < SLOTS else null


func charges(slot: int) -> int:
	if slot < 0 or slot >= SLOTS:
		return 0
	var item := _stored(slot)
	return _stores.kit.get(item.id, 0) if item != null else _charges[slot]


## Most charges the slot can hold.
func max_charges(slot: int) -> int:
	var item := _stored(slot)
	if item != null:
		return _stores.kit_limit(item)
	var t := tool_at(slot)
	return t.charges_per_rest if t != null else 0


## True if `slot` holds a tool with a charge left.
func can_use(slot: int) -> bool:
	return tool_at(slot) != null and charges(slot) > 0


## Spends one charge. Returns false when there is none.
func spend(slot: int) -> bool:
	if not can_use(slot):
		return false
	var item := _stored(slot)
	if item != null:
		return _stores.use_consumable(item.id)
	_charges[slot] -= 1
	changed.emit()
	return true


## Gives a charge back (a gesture cancelled by a dodge).
func refund(slot: int) -> void:
	var t := tool_at(slot)
	if t == null:
		return
	var item := _stored(slot)
	if item != null:
		_stores.add_consumable(item)
		return
	_charges[slot] = mini(_charges[slot] + 1, t.charges_per_rest)
	changed.emit()


## A rest: every slot back to its charges, or the whole kit restocked from the
## refuge when bound to the Stores.
func refill() -> void:
	if _stores != null:
		_stores.refill_at_rest(_catalog.consumables())
		return
	for i in SLOTS:
		_charges[i] = tools[i].charges_per_rest if tools[i] != null else 0
	changed.emit()


## The consumable behind `slot`, or null when the slot keeps its own charges.
func _stored(slot: int) -> ConsumableData:
	var t := tool_at(slot)
	if _stores == null or t == null:
		return null
	return _catalog.get_consumable(t.consumable_id)


func _on_stores_changed() -> void:
	changed.emit()
