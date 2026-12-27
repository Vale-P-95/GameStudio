## What the first quarter hour has already taught
## (design/levels/stillmere/onboarding-15-minuti.md, sections 3 and 8).
## Saved under "onboarding", so a lesson is given once per save.
class_name OnboardingState
extends RefCounted

## Wren parried an attack for the first time.
signal first_parry
## A creature beat Wren for the first time.
signal first_defeat

const SaveRead := preload("res://src/core/save/save_read.gd")

## True once Wren has parried: the slower first tell is over.
var first_parry_done := false
## True once a creature has beaten Wren: the flight on the first defeat is spent.
var first_defeat_done := false


## Hook for Events.hit_landed: notes Wren's first parry.
func on_hit_landed(info: DamageInfo) -> void:
	if first_parry_done or not info.parried:
		return
	if info.target == null or not info.target.is_in_group(&"player"):
		return
	first_parry_done = true
	first_parry.emit()


## Marks the first defeat. Returns true only the first time.
func take_first_defeat() -> bool:
	if first_defeat_done:
		return false
	first_defeat_done = true
	first_defeat.emit()
	return true


## Save provider.
func save_state() -> Dictionary:
	return {"first_parry": first_parry_done, "first_defeat": first_defeat_done}


## Save provider.
func load_state(state: Dictionary) -> void:
	first_parry_done = SaveRead.as_bool(state.get("first_parry"))
	first_defeat_done = SaveRead.as_bool(state.get("first_defeat"))
