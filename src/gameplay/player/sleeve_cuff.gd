## Rolled cuffs follow the bend of the elbow, never the roll of the forearm.
##
## Cloth at the elbow folds but does not twist: bound to the forearm it was wrung like a candy
## wrapper whenever the hand turned. The bones `DEF-cuff.L/R`, made by
## tools/blender/wren/primi_piani/78_polsino_aderente.py, sit in the middle of the forearm, so
## the cuff stays centred on the arm, and take only its bend. No clip knows them, so this must
## be the last modifier that touches the arms. Cost: 2 bones a frame.
class_name SleeveCuff
extends SkeletonModifier3D

## How much of the roll of the flesh each cuff takes. The left one lies on the bracer, which is
## oval and pushes the cloth round with it; the right one lies on the skin and stays.
const ROLL := {"L": 0.6, "R": 0.0}

## Forearm, first twist bone of it (the flesh under the cuff turns with that) and cuff.
var _arms: Array[Vector3i] = []
var _rolls: Array[float] = []


## Adds the modifier to `skeleton` when it has cuff bones, or returns null.
static func attach(skeleton: Skeleton3D) -> SleeveCuff:
	var cuffs := SleeveCuff.new()
	cuffs.name = "SleeveCuff"
	for side: String in ["L", "R"]:
		var arm := Vector3i(
			skeleton.find_bone("DEF-forearm." + side),
			skeleton.find_bone("DEF-forearm.tw1." + side),
			skeleton.find_bone("DEF-cuff." + side)
		)
		if arm.x >= 0 and arm.y >= 0 and arm.z >= 0:
			cuffs._arms.append(arm)
			cuffs._rolls.append(ROLL[side])
	if cuffs._arms.is_empty():
		cuffs.free()
		return null
	skeleton.add_child(cuffs)
	return cuffs


## Rotation of the cuff for a forearm that rests at `rest` and is now at `pose`, with `roll`
## radians of roll around the arm. Pure.
static func follow(rest: Quaternion, pose: Quaternion, roll := 0.0) -> Quaternion:
	return rest * LimbHelpers.bend(rest.inverse() * pose) * Quaternion(Vector3.UP, roll)


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null:
		return
	for i in _arms.size():
		var arm := _arms[i]
		var fore := skeleton.get_bone_rest(arm.x)
		var flesh_rest := fore * skeleton.get_bone_rest(arm.y)
		var flesh := skeleton.get_bone_pose(arm.x) * skeleton.get_bone_pose(arm.y)
		var roll := LimbHelpers.roll(
			(flesh_rest.basis.inverse() * flesh.basis).get_rotation_quaternion()
		)
		skeleton.set_bone_pose_rotation(
			arm.z,
			follow(
				fore.basis.get_rotation_quaternion(),
				skeleton.get_bone_pose_rotation(arm.x),
				roll * _rolls[i]
			)
		)
		skeleton.set_bone_pose_position(
			arm.z, flesh * (flesh_rest.affine_inverse() * skeleton.get_bone_rest(arm.z).origin)
		)
