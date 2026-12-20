## A Passage: a line of a page that stays on Wren once the creature is back
## in the book (design/mechanics/meccaniche-di-gioco.md, section 5).
class_name PassageData
extends Resource

enum Kind { TECHNIQUE, STRIDE, SENSE }

@export var id: StringName
@export var display_name: String
@export var kind := Kind.TECHNIQUE
## Text of the Catalogued form. Annotated and Rewritten forms come later.
@export_multiline var description: String
## Flow spent by a Technique (25-100 of 100). With empty Flow, health pays.
@export var flow_cost: float = 25.0
## Inkweight: 1 small, 2 large, 3 huge or colossal creature.
@export_range(1, 3) var inkweight: int = 2
@export var cooldown: float = 8.0
@export var radius: float = 5.0
@export var poise_damage: float = 40.0
