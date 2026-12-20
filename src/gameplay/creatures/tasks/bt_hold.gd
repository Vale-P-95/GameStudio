## Stands still. Always running: the branch ends when a condition above fails.
@tool
extends BTAction


func _generate_name() -> String:
	return "Hold"


func _tick(_delta: float) -> Status:
	(agent as Creature).stop()
	return RUNNING
