## The healing plants of the orchard chewed as they are (D-057 kit): one effect at
## a time, for a few minutes, never for good. It only multiplies Wren's numbers
## while it lasts, so ending it leaves them exactly as they were.
class_name Tonic
extends RefCounted

## What each plant does: seconds it lasts and factors by key. "stamina_regen",
## "climb_grip", "climb_free" and "damage_taken" are the keys the player reads.
const EFFECTS := {
	&"tidewort": {"seconds": 240.0, "stamina_regen": 1.25},
	&"limpetwort": {"seconds": 300.0, "climb_grip": 1.5, "climb_free": 1.4},
	&"harbour_holly": {"seconds": 240.0, "damage_taken": 0.9},
}

## The plant at work, or empty.
var id: StringName = &""
var seconds_left := 0.0


## Chews `plant`: it takes the place of the one before. False if it is no tonic.
func take(plant: StringName) -> bool:
	if not EFFECTS.has(plant):
		return false
	id = plant
	seconds_left = EFFECTS[plant]["seconds"]
	return true


## Counts down. True on the tick it wears off.
func tick(delta: float) -> bool:
	if id == &"":
		return false
	seconds_left -= delta
	if seconds_left > 0.0:
		return false
	clear()
	return true


func clear() -> void:
	id = &""
	seconds_left = 0.0


func factor(key: String) -> float:
	return float(EFFECTS.get(id, {}).get(key, 1.0))
