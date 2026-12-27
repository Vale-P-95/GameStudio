## Wren astride the kelpie: thighs open over its back, shins down its flanks, leaning on the
## neck with both hands in the mane. It aims bones, so it does not care how their axes are laid.
class_name RidePose
extends SkeletonModifier3D

## Bone, its child, and the direction it takes (right, up, forward of the body); the side
## sign of `right` is that of the bone.
const AIMS: Array[Array] = [
	["DEF-spine.001", "DEF-spine.002", Vector3(0.0, 0.85, 0.5)],
	["DEF-thigh", "DEF-shin", Vector3(0.62, -0.55, 0.55)],
	["DEF-shin", "DEF-foot", Vector3(0.08, -0.95, -0.28)],
	["DEF-upper_arm", "DEF-forearm", Vector3(0.12, -0.45, 0.88)],
	["DEF-forearm", "DEF-hand", Vector3(-0.2, -0.2, 0.96)],
]


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	for aim: Array in AIMS:
		var sides: Array = [""] if (aim[0] as String).contains("spine") else [".L", ".R"]
		for side: String in sides:
			var bone := skeleton.find_bone(aim[0] + side)
			var child := skeleton.find_bone(aim[1] + side)
			if bone < 0 or child < 0:
				continue
			var want: Vector3 = aim[2]
			# Skeletons here face +Z, with their left on +X.
			var out := 1.0 if side == ".L" else -1.0
			_aim(skeleton, bone, child, Vector3(want.x * out, want.y, want.z).normalized())


func _aim(skeleton: Skeleton3D, bone: int, child: int, towards: Vector3) -> void:
	var pose := skeleton.get_bone_global_pose(bone)
	var now := (skeleton.get_bone_global_pose(child).origin - pose.origin).normalized()
	if now.is_zero_approx():
		return
	pose.basis = Basis(Quaternion(now, towards)) * pose.basis
	skeleton.set_bone_global_pose(bone, pose)
