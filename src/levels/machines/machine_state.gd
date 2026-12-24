## Where the great machines of the lands have been left (design/mechanics/macchine.md).
## Saved by GameSession under "machines".
class_name MachineState
extends RefCounted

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
	var saved: Dictionary = state.get("positions", {})
	for key: String in saved:
		positions[key] = int(saved[key])
	var worked: Dictionary = state.get("steps", {})
	for key: String in worked:
		steps[key] = int(worked[key])
	for key: String in state.get("spent", []):
		spent[key] = true
