## Where the great machines of the lands have been left (design/mechanics/macchine.md).
## Saved by GameSession under "machines".
class_name MachineState
extends RefCounted
const SaveRead := preload("res://src/core/save/save_read.gd")

## Machine key -> state index (bridge lowered, wall erased, mirror lit, wagon at the far end).
var positions: Dictionary[String, int] = {}
## Machine key -> times its treadle has been worked.
var steps: Dictionary[String, int] = {}
## Machines that have given what they had, until the next rest.
var spent: Dictionary[String, bool] = {}


## A rest refills what the machines can give again.
func rested(keys: Array[String]) -> void:
	for key in keys:
		spent.erase(key)


func save_state() -> Dictionary:
	return {"positions": positions.duplicate(), "steps": steps.duplicate(), "spent": spent.keys()}


func load_state(state: Dictionary) -> void:
	positions.clear()
	steps.clear()
	spent.clear()
	var saved := SaveRead.as_dict(state.get("positions"))
	for key: Variant in saved:
		positions[str(key)] = SaveRead.as_int(saved[key])
	var worked := SaveRead.as_dict(state.get("steps"))
	for key: Variant in worked:
		steps[str(key)] = SaveRead.as_int(worked[key])
	for key in SaveRead.as_texts(state.get("spent")):
		spent[key] = true
