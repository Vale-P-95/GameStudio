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
## Attacks the creature loses for good once the part breaks (hodag horns: the
## charge). The part must be a child of the creature.
@export var retires_attacks: Array[StringName] = []
## The page points at this part: the perfect-dodge window (I-48) hits it harder.
@export var marked := false
## Only thrown stones damage the part (the Tarantasio's breath sacs).
@export var ranged_only := false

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
	damage_part(info)
	return resolve.apply_damage(info) if resolve != null else 0.0


## Damages the part alone, leaving Resolve as it is. Returns false when the
## part is already broken or this hit cannot hurt it.
func damage_part(info: DamageInfo) -> bool:
	if is_broken() or (ranged_only and not info.ranged):
		return false
	if resolve != null:
		PartUnderline.of(resolve).struck(self, info)
	hp = maxf(hp - part_damage(info), 0.0)
	if is_broken():
		_break()
	return true


## Damage the part itself takes from a hit, after part bonuses.
func part_damage(info: DamageInfo) -> float:
	var bonus := info.part_bonus * (info.marked_bonus if marked else 1.0)
	return info.amount * bonus


func _break() -> void:
	for node in hide_on_break:
		node.visible = false
	if resolve != null:
		resolve.damage_posture(posture_damage_on_break)
	if line_id != &"" and creature_id != &"":
		GameSession.bestiary.add_line(creature_id, line_id)
	var creature := get_parent() as Creature
	if creature != null:
		for id in retires_attacks:
			creature.cooldowns[id] = INF
	broken.emit()
