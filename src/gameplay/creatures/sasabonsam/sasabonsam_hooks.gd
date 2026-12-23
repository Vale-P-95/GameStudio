## Breaks the iron hooks of the sasabonsam's feet over the running clip: they snap off short.
class_name SasabonsamHooks
extends SkeletonModifier3D

const HOOKS: Array[String] = ["hook_back", "hook_mid", "hook_out"]
## What is left of each hook, uneven as a break is.
const LEFT_OVER: Array[float] = [0.34, 0.22, 0.4]

var broken := false


func _process_modification_with_delta(_delta: float) -> void:
	if not broken:
		return
	var skeleton := get_skeleton()
	for side: String in [".L", ".R", "_L", "_R"]:
		for n in HOOKS.size():
			var bone := skeleton.find_bone(HOOKS[n] + side)
			if bone >= 0:
				skeleton.set_bone_pose_scale(bone, Vector3.ONE * LEFT_OVER[n])
