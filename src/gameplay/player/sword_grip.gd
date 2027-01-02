## The right hand of the realistic Wren on the hilt: whenever a clip closes it on the sword, the
## fingers wrap the grip the way a real hand does, the hilt across the palm and the thumb over
## the index finger. Blows, drawing and sheathing already carry the arm that goes with this hold;
## in every other clip the wrist turns a little to keep the point where it belongs.
##
## The hold comes from `tools/blender/wren/gioco/impugna.py`, the arms from `polsi.py` there.
class_name SwordGrip
extends SkeletonModifier3D

const DATA := preload("res://assets/art/3d/characters/wren/definitivo/wren_impugnatura.json")
## How far from the fist of the clips (radians) the hand no longer counts as closed.
const OPEN := 0.45
## The finger that says how closed the hand is.
const GAUGE := &"DEF-f_middle.02.R"

## 1 with the sword in hand, or still in the sheath and about to leave it.
var held := 0.0
## Where the wrist brings the point: 1 lowered, 0 as in the clip, -1 raised to clear the ground.
var lowered := 0.0
## The sword in the axes of the bone of the hand.
var sword := _transform(DATA.data["destra"]["spada"])

var _bones: PackedInt32Array = []
var _fingers: Array[Quaternion] = []
var _gauge := -1
var _hand := -1
var _fist := _turn(DATA.data["pugno"][String(GAUGE)])
var _low := _turn(DATA.data["abbassata"])
var _high := _turn(DATA.data["alta"])


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null:
		return
	if _gauge < 0:
		_find_bones(skeleton)
	var share := closeness(skeleton.get_bone_pose_rotation(_gauge), _fist) * held
	if share <= 0.0:
		return
	for i in _bones.size():
		var now := skeleton.get_bone_pose_rotation(_bones[i])
		skeleton.set_bone_pose_rotation(_bones[i], now.slerp(_fingers[i], share))
	if lowered != 0.0:
		var aim := _low if lowered > 0.0 else _high
		var wrist := Quaternion.IDENTITY.slerp(aim, absf(lowered) * share)
		skeleton.set_bone_pose_rotation(_hand, skeleton.get_bone_pose_rotation(_hand) * wrist)


## 1 on the fist of the clips, 0 from OPEN on. Pure.
static func closeness(now: Quaternion, fist: Quaternion) -> float:
	return 1.0 - smoothstep(0.0, OPEN, now.angle_to(fist))


func _find_bones(skeleton: Skeleton3D) -> void:
	_gauge = skeleton.find_bone(GAUGE)
	_hand = skeleton.find_bone(&"DEF-hand.R")
	var fingers: Dictionary = DATA.data["destra"]["dita"]
	for bone: String in fingers:
		_bones.append(skeleton.find_bone(bone))
		_fingers.append(_turn(fingers[bone]))


static func _turn(q: Array) -> Quaternion:
	return Quaternion(q[0], q[1], q[2], q[3]).normalized()


static func _transform(rows: Array) -> Transform3D:
	var basis := Basis(
		Vector3(rows[0][0], rows[1][0], rows[2][0]),
		Vector3(rows[0][1], rows[1][1], rows[2][1]),
		Vector3(rows[0][2], rows[1][2], rows[2][2])
	)
	return Transform3D(basis, Vector3(rows[0][3], rows[1][3], rows[2][3]))
