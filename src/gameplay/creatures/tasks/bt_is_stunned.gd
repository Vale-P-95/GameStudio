## Succeeds while the creature cannot act: posture broken or held by a snare.
@tool
extends BTCondition


func _generate_name() -> String:
	return "IsStunned"


func _tick(_delta: float) -> Status:
	return SUCCESS if (agent as Creature).resolve.is_incapacitated() else FAILURE
