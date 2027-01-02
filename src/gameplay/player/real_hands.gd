## The last touch on the hands of the realistic Wren, after the clips: both palms on the bar of
## a machine (from HaftCarry), or the free hand led onto the thing she is picking up.
##
## The clip already carries the hand to where a thing usually is; here only the difference is
## added, so a plant on a slope or a jar on a higher shelf is still touched.
class_name RealHands
extends HaftCarry

## From the wrist to the finger tips that close on a thing (m).
const FINGERS := 0.155
## The clip is never bent further than this (m): beyond, the hand stays short.
const LONGEST := 0.35

## How fast the hands go to the bar of a machine and leave it (1/s).
const WORK_EASE := 4.0

## The thing to touch, in the world, and how much the hand is led onto it.
var goal := Vector3.ZERO
var lead := 0.0
var with_left := false


## Where a closed fist holds, by hand: `centro` and `asse` in the axes of the bone of the hand.
func fit(grips: Dictionary) -> void:
	right_socket = _socket(grips["R"])
	left_socket = _socket(grips["L"])


static func _socket(grip: Dictionary) -> Transform3D:
	var middle: Array = grip["centro"]
	var along: Array = grip["asse"]
	var turn := Quaternion(Vector3.FORWARD, Vector3(along[0], along[1], along[2]).normalized())
	return Transform3D(Basis(turn), Vector3(middle[0], middle[1], middle[2]))


## Brings both hands onto the bar of a machine, or lets it go.
func work(holds: bool, delta: float) -> void:
	weight = move_toward(weight, 1.0 if holds else 0.0, delta * WORK_EASE)
	stance = Stance.WORK if weight > 0.0 else Stance.NONE


func _process_modification_with_delta(delta: float) -> void:
	super(delta)
	var skeleton := get_skeleton()
	if lead <= 0.0 or skeleton == null:
		return
	var arm := LEFT if with_left else RIGHT
	var upper := skeleton.find_bone(arm[0])
	var fore := skeleton.find_bone(arm[1])
	var hand := skeleton.find_bone(arm[2])
	var pose := skeleton.get_bone_global_pose(hand)
	var tips := pose * finger_tips(skeleton, with_left)
	var short := skeleton.global_transform.affine_inverse() * goal - tips
	var shoulder := skeleton.get_bone_global_pose(upper).origin
	var elbow := skeleton.get_bone_global_pose(fore).origin
	var wrist := pose.origin + short.limit_length(LONGEST) * lead
	_reach(skeleton, upper, fore, hand, wrist, elbow - shoulder.lerp(pose.origin, 0.5))
	pose.origin = skeleton.get_bone_global_pose(hand).origin
	skeleton.set_bone_global_pose(hand, pose)


## Where the finger tips are from the bone of the hand.
static func finger_tips(skeleton: Skeleton3D, left: bool) -> Vector3:
	var side := "L" if left else "R"
	var hand := skeleton.get_bone_global_rest(skeleton.find_bone("DEF-hand." + side))
	var knuckle := skeleton.get_bone_global_rest(skeleton.find_bone("DEF-f_middle.01." + side))
	return (hand.affine_inverse() * knuckle.origin).normalized() * FINGERS


## The turn that brings the end of `arm` up to the height `least` over where it is held, and
## nothing when it is already higher. Pure.
static func lift(arm: Vector3, least: float) -> Basis:
	var axis := arm.cross(Vector3.UP)
	if arm.y >= least or axis.length() < 0.001:
		return Basis.IDENTITY
	var far := arm.length()
	return Basis(axis.normalized(), asin(clampf(least / far, -1.0, 1.0)) - asin(arm.y / far))
