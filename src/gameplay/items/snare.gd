## A rope snare laid on the ground (armi-oggetti-valuta.md, section 7): the
## first small creature that steps in it is held for `hold_time` seconds.
##
## Creatures above `holds_up_to` walk over it and leave it set.
class_name Snare
extends Node3D

const GROUP := &"snare"
## Radius of the noose of the model, metres.
const MODEL_RADIUS := 0.8
const OUTLINE := 0.002

var tool: QuickToolData
## Creature in the noose, or null while the snare is set.
var caught: Creature
var _sprung := false
var _age := 0.0


## Creates a ready-to-add snare for `quick_tool`.
static func create(quick_tool: QuickToolData) -> Snare:
	var snare := Snare.new()
	snare.tool = quick_tool
	snare.add_child(KitPiece.create("snare_loop", OUTLINE, quick_tool.radius / MODEL_RADIUS))
	return snare


func _ready() -> void:
	add_to_group(GROUP)


func _physics_process(delta: float) -> void:
	_age += delta
	if _sprung:
		if not is_instance_valid(caught) or not caught.resolve.is_held():
			queue_free()
		return
	if tool.duration > 0.0 and _age >= tool.duration:
		queue_free()
		return
	for node in get_tree().get_nodes_in_group(LockOn.GROUP):
		var creature := node as Creature
		if creature != null and _catches(creature) and creature.resolve.hold_for(tool.hold_time):
			caught = creature
			_sprung = true
			Feedback.emit(Feedback.Tier.SMALL, global_position, Feedback.DUST, 0.0)
			return


func _catches(creature: Creature) -> bool:
	if creature.data == null or creature.data.size > tool.holds_up_to:
		return false
	return creature.global_position.distance_to(global_position) <= tool.radius
