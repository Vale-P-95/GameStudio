## Succeeds while the creature's Resolve is at zero.
@tool
extends BTCondition


func _generate_name() -> String:
	return "IsYielded"


func _tick(_delta: float) -> Status:
	var creature := agent as Creature
	return SUCCESS if creature.resolve.has_yielded() else FAILURE
