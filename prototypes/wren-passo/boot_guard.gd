## Last look at the boots, after the feet have been placed: the sole never goes
## into the ground, whatever the clip, the slope or the edge of a step asks.
##
## Add it as a child of the Skeleton3D right after FootPlanter. The toe cap
## bends up first, as a real boot does; the ankle rises for the rest.
class_name BootGuard
extends SkeletonModifier3D

const SIDES: Array[String] = ["L", "R"]
## The most the toe cap bends up for the ground (degrees).
const TOE_BEND := 40.0
## The most the ankle rises (m).
const LIFT_MAX := 0.12
## The fastest it rises (m/s): no jerk when an edge comes under the boot.
const LIFT_SPEED := 2.0
## How fast (1/s) a correction goes away.
const RELEASE := 14.0

## Physics layers of what the boot stands on.
@export_flags_3d_physics var ground_mask: int = 1
## Rest points of the sole, in the space of the skeleton: heel, toe joint, tip (left foot).
@export var heel := Vector3(0.137, 0.0, -0.128)
@export var ball := Vector3(0.159, 0.0, 0.075)
@export var tip := Vector3(0.165, 0.006, 0.165)
## Between heel and ball, and under the toes: edges of steps pass there.
@export var arch := Vector3(0.145, 0.002, -0.05)
@export var toes := Vector3(0.162, 0.002, 0.115)
## Half the width of the sole (m).
@export var half_width: float = 0.04
## Left out of the rays.
var body: CollisionObject3D

var _bend := {"L": 0.0, "R": 0.0}
var _lift := {"L": 0.0, "R": 0.0}


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null or not is_inside_tree():
		return
	for side in SIDES:
		_guard(skeleton, side, delta)


func _guard(skeleton: Skeleton3D, side: String, delta: float) -> void:
	var foot := skeleton.find_bone("DEF-foot." + side)
	var toe := skeleton.find_bone("DEF-toe." + side)
	var thigh := skeleton.find_bone("DEF-thigh." + side)
	var shin := skeleton.find_bone("DEF-shin." + side)
	if mini(mini(foot, toe), mini(thigh, shin)) < 0:
		return
	var mirror := Vector3(1.0 if side == "L" else -1.0, 1.0, 1.0)
	var foot_moved := (
		skeleton.get_bone_global_pose(foot) * skeleton.get_bone_global_rest(foot).affine_inverse()
	)
	var space := skeleton.global_transform
	var keep := exp(-RELEASE * delta)

	# Heel, arch and ball, on both sides of the toe joint: under the ground they lift the ankle.
	var up := _deep(space, foot_moved, heel, mirror)
	up = maxf(up, _deep(space, foot_moved, arch, mirror))
	up = maxf(up, _deep(space, foot_moved, ball, mirror))
	var toe_was := (
		skeleton.get_bone_global_pose(toe) * skeleton.get_bone_global_rest(toe).affine_inverse()
	)
	up = maxf(up, _deep(space, toe_was, ball + Vector3(0.0, 0.0, 0.02), mirror))
	var was: float = _lift[side]
	var lift := clampf(maxf(up, was * keep), 0.0, minf(LIFT_MAX, was + LIFT_SPEED * delta))
	_lift[side] = lift
	if lift > 0.0005:
		_raise(skeleton, thigh, shin, foot, space.basis.inverse() * Vector3(0.0, lift, 0.0))

	# The tip: the toe cap bends up as much as it needs.
	var pose := skeleton.get_bone_global_pose(toe)
	var toe_moved := pose * skeleton.get_bone_global_rest(toe).affine_inverse()
	var most := sin(deg_to_rad(TOE_BEND))
	var bend := 0.0
	for point: Vector3 in [toes, tip]:
		var under := _deep(space, toe_moved, point, mirror)
		if under > 0.0:
			bend = maxf(bend, asin(minf(under / (point.z - ball.z), most)))
	bend = maxf(bend, float(_bend[side]) * keep)
	_bend[side] = bend
	if bend > 0.001:
		var ahead := (toe_moved.basis * (tip - ball) * mirror).normalized()
		var axis := ahead.cross(space.basis.inverse() * Vector3.UP).normalized()
		pose.basis = Basis(axis, bend) * pose.basis
		skeleton.set_bone_global_pose(toe, pose)


## How deep under the ground a rest point of the sole is, over its whole width.
func _deep(space: Transform3D, moved: Transform3D, point: Vector3, mirror: Vector3) -> float:
	var deepest := -INF
	for across: float in [-half_width, 0.0, half_width]:
		var at := space * (moved * ((point + Vector3(across, 0.0, 0.0)) * mirror))
		var query := PhysicsRayQueryParameters3D.create(
			at + Vector3.UP * 0.12, at + Vector3.DOWN * 0.02, ground_mask
		)
		if body != null:
			query.exclude = [body.get_rid()]
		var hit := get_world_3d_space().intersect_ray(query)
		if not hit.is_empty() and (hit["normal"] as Vector3).y > 0.5:
			deepest = maxf(deepest, (hit["position"] as Vector3).y - at.y)
	return deepest


func get_world_3d_space() -> PhysicsDirectSpaceState3D:
	return get_skeleton().get_world_3d().direct_space_state


## Moves the ankle by `offset` (skeleton space) with the knee bending for it.
func _raise(skeleton: Skeleton3D, thigh: int, shin: int, foot: int, offset: Vector3) -> void:
	var hip := skeleton.get_bone_global_pose(thigh)
	var knee := skeleton.get_bone_global_pose(shin)
	var ankle := skeleton.get_bone_global_pose(foot)
	var solved := FootPlanter.solve_leg(
		hip.origin, knee.origin, ankle.origin, ankle.origin + offset, Vector3.BACK
	)
	var turn := Quaternion(
		(knee.origin - hip.origin).normalized(), (solved[0] - hip.origin).normalized()
	)
	skeleton.set_bone_global_pose(thigh, Transform3D(Basis(turn) * hip.basis, hip.origin))
	knee = skeleton.get_bone_global_pose(shin)
	var now := skeleton.get_bone_global_pose(foot)
	turn = Quaternion(
		(now.origin - knee.origin).normalized(), (solved[1] - knee.origin).normalized()
	)
	skeleton.set_bone_global_pose(shin, Transform3D(Basis(turn) * knee.basis, knee.origin))
	now = skeleton.get_bone_global_pose(foot)
	skeleton.set_bone_global_pose(foot, Transform3D(ankle.basis, now.origin))
