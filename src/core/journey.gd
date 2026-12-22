## Where Wren was when the game was last saved: the land and the spot.
## Saved under "journey" by GameSession; "Continue" in the main menu reads it.
class_name Journey
extends RefCounted

## Scene of the land, empty before the first save.
var land := ""
## Where Wren stood.
var spot := Vector3.ZERO


## Records the land at `scene_path` and the place `at`.
func note(scene_path: String, at: Vector3) -> void:
	land = scene_path
	spot = at


## Save provider.
func save_state() -> Dictionary:
	return {"land": land, "spot": [spot.x, spot.y, spot.z]}


## Save provider.
func load_state(state: Dictionary) -> void:
	land = String(state.get("land", ""))
	var at: Array = state.get("spot", [0.0, 0.0, 0.0])
	spot = Vector3(float(at[0]), float(at[1]), float(at[2]))
