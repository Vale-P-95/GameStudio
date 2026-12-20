## Fails, and forgets the target, when it is gone, dead or past the leash.
@tool
extends BTCondition

@export var target_var: StringName = &"target"


func _generate_name() -> String:
	return "CheckLeash"


func _tick(_delta: float) -> Status:
	var creature := agent as Creature
	var foe: Node3D = blackboard.get_var(target_var, null, false)
	var gone := foe == null or not is_instance_valid(foe)
	if not gone and foe.has_method("is_targetable_by_creatures"):
		gone = not foe.is_targetable_by_creatures()
	if gone or creature.global_position.distance_to(creature.home) > creature.data.leash_range:
		blackboard.set_var(target_var, null)
		return FAILURE
	return SUCCESS
