## Wren's carried active skills (piano del combattimento B2): held Passage
## button plus a light or a heavy attack uses slot 0 or 1. Each costs Flow
## (skill_tree.json). The blows are moves like any other, built from the
## weapon in hand, and reuse its animations.
class_name ActiveSkills
extends Node

## A skill was paid for and used.
signal used(id: StringName)

const PATH := "res://src/resources/skills/%s.tres"
## Skill to the family move whose animation it borrows.
const ANIM_FROM := {
	&"charged_lunge": &"running_move",
	&"sweep": &"dodge_move",
	&"knockdown_blow": &"heavy_move",
	&"page_strike": &"page_strike_move",
}
const INK_DANCE := &"ink_dance"

## Seconds of free, chained dodges after the Ink dance.
@export var dance_time: float = 6.0

var dance_left := 0.0


func _physics_process(delta: float) -> void:
	dance_left = maxf(dance_left - delta, 0.0)


## Whether any slot holds a skill: only then the Passage button chords.
func armed() -> bool:
	return GameSession.skills.equipped.any(func(id: StringName) -> bool: return id != &"")


## Spends the Flow of the skill in `slot` and returns its blow, or null when
## there is none to strike (empty slot, not enough Flow, the Ink dance).
func take(slot: int, weapon: Weapon, stats: WeaponStats, flow: FlowComponent) -> AttackData:
	var tree := GameSession.skills
	if slot < 0 or slot >= tree.equipped.size() or weapon == null:
		return null
	var id := tree.equipped[slot]
	if id != INK_DANCE and not ANIM_FROM.has(id):
		return null
	if not flow.spend(tree.flow_cost(id)):
		return null
	used.emit(id)
	if id == INK_DANCE:
		dance_left = dance_time
		Feedback.emit(
			Feedback.Tier.MEDIUM, (get_parent() as Node3D).global_position, Feedback.GOLD, 0.0
		)
		return null
	return build(id, weapon, stats)


## The blow of skill `id` with this weapon.
static func build(id: StringName, weapon: Weapon, stats: WeaponStats) -> AttackData:
	var attack := weapon.build_attack(load(PATH % id) as AttackData, stats)
	var source := weapon.family.get(ANIM_FROM[id]) as AttackData
	if source == null:
		source = weapon.family.heavy_move
	attack.anim = source.anim
	return attack


## The stunned creature a light would turn into a page strike, or null.
static func stunned_near(from: Node3D, within: float) -> Node3D:
	for node in from.get_tree().get_nodes_in_group(LockOn.GROUP):
		var creature := node as Node3D
		if creature == null or not ("resolve" in creature):
			continue
		var resolve: Variant = creature.get("resolve")
		if resolve == null or not resolve.is_stunned():
			continue
		if creature.global_position.distance_to(from.global_position) <= within:
			return creature
	return null
