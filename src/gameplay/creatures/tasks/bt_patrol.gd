## Walks to the next patrol point, then succeeds. With no points, returns
## home. Index kept in the blackboard as `patrol_index`.
@tool
extends BTAction

@export var arrive_distance: float = 0.6


func _generate_name() -> String:
	return "Patrol"


func _tick(delta: float) -> Status:
	var creature := agent as Creature
	var point := creature.home
	var index: int = blackboard.get_var(&"patrol_index", 0, false)
	if not creature.patrol_points.is_empty():
		point = creature.patrol_points[index % creature.patrol_points.size()].global_position
	var to := point - creature.global_position
	to.y = 0.0
	if to.length() <= arrive_distance:
		creature.stop()
		blackboard.set_var(&"patrol_index", index + 1)
		return SUCCESS
	creature.move_toward_point(point, creature.data.walk_speed, delta)
	return RUNNING
