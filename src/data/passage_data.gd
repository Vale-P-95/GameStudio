## A Passage: a power granted by a creature's page once it is catalogued.
class_name PassageData
extends Resource

@export var id: StringName
@export var display_name: String
@export_multiline var description: String
@export var cooldown: float = 8.0
## Cost in stamina for now. Living ink as a resource is not designed yet
## (story bible: "how it is counted is for the mechanics design").
@export var stamina_cost: float = 25.0
@export var radius: float = 5.0
@export var poise_damage: float = 40.0
