## Performs the chosen attack and waits for its recovery to end.
@tool
extends BTAction

@export var attack_var: StringName = &"attack"

var _started := false


func _generate_name() -> String:
	return "Attack"


func _enter() -> void:
	_started = false


func _tick(_delta: float) -> Status:
	var creature := agent as Creature
	if not _started:
		var attack: AttackData = blackboard.get_var(attack_var, null, false)
		if attack == null or not creature.start_attack(attack):
			return FAILURE
		_started = true
		return RUNNING
	return RUNNING if creature.is_attacking() else SUCCESS


func _exit() -> void:
	# Interrupted by a higher branch (stun, yield): stop the swing too.
	var creature := agent as Creature
	if creature.is_attacking() and get_status() != SUCCESS:
		creature.cancel_attack()
