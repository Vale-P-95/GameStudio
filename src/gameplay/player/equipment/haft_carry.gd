## How Wren carries a long weapon between blows. After the clips have posed
## him, the arm that holds it is bent (two bone IK) so the haft stands clear of
## legs and coat; on guard the other hand comes onto the haft too.
##
## The library clips were posed with empty hands, so without this the haft
## lies across the coat and the second hand is left in the air.
class_name HaftCarry
extends SkeletonModifier3D

enum Stance { NONE, CARRY, GUARD, BOW, LOW, WORK }

const RIGHT: Array[StringName] = [&"DEF-upper_arm.R", &"DEF-forearm.R", &"DEF-hand.R"]
const LEFT: Array[StringName] = [&"DEF-upper_arm.L", &"DEF-forearm.L", &"DEF-hand.L"]
## Metres between the two hands on the haft, on guard.
const SPREAD := 0.5
## Where the haft points when carried, in the body frame (x right, z ahead).
const CARRY_AXIS := Vector3(0.06, 1.0, 0.30)

var stance := Stance.NONE
## Share of the carry pose laid over the clip's. Blended here because the
## modifier's `influence` moves the whole arm at once on this rig.
var weight := 0.0
## Facing of Wren in the world.
var player: Player
## Grip of the right hand, and of the left, on their hand bones.
var right_socket := Transform3D.IDENTITY
var left_socket := Transform3D.IDENTITY
## Finger bone -> rotation of a closed hand, by side.
var right_fist: Dictionary[StringName, Quaternion] = {}
var left_fist: Dictionary[StringName, Quaternion] = {}


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	if stance == Stance.NONE or player == null or skeleton == null:
		return
	var clip: Dictionary[int, Quaternion] = {}
	for bone: StringName in _bones():
		var index := skeleton.find_bone(bone)
		if index >= 0:
			clip[index] = skeleton.get_bone_pose_rotation(index)
	_pose(skeleton)
	var share := smoothstep(0.0, 1.0, weight)
	for index in clip:
		var carried := skeleton.get_bone_pose_rotation(index)
		skeleton.set_bone_pose_rotation(index, clip[index].slerp(carried, share))


## Every bone the carry may turn: both arms and both fists.
func _bones() -> Array:
	return RIGHT + LEFT + right_fist.keys() + left_fist.keys()


func _pose(skeleton: Skeleton3D) -> void:
	var to_skeleton := skeleton.global_basis.orthonormalized().inverse()
	var body := body_frame(to_skeleton * player.facing(), to_skeleton * Vector3.UP)
	match stance:
		Stance.CARRY:
			var grip := _at(skeleton, RIGHT[0]) + body * Vector3(0.27, -0.37, 0.24)
			var axis := (body * CARRY_AXIS).normalized()
			_hold(skeleton, RIGHT, right_socket, grip, axis, body * Vector3(0.6, -0.6, -0.6))
			_close(skeleton, right_fist)
		Stance.GUARD:
			var chest := _at(skeleton, &"DEF-spine.003")
			var grip := chest + body * Vector3(0.20, -0.24, 0.30)
			var axis := (body * Vector3(-0.72, 0.64, 0.24)).normalized()
			_hold(skeleton, RIGHT, right_socket, grip, axis, body * Vector3(0.7, -0.7, -0.2))
			_close(skeleton, right_fist)
			var second := grip + axis * SPREAD
			_hold(skeleton, LEFT, left_socket, second, axis, body * Vector3(-0.7, -0.7, -0.2))
			_close(skeleton, left_fist)
		Stance.LOW:
			# A blade on the move: low, its point ahead and away from the legs.
			var grip := _at(skeleton, RIGHT[0]) + body * Vector3(0.22, -0.44, 0.12)
			var axis := (body * Vector3(0.40, -0.45, 0.80)).normalized()
			_hold(skeleton, RIGHT, right_socket, grip, axis, body * Vector3(0.6, -0.4, -0.7))
			_close(skeleton, right_fist)
		Stance.WORK:
			# Both palms over the bar of a machine, the thumbs toward each other.
			var into := skeleton.global_transform.affine_inverse()
			var along := (to_skeleton * player.work.bar.basis.x).normalized()
			for side: float in [-1.0, 1.0]:
				var at := player.work.bar * Vector3(player.work.apart * side, 0.0, 0.0)
				var arm := RIGHT if side < 0.0 else LEFT
				var socket := right_socket if side < 0.0 else left_socket
				var pole := body * Vector3(-0.7 * side, -0.7, -0.2)
				_hold(skeleton, arm, socket, into * at, -along * side, pole)
			_close(skeleton, right_fist)
			_close(skeleton, left_fist)
		Stance.BOW:
			var grip := _at(skeleton, LEFT[0]) + body * Vector3(-0.38, -0.36, 0.24)
			var axis := (body * Vector3(0.14, 1.0, 0.22)).normalized()
			_hold(skeleton, LEFT, left_socket, grip, axis, body * Vector3(-0.6, -0.6, -0.6))
			_close(skeleton, left_fist)


## A body frame: x to Wren's right, y up, z ahead.
static func body_frame(fwd: Vector3, up: Vector3) -> Basis:
	return Basis(fwd.cross(up).normalized(), up.normalized(), fwd.normalized())


func _at(skeleton: Skeleton3D, bone: StringName) -> Vector3:
	return skeleton.get_bone_global_pose(skeleton.find_bone(bone)).origin


## Puts the grip `socket` of an arm at `grip` with the weapon along `axis`,
## the elbow toward `pole`. The hand turns about the haft to stay in line with
## the forearm.
func _hold(
	skeleton: Skeleton3D,
	arm: Array[StringName],
	socket: Transform3D,
	grip: Vector3,
	axis: Vector3,
	pole: Vector3
) -> void:
	var upper := skeleton.find_bone(arm[0])
	var fore := skeleton.find_bone(arm[1])
	var hand := skeleton.find_bone(arm[2])
	if upper < 0 or fore < 0 or hand < 0:
		return
	var ahead := (socket.basis.orthonormalized() * Vector3.FORWARD).normalized()
	var base := Basis(Quaternion(ahead, axis))
	var turned := base
	var forearm := (grip - skeleton.get_bone_global_pose(upper).origin).normalized()
	for _pass in 3:
		turned = Basis(axis, straightest(base.y, forearm, axis)) * base
		_reach(skeleton, upper, fore, hand, grip - turned * socket.origin, pole)
		var elbow := skeleton.get_bone_global_pose(fore).origin
		forearm = (skeleton.get_bone_global_pose(hand).origin - elbow).normalized()
	var pose := skeleton.get_bone_global_pose(hand)
	pose.basis = turned.scaled_local(pose.basis.get_scale())
	skeleton.set_bone_global_pose(hand, pose)


## The turn about `axis` (rad) that brings `hand` nearest to the line of the `forearm`.
static func straightest(hand: Vector3, forearm: Vector3, axis: Vector3) -> float:
	var from := hand - axis * axis.dot(hand)
	var to := forearm - axis * axis.dot(forearm)
	return atan2(from.cross(to).dot(axis), from.dot(to))


## Two bone IK: the wrist of the arm to `wrist`.
func _reach(
	skeleton: Skeleton3D, upper: int, fore: int, hand: int, wrist: Vector3, pole: Vector3
) -> void:
	var shoulder := skeleton.get_bone_global_pose(upper).origin
	var elbow := skeleton.get_bone_global_pose(fore).origin
	var end := skeleton.get_bone_global_pose(hand).origin
	var near := shoulder.distance_to(elbow)
	var far := elbow.distance_to(end)
	var reach := clampf(shoulder.distance_to(wrist), absf(near - far) + 0.001, near + far - 0.001)
	var aim := shoulder.direction_to(wrist)
	var side := (pole - aim * aim.dot(pole)).normalized()
	var along := (near * near + reach * reach - far * far) / (2.0 * reach)
	var out := sqrt(maxf(near * near - along * along, 0.0))
	var bend := shoulder + aim * along + side * out
	_swing(skeleton, upper, elbow - shoulder, bend - shoulder)
	elbow = skeleton.get_bone_global_pose(fore).origin
	end = skeleton.get_bone_global_pose(hand).origin
	_swing(skeleton, fore, end - elbow, wrist - elbow)


func _swing(skeleton: Skeleton3D, bone: int, from: Vector3, to: Vector3) -> void:
	var turn := Quaternion(from.normalized(), to.normalized())
	var pose := skeleton.get_bone_global_pose(bone)
	pose.basis = Basis(turn) * pose.basis
	skeleton.set_bone_global_pose(bone, pose)


func _close(skeleton: Skeleton3D, fist: Dictionary[StringName, Quaternion]) -> void:
	for bone: StringName in fist:
		var index := skeleton.find_bone(bone)
		if index >= 0:
			skeleton.set_bone_pose_rotation(index, fist[bone])
