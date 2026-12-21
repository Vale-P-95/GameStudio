## One line on a creature's page, unlocked by study (tracks, smell, ...).
##
## Lines never change the creature (D-046): `reveals` lists what a written
## line helps with, as ids read by UI, lock-on and encounters, for example
## `highlight_part:spines`, `map_hint:lair_S06g`, `prompt:tale_action:bow`.
class_name PageLineData
extends Resource

## Category shown on the placeholder of a missing line (I-38).
enum Category { APPEARANCE, PLACE, HABIT, FEAR_RESPECT, TALE }
## Seen lines are written in common ink at once; heard lines wait for Act II.
enum Kind { SEEN, HEARD }

@export var id: StringName
@export_multiline var text: String
@export var category := Category.APPEARANCE
@export var kind := Kind.SEEN
## At least two ways to write it (design rule).
@export var routes: Array[DiscoveryRoute] = []
@export var reveals: Array[StringName] = []
## Written only by a choice in dialogue (the squonk's one line): routes make
## the choice possible, they never write the line by themselves.
@export var by_choice := false
