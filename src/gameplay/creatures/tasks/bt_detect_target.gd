## Looks for the player. On sight (or when hurt) stores it as `target`.
@tool
extends BTCondition

@export var target_var: StringName = &"target"
@export var group: StringName = &"player"


func _generate_name() -> String:
	return "DetectTarget"


func _tick(_delta: float) -> Status:
	var creature := agent as Creature
	if blackboard.get_var(target_var, null, false) != null:
		return SUCCESS
	for node in agent.get_tree().get_nodes_in_group(group):
		var foe := node as Node3D
		if foe == null:
			continue
		if foe.has_method("is_targetable_by_creatures") and not foe.is_targetable_by_creatures():
			continue
		var hurt := creature.resolve.ratio() < 1.0
		var close := creature.distance_to(foe) < creature.data.sight_range * 0.5
		if creature.can_see(foe) or (hurt and close):
			blackboard.set_var(target_var, foe)
			GameSession.bestiary.sight(creature.data.id)
			return SUCCESS
	return FAILURE
