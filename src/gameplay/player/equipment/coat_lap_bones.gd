## Lays the front panels of a coat over the thigh when Wren crouches or tucks.
##
## The panels follow the hips and the shin a little, which looks right while
## walking but leaves the cloth behind once the thigh passes the horizontal, and
## the knee comes through. Those two shares sit on two helper bones per side,
## CLOTH-lap (child of the hips) and CLOTH-knee (child of the shin), see
## add_lap_bones.py. At rest they stay put; as the thigh rises this modifier
## carries them onto it. A third bone, CLOTH-leg, slims the hidden thigh a
## little so that it stays under the cloth. Cost: six bones a frame.
## Used by the coats that have no fold shapes yet; the others use CoatLap.
class_name CoatLapBones
extends SkeletonModifier3D

const SIDES := ["L", "R"]
## Thigh flexion (degrees from straight down) where the cloth starts to follow
## and where it lies fully on the thigh.
const FOLLOW_FROM := 60.0
const FOLLOW_FULL := 100.0
## Part of the thigh's turn the cloth keeps when it lies on it: a little less
## than all of it, so the flared hem comes down on the leg.
const DRAPE := 0.84
## Thickness of the thigh under the cloth when it is fully covered.
const SLIM := 0.75

## One entry per side: the bone indices of hips, thigh, shin, lap, knee and leg.
var _legs: Array[Dictionary] = []


## Adds the modifier to `skeleton` when it has the helper bones, or returns null.
static func attach(skeleton: Skeleton3D) -> CoatLapBones:
	var lap := CoatLapBones.new()
	lap.name = "CoatLap"
	lap._find_bones(skeleton)
	if lap._legs.is_empty():
		lap.free()
		return null
	skeleton.add_child(lap)
	return lap


## How far (0-1) the cloth follows a thigh raised by `degrees`.
static func follow_amount(degrees: float) -> float:
	return smoothstep(FOLLOW_FROM, FOLLOW_FULL, degrees)


## Flexion in degrees of a thigh, given the global poses of hips and thigh
## (both bones point along +Y; the hips face +Z).
static func flexion(hips: Transform3D, thigh: Transform3D) -> float:
	var along := hips.basis.orthonormalized().inverse() * thigh.basis.y.normalized()
	return rad_to_deg(atan2(along.z, -along.y))


func _find_bones(skeleton: Skeleton3D) -> void:
	for side: String in SIDES:
		var leg := {
			"hips": skeleton.find_bone("DEF-hips"),
			"thigh": skeleton.find_bone("DEF-thigh." + side),
			"shin": skeleton.find_bone("DEF-shin." + side),
			"lap": skeleton.find_bone("CLOTH-lap." + side),
			"knee": skeleton.find_bone("CLOTH-knee." + side),
			"leg": skeleton.find_bone("CLOTH-leg." + side),
		}
		if leg.values().min() >= 0:
			_legs.append(leg)


func _process_modification_with_delta(_delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null:
		return
	for leg in _legs:
		var hips := skeleton.get_bone_global_pose(leg.hips)
		var thigh := skeleton.get_bone_global_pose(leg.thigh)
		var follow := follow_amount(flexion(hips, thigh))
		var still := hips * skeleton.get_bone_rest(leg.lap)
		var laid := Transform3D(Basis(_turn(still).slerp(_turn(thigh), DRAPE)), thigh.origin)
		_carry(skeleton, leg.lap, hips, laid, follow)
		_carry(skeleton, leg.knee, skeleton.get_bone_global_pose(leg.shin), laid, follow)
		var slim := lerpf(1.0, SLIM, follow)
		skeleton.set_bone_pose_scale(leg.leg, Vector3(slim, 1.0, slim))


## Moves `bone` from its rest under `parent` toward `laid` by `follow`.
func _carry(
	skeleton: Skeleton3D, bone: int, parent: Transform3D, laid: Transform3D, follow: float
) -> void:
	var rest := skeleton.get_bone_rest(bone)
	var local := parent.affine_inverse() * laid
	skeleton.set_bone_pose_position(bone, rest.origin.lerp(local.origin, follow))
	skeleton.set_bone_pose_rotation(bone, _turn(rest).slerp(_turn(local), follow))


static func _turn(pose: Transform3D) -> Quaternion:
	return pose.basis.get_rotation_quaternion()
