## The mapinguari's single eye follows Wren, on top of whatever the clip does with the head. It
## darts and stops like an eye, it does not glide.
class_name MapinguariEye
extends SkeletonModifier3D

const BONE := "eye.R"
## The way the pupil looks in the rest pose of the model.
const PUPIL := Vector3(0.0, 0.0, 1.0)
## Degrees the ball can turn before the pupil goes under the lids.
const REACH := 24.0
const SPEED := 340.0
## The eye moves again only when the prey has left it by this many degrees.
const SLACK := 2.5
const TARGET_HEIGHT := 1.4

var owner_creature: Creature

var _turn := Vector3.ZERO
var _goal := Vector3.ZERO


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	var bone := skeleton.find_bone(BONE)
	if bone < 0 or owner_creature == null:
		return
	var pose := skeleton.get_bone_global_pose(bone)
	var wanted := Vector3.ZERO
	var prey := owner_creature.target()
	if is_instance_valid(prey) and not owner_creature.resolve.has_yielded():
		var look := pose.basis * (skeleton.get_bone_global_rest(bone).basis.inverse() * PUPIL)
		var at := skeleton.to_local(prey.global_position + Vector3.UP * TARGET_HEIGHT)
		wanted = SasabonsamGaze.turn_between(look, at - pose.origin, deg_to_rad(REACH))
	if _goal.distance_to(wanted) > deg_to_rad(SLACK):
		_goal = wanted
	_turn = _turn.move_toward(_goal, deg_to_rad(SPEED) * delta)
	if _turn.length() < 0.001:
		return
	pose.basis = Basis(_turn.normalized(), _turn.length()) * pose.basis
	skeleton.set_bone_global_pose(bone, pose)
