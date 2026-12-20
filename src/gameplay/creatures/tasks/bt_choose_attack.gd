## Picks an attack for the distance and phase and stores it as `attack`.
@tool
extends BTAction

@export var target_var: StringName = &"target"
@export var attack_var: StringName = &"attack"


func _generate_name() -> String:
	return "ChooseAttack"


func _tick(_delta: float) -> Status:
	var creature := agent as Creature
	var foe: Node3D = blackboard.get_var(target_var, null, false)
	if foe == null:
		return FAILURE
	var attack := AttackSelector.choose(
		creature.data.attacks, creature.distance_to(foe), creature.phase, creature.cooldowns
	)
	if attack == null:
		return FAILURE
	blackboard.set_var(attack_var, attack)
	return SUCCESS
