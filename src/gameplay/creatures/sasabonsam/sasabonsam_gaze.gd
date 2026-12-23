## Turns the sasabonsam's neck and head towards `target` over the running clip, slowly and never
## past what his neck allows: his face stays on the prey while the rest of him is stone.
class_name SasabonsamGaze
extends SkeletonModifier3D

const NECK := "neck"
const HEAD := "head"
## The way his face looks in the rest pose of the model.
const FACE := Vector3(0.0, 0.0, 1.0)
## Degrees the clip can be turned away from, and degrees each second.
const REACH := 42.0
const SPEED := 70.0
## The neck takes this share of the turn, the head the rest.
const NECK_SHARE := 0.45

## Whom he looks at; null gives the head back to the clip.
var target: Node3D
## Height of the point he looks at above the feet of the target, metres.
var target_height := 1.4

var _turn := Vector3.ZERO


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	var neck := skeleton.find_bone(NECK)
	var head := skeleton.find_bone(HEAD)
	if neck < 0 or head < 0:
		return
	var pose := skeleton.get_bone_global_pose(head)
	var face := pose.basis * (skeleton.get_bone_global_rest(head).basis.inverse() * FACE)
	var wanted := Vector3.ZERO
	if is_instance_valid(target):
		var at := skeleton.to_local(target.global_position + Vector3.UP * target_height)
		wanted = turn_between(face, at - pose.origin, deg_to_rad(REACH))
	_turn = _turn.move_toward(wanted, deg_to_rad(SPEED) * delta * _ease(wanted))
	if _turn.length() < 0.001:
		return
	var axis := _turn.normalized()
	_add(skeleton, neck, Basis(axis, _turn.length() * NECK_SHARE))
	_add(skeleton, head, Basis(axis, _turn.length() * (1.0 - NECK_SHARE)))


## Slows down on arrival: a head of thirty kilos does not stop dead.
func _ease(wanted: Vector3) -> float:
	return clampf(_turn.distance_to(wanted) / 0.25, 0.02, 1.0)


## The rotation (axis by radians) from one direction to another, no longer than `limit`.
static func turn_between(from: Vector3, to: Vector3, limit: float) -> Vector3:
	var a := from.normalized()
	var b := to.normalized()
	var axis := a.cross(b)
	if axis.length() < 0.0001:
		return Vector3.ZERO
	return axis.normalized() * minf(a.angle_to(b), limit)


func _add(skeleton: Skeleton3D, bone: int, turn: Basis) -> void:
	var pose := skeleton.get_bone_global_pose(bone)
	pose.basis = turn * pose.basis
	skeleton.set_bone_global_pose(bone, pose)
