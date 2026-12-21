## One of the binder's quick tools (piano del moveset, mosse 28-31): bait,
## smoke, an offering, a bandage. Used without a menu from a 4-slot belt.
##
## Using a tool is a committed gesture of about a second (I-51): Wren slows
## down, a dodge cancels it and gives the charge back, a hit interrupts it
## and the charge is lost.
class_name QuickToolData
extends Resource

enum Kind { BAIT, SMOKE, OFFERING, BANDAGE }

@export var id: StringName
@export var display_name: String
@export var kind := Kind.BAIT
@export var icon: Texture2D
## Model Wren holds in the off hand during the gesture, centred on the fist.
## Null shows nothing.
@export var hand_model: PackedScene
## Charges restored at each rest.
@export var charges_per_rest: int = 2
## Seconds of the committed gesture before the effect.
@export var gesture_time: float = 1.0
## Walk speed multiplier during the gesture.
@export var gesture_walk: float = 0.35
@export_group("Thrown tools")
## Distance the tool lands at, or less when a locked target is closer.
@export var throw_range: float = 12.0
## Seconds the bait or the cloud stays in the world.
@export var duration: float = 15.0
## Bait: smell reach is the creature's own; smoke: cloud radius.
@export var radius: float = 5.0
## Bait: seconds a hungry creature follows it.
@export var lure_time: float = 6.0
@export_group("Offering and bandage")
## Offering: creatures that accept it (CreatureData ids).
@export var accepted_by: Array[StringName] = []
## Offering: reach in metres to the creature.
@export var offer_range: float = 3.0
## Offering: share of the creature's max Resolve lowered (a tale action,
## 0-1). Bandage: Ink restored.
@export var amount: float = 35.0
## Bandage: seconds over which the Ink comes back.
@export var heal_time: float = 3.0
