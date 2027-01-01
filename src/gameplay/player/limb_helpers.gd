## Keeps the volume of arms and legs when they twist and bend.
##
## The new Wren skeleton (tools/blender/wren/scheletro.py) has extra bones that no
## clip animates. Three twist bones per limb segment share out the roll, so a
## turned hand does not wring the wrist. One half bone per joint turns by half of
## the bend and moves out a few millimetres, so elbows and knees stay round.
## This is the same rule as `aiuti` in that script: change both together.
## It must be the last modifier that touches the limbs. Cost: 32 bones a frame.
class_name LimbHelpers
extends SkeletonModifier3D

const SIDES := ["L", "R"]
const TWIST_BONES := 3
## Segment, and the bone whose roll it shares. Upper segments undo their own roll
## toward the body, lower ones take on the roll of the hand or the foot.
const SEGMENTS := {
	"upper_arm": "upper_arm",
	"forearm": "hand",
	"thigh": "thigh",
	"shin": "foot",
}
## Half bone, and the bone whose bend drives it.
const JOINTS := {"elbow": "forearm", "knee": "shin", "deltoid": "upper_arm", "glute": "thigh"}

## How far (metres) each half bone moves out when the joint is bent at 90 degrees.
## A negative value draws it in: the cloth at the knee would swell otherwise.
@export var bulge: Dictionary[String, float] = {
	"elbow": 0.006,
	"knee": -0.014,
	"deltoid": 0.006,
	"glute": 0.012,
}

## Entries of driver, bone and share of the roll.
var _twists: Array[Dictionary] = []
## Entries of driver, bone and bulge name.
var _joints: Array[Dictionary] = []


## Adds the modifier to `skeleton` when it has the helper bones, or returns null.
static func attach(skeleton: Skeleton3D) -> LimbHelpers:
	var helpers := LimbHelpers.new()
	helpers.name = "LimbHelpers"
	helpers._find_bones(skeleton)
	if helpers._twists.is_empty() and helpers._joints.is_empty():
		helpers.free()
		return null
	skeleton.add_child(helpers)
	return helpers


## Roll of `turn` around the bone's own axis (+Y), in radians from -PI to PI.
static func roll(turn: Quaternion) -> float:
	return wrapf(2.0 * atan2(turn.y, turn.w), -PI, PI)


## `turn` without its roll: only the bend of the joint.
## Always the short way round: the long one would push the half bone to the wrong side.
static func bend(turn: Quaternion) -> Quaternion:
	var bent := turn * Quaternion(Vector3.UP, -roll(turn))
	return -bent if bent.w < 0.0 else bent


## Offset of a half bone for a joint bent by `bent`, away from the inside of the bend.
static func offset(bent: Quaternion, amount: float) -> Vector3:
	var angle := bent.get_angle()
	if angle < 0.01:
		return Vector3.ZERO
	var inward := bent.get_axis().cross(Vector3.UP)
	return Quaternion.IDENTITY.slerp(bent, 0.5) * inward * -amount * (1.0 - cos(angle))


func _find_bones(skeleton: Skeleton3D) -> void:
	for side: String in SIDES:
		for segment: String in SEGMENTS:
			var driver := skeleton.find_bone("DEF-%s.%s" % [SEGMENTS[segment], side])
			var undoes: bool = SEGMENTS[segment] == segment
			for n in range(1, TWIST_BONES + 1):
				var bone := skeleton.find_bone("DEF-%s.tw%d.%s" % [segment, n, side])
				if driver >= 0 and bone >= 0:
					var share := float(n - TWIST_BONES - 1 if undoes else n) / TWIST_BONES
					_twists.append({"driver": driver, "bone": bone, "share": share})
		for joint: String in JOINTS:
			var driver := skeleton.find_bone("DEF-%s.%s" % [JOINTS[joint], side])
			var bone := skeleton.find_bone("DEF-%s.%s" % [joint, side])
			if driver >= 0 and bone >= 0:
				_joints.append({"driver": driver, "bone": bone, "joint": joint})


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null:
		return
	for twist in _twists:
		var turn := Quaternion(
			Vector3.UP, roll(_turn_from_rest(skeleton, twist.driver)) * twist.share
		)
		skeleton.set_bone_pose_rotation(twist.bone, _rest_turn(skeleton, twist.bone) * turn)
	for joint in _joints:
		var bent := bend(_turn_from_rest(skeleton, joint.driver))
		var rest := skeleton.get_bone_rest(joint.bone)
		var half := Quaternion.IDENTITY.slerp(bent, 0.5)
		skeleton.set_bone_pose_rotation(joint.bone, _rest_turn(skeleton, joint.bone) * half)
		skeleton.set_bone_pose_position(
			joint.bone, rest * offset(bent, bulge.get(joint.joint, 0.0))
		)


func _rest_turn(skeleton: Skeleton3D, bone: int) -> Quaternion:
	return skeleton.get_bone_rest(bone).basis.get_rotation_quaternion()


func _turn_from_rest(skeleton: Skeleton3D, bone: int) -> Quaternion:
	return _rest_turn(skeleton, bone).inverse() * skeleton.get_bone_pose_rotation(bone)
