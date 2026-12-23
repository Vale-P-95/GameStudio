## Keeps the drawing hand on the bowstring. After the clips have posed Wren,
## the right arm is bent (two bone IK) so the hooking fingers sit where the
## string is this frame: in every draw amount, blend and step.
class_name StringHand
extends SkeletonModifier3D

const ARM: Array[StringName] = [&"DEF-upper_arm.R", &"DEF-forearm.R"]
## The string lies across these, between the index and middle finger.
const HOOK: Array[StringName] = [&"DEF-f_index.02.R", &"DEF-f_middle.02.R"]

var bow: BowVisual


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	if bow == null or not is_instance_valid(bow) or skeleton == null:
		return
	var upper := skeleton.find_bone(ARM[0])
	var fore := skeleton.find_bone(ARM[1])
	var a := skeleton.find_bone(HOOK[0])
	var b := skeleton.find_bone(HOOK[1])
	if upper < 0 or fore < 0 or a < 0 or b < 0:
		return
	var target := skeleton.global_transform.affine_inverse() * bow.string_point()
	var grip := func() -> Vector3:
		return skeleton.get_bone_global_pose(a).origin.lerp(
			skeleton.get_bone_global_pose(b).origin, 0.5
		)
	var shoulder := skeleton.get_bone_global_pose(upper).origin
	var elbow := skeleton.get_bone_global_pose(fore).origin
	var hand: Vector3 = grip.call()
	var near := shoulder.distance_to(elbow)
	var far := elbow.distance_to(hand)
	var reach := clampf(
		shoulder.distance_to(target), absf(near - far) + 0.001, near + far - 0.001
	)
	var aim := shoulder.direction_to(target)
	# The elbow stays on the side the clip put it.
	var side := (elbow - shoulder) - aim * aim.dot(elbow - shoulder)
	if side.length_squared() < 1e-8:
		return
	var along := (near * near + reach * reach - far * far) / (2.0 * reach)
	var out := sqrt(maxf(near * near - along * along, 0.0))
	var new_elbow := shoulder + aim * along + side.normalized() * out
	_swing(skeleton, upper, elbow - shoulder, new_elbow - shoulder)
	elbow = skeleton.get_bone_global_pose(fore).origin
	_swing(skeleton, fore, Vector3(grip.call()) - elbow, target - elbow)


## Turns `bone` about its own origin so that direction `from` points along `to`,
## both in skeleton space.
func _swing(skeleton: Skeleton3D, bone: int, from: Vector3, to: Vector3) -> void:
	var turn := Quaternion(from.normalized(), to.normalized())
	var pose := skeleton.get_bone_global_pose(bone)
	pose.basis = Basis(turn) * pose.basis
	skeleton.set_bone_global_pose(bone, pose)
