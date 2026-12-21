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
## Model tied onto the weapon at one of the haft's GraftSocket markers.
## Null shows nothing.
@export var visual: PackedScene
