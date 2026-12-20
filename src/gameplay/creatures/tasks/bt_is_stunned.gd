## Succeeds while the creature's posture is broken.
@tool
extends BTCondition


func _generate_name() -> String:
	return "IsStunned"


func _tick(_delta: float) -> Status:
	var creature := agent as Creature
	return SUCCESS if creature.resolve.is_stunned() else FAILURE
