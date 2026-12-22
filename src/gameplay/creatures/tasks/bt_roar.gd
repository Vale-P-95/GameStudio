## The aggro bellow: stops and faces the target once per encounter.
## The hodag's tale: "Bellows, but keeps away" - a warning before the fight.
@tool
extends BTAction

@export var target_var: StringName = &"target"
@export var duration: float = 1.0

var _roared := false


func _generate_name() -> String:
	return "Roar %.1fs" % duration


func _enter() -> void:
	if _roared:
		return
	var creature := agent as Creature
	if creature.roar_duration > 0.0:
		duration = creature.roar_duration
	creature.roar_started.emit(duration)


func _tick(delta: float) -> Status:
	if _roared:
		return SUCCESS
	var creature := agent as Creature
	var foe: Node3D = blackboard.get_var(target_var, null, false)
	creature.stop()
	if foe != null:
		creature.face(foe.global_position, delta)
	if get_elapsed_time() >= duration:
		_roared = true
		Events.feedback_requested.emit(0.25, 0.0)
		creature.on_roared()
		return SUCCESS
	return RUNNING
