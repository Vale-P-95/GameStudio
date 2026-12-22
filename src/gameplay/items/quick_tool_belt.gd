## Four quick-tool slots with charges that refill at a rest (I-51).
## Pure state: the player decides when a gesture starts and lands.
class_name QuickToolBelt
extends RefCounted

signal changed

const SLOTS := 4

var tools: Array[QuickToolData] = []
var _charges: Array[int] = []


func _init(slot_tools: Array[QuickToolData] = []) -> void:
	equip(slot_tools)


## Puts `slot_tools` in the slots, with full charges.
func equip(slot_tools: Array[QuickToolData]) -> void:
	tools = slot_tools.duplicate()
	tools.resize(SLOTS)
	_charges.resize(SLOTS)
	refill()


## Tool in `slot` (0-3), or null.
func tool_at(slot: int) -> QuickToolData:
	return tools[slot] if slot >= 0 and slot < SLOTS else null


func charges(slot: int) -> int:
	return _charges[slot] if slot >= 0 and slot < SLOTS else 0


## True if `slot` holds a tool with a charge left.
func can_use(slot: int) -> bool:
	return tool_at(slot) != null and charges(slot) > 0


## Spends one charge. Returns false when there is none.
func spend(slot: int) -> bool:
	if not can_use(slot):
		return false
	_charges[slot] -= 1
	changed.emit()
	return true


## Gives a charge back (a gesture cancelled by a dodge).
func refund(slot: int) -> void:
	var t := tool_at(slot)
	if t != null:
		_charges[slot] = mini(_charges[slot] + 1, t.charges_per_rest)
		changed.emit()


## Restores every slot to its charges per rest.
func refill() -> void:
	for i in SLOTS:
		_charges[i] = tools[i].charges_per_rest if tools[i] != null else 0
	changed.emit()
