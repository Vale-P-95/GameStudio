## A graft: one physical property added to a weapon (1-3 per weapon).
##
## Percentages from all grafts add up per stat and are applied once, so two
## equal grafts sum and never multiply (design section 3).
class_name Graft
extends Resource

@export var id: StringName
@export var display_name: String
@export_multiline var description: String
@export var damage_pct: float = 0.0
@export var posture_pct: float = 0.0
@export var speed_pct: float = 0.0
@export var stamina_pct: float = 0.0
@export var guard_pct: float = 0.0
## Page line Wren must have written to mount it, as "creature.line"
## (armi-oggetti-valuta.md section 12). Empty: no line needed.
@export var needs_line: StringName
## Encounter outcome needed to own it, as "creature.outcome". Empty: none.
@export var needs_outcome: StringName
## Model tied onto the weapon at one of the haft's GraftSocket markers.
## Null shows nothing.
@export var visual: PackedScene


## True when the graft asks for a written line or an outcome.
func is_gated() -> bool:
	return needs_line != &"" or needs_outcome != &""
