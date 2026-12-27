## Runs toward the target until the chosen attack is in reach.
@tool
extends BTAction

## Metres its way bends for a body right against it.
const ASIDE := 9.0

@export var target_var: StringName = &"target"
@export var attack_var: StringName = &"attack"
## Gives up after this many seconds so the attack choice is refreshed.
@export var timeout: float = 4.0


func _generate_name() -> String:
	return "Approach"


func _tick(delta: float) -> Status:
	var creature := agent as Creature
	var foe: Node3D = blackboard.get_var(target_var, null, false)
	var attack: AttackData = blackboard.get_var(attack_var, null, false)
	if foe == null or attack == null or get_elapsed_time() > timeout:
		creature.stop()
		return FAILURE
	if creature.distance_to(foe) <= attack.reach * 0.9:
		creature.stop()
		return SUCCESS
	# Round the others on its way in, not through them.
	var aside := ElbowRoom.push(creature) * ASIDE
	creature.move_toward_point(foe.global_position + aside, creature.data.run_speed, delta)
	return RUNNING
