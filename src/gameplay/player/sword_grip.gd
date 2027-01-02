## The fingers of the realistic Wren on the hilt: whenever a clip closes the right hand on the
## sword, they go where they touch the grip instead of passing through it, and follow the hilt
## when the point is lowered, with a little help from the wrist. Arm and timing stay those of
## the clip.
##
## The two grips come from `tools/blender/wren/gioco/impugna.py`.
class_name SwordGrip
extends SkeletonModifier3D

const DATA := preload("res://assets/art/3d/characters/wren/definitivo/wren_impugnatura.json")
## How far from the fist of the clips (radians) the hand no longer counts as closed.
const OPEN := 0.45
## The finger that says how closed the hand is.
const GAUGE := &"DEF-f_middle.02.R"

## 1 with the sword in hand, or still in the sheath and about to leave it.
var held := 0.0
## 0 held firm for a blow, 1 with the point lowered.
var lowered := 0.0
## How closed the hand was in the last pose, 0 to 1.
var closed := 0.0
## The sword in the axes of the bone of the hand.
var firm := _transform(DATA.data["ferma"]["spada"])
var loose := _transform(DATA.data["bassa"]["spada"])

var _bones: PackedInt32Array = []
var _firm: Array[Quaternion] = []
var _loose: Array[Quaternion] = []
var _gauge := -1
var _hand := -1
var _fist := _turn(DATA.data["pugno"][String(GAUGE)])
var _wrist := _turn(DATA.data["polso"])


## Where the sword is in the hand, `low` from firm to lowered.
func sword_at(low: float) -> Transform3D:
	return firm.interpolate_with(loose, low)


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null:
		return
	if _gauge < 0:
		_find_bones(skeleton)
	closed = closeness(skeleton.get_bone_pose_rotation(_gauge), _fist)
	var share := closed * held
	if share <= 0.0:
		return
	for i in _bones.size():
		var wanted := _firm[i].slerp(_loose[i], lowered)
		var now := skeleton.get_bone_pose_rotation(_bones[i])
		skeleton.set_bone_pose_rotation(_bones[i], now.slerp(wanted, share))
	if lowered > 0.0:
		var wrist := Quaternion.IDENTITY.slerp(_wrist, lowered * share)
		skeleton.set_bone_pose_rotation(_hand, skeleton.get_bone_pose_rotation(_hand) * wrist)


## 1 on the fist of the clips, 0 from OPEN on. Pure.
static func closeness(now: Quaternion, fist: Quaternion) -> float:
	return 1.0 - smoothstep(0.0, OPEN, now.angle_to(fist))


func _find_bones(skeleton: Skeleton3D) -> void:
	_gauge = skeleton.find_bone(GAUGE)
	_hand = skeleton.find_bone(&"DEF-hand.R")
	var fingers: Dictionary = DATA.data["ferma"]["dita"]
	for bone: String in fingers:
		_bones.append(skeleton.find_bone(bone))
		_firm.append(_turn(fingers[bone]))
		_loose.append(_turn(DATA.data["bassa"]["dita"][bone]))


static func _turn(q: Array) -> Quaternion:
	return Quaternion(q[0], q[1], q[2], q[3]).normalized()


static func _transform(rows: Array) -> Transform3D:
	var basis := Basis(
		Vector3(rows[0][0], rows[1][0], rows[2][0]),
		Vector3(rows[0][1], rows[1][1], rows[2][1]),
		Vector3(rows[0][2], rows[1][2], rows[2][2])
	)
	return Transform3D(basis, Vector3(rows[0][3], rows[1][3], rows[2][3]))
