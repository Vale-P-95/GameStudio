## A breakable part of a creature (horns, spines): 2-4 per large creature.
##
## Damageable for a Hurtbox placed on the part. Every hit also lowers the
## creature's Resolve. When the part's own pool empties it breaks: a large
## posture hit, its meshes hide, and a battle-seen line is written on the
## page (design: breaking the hodag's spines writes the spines line).
class_name BreakablePart
extends Node

signal broken

@export var part_name: String = "Spines"
@export var max_hp: float = 40.0
@export var resolve: ResolveComponent
## Creature whose page receives the line.
@export var creature_id: StringName
## Page line written when the part breaks. Empty for none.
@export var line_id: StringName
@export var posture_damage_on_break: float = 60.0
## Meshes hidden once broken.
@export var hide_on_break: Array[Node3D] = []

var hp := -1.0


func _ready() -> void:
	if hp < 0.0:
		hp = max_hp


func is_broken() -> bool:
	return hp <= 0.0


func can_be_hit() -> bool:
	return resolve != null and resolve.can_be_hit()


## Damages the part with the raw hit, then forwards it to Resolve.
func apply_damage(info: DamageInfo) -> float:
	if not is_broken():
		hp = maxf(hp - info.amount, 0.0)
		if is_broken():
			_break()
	return resolve.apply_damage(info) if resolve != null else 0.0


func _break() -> void:
	for node in hide_on_break:
		node.visible = false
	if resolve != null:
		resolve.damage_posture(posture_damage_on_break)
	if line_id != &"" and creature_id != &"":
		GameSession.bestiary.add_line(creature_id, line_id)
	broken.emit()
