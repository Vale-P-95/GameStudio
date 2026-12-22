## Lowers the feet of a seated figure: on a bench taller than their legs the thighs slope down
## and the shins stay as the clip has them. Child of the figure's skeleton.
class_name SeatedLegs
extends SkeletonModifier3D

const LEGS := [["DEF-thigh.L", "DEF-shin.L"], ["DEF-thigh.R", "DEF-shin.R"]]
## The steepest slope of a thigh (sine): beyond this they would be standing.
const STEEPEST := 0.85

## How far down the feet go (m).
var drop := 0.0


func _process_modification_with_delta(_delta: float) -> void:
	if drop <= 0.0:
		return
	var skeleton := get_skeleton()
	for leg: Array in LEGS:
		var thigh := skeleton.find_bone(leg[0])
		var shin := skeleton.find_bone(leg[1])
		var hip_pose := skeleton.get_bone_global_pose(thigh)
		var knee_pose := skeleton.get_bone_global_pose(shin)
		var bone := knee_pose.origin - hip_pose.origin
		var turn := slope(bone, drop)
		var knee := hip_pose.origin + turn * bone
		skeleton.set_bone_global_pose(
			thigh, Transform3D(Basis(turn) * hip_pose.basis, hip_pose.origin)
		)
		skeleton.set_bone_global_pose(shin, Transform3D(knee_pose.basis, knee))


## The rotation that brings the end of `thigh` (hip to knee) `lower` metres down.
static func slope(thigh: Vector3, lower: float) -> Quaternion:
	var length := thigh.length()
	var now := -thigh.y / length
	var then := minf(now + lower / length, maxf(STEEPEST, now))
	var axis := Vector3.UP.cross(thigh).normalized()
	return Quaternion(axis, asin(then) - asin(now))
