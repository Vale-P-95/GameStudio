## A rope snare laid on the ground (armi-oggetti-valuta.md, section 7): the
## first small creature that steps in it is held for `hold_time` seconds.
##
## Creatures above `holds_up_to` walk over it and leave it set.
class_name Snare
extends Node3D

const GROUP := &"snare"
const ROPE := Color(0.45, 0.33, 0.2)

var tool: QuickToolData
## Creature in the noose, or null while the snare is set.
var caught: Creature
var _sprung := false
var _age := 0.0


## Creates a ready-to-add snare for `quick_tool`.
static func create(quick_tool: QuickToolData) -> Snare:
	var snare := Snare.new()
	snare.tool = quick_tool
	var loop := MeshInstance3D.new()
	var ring := TorusMesh.new()
	ring.outer_radius = quick_tool.radius
	ring.inner_radius = quick_tool.radius - 0.04
	loop.mesh = ring
	var material := StandardMaterial3D.new()
	material.albedo_color = ROPE
	material.roughness = 1.0
	loop.material_override = material
	loop.position.y = 0.02
	snare.add_child(loop)
	if quick_tool.hand_model != null:
		var knot := quick_tool.hand_model.instantiate() as Node3D
		# Lies flat at the edge of the loop, on its back.
		knot.rotation.x = -PI / 2.0
		knot.position = Vector3(0.0, 0.05, quick_tool.radius)
		snare.add_child(knot)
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
