## Where Wren was when the game was last saved: the land and the spot.
## Saved under "journey" by GameSession; "Continue" in the main menu reads it.
class_name Journey
extends RefCounted
const SaveRead := preload("res://src/core/save/save_read.gd")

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
	land = SaveRead.as_text(state.get("land"))
	spot = SaveRead.as_vector3(state.get("spot"))
