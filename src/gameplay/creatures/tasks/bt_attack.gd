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
		if attack == null or not creature.start_attack(_warned(creature, attack)):
			return FAILURE
		creature.last_attack = attack
		_started = true
		return RUNNING
	return RUNNING if creature.is_attacking() else SUCCESS


## An attack that starts out of the screen gives a longer tell (I-137).
func _warned(creature: Creature, attack: AttackData) -> AttackData:
	if CombatView.sees(creature.get_lock_on_point(), creature):
		return attack
	var slower: AttackData = attack.duplicate()
	slower.windup += (load(GroupRules.PATH) as GroupRules).hidden_warning
	return slower


func _exit() -> void:
	# Interrupted by a higher branch (stun, yield): stop the swing too.
	var creature := agent as Creature
	if creature.is_attacking() and get_status() != SUCCESS:
		creature.cancel_attack()
