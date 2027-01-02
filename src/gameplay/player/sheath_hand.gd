## The left hand of the realistic Wren on the sheath: the palm on the outer face, the fingers
## round the front edge, below the mouth. The clips already bring it there; between one clip and
## the next, and while she breathes, this keeps it still on the leather and never through it.
##
## The hold comes from `tools/blender/wren/gioco/fodero.py`, and so do the arms of the clips.
class_name SheathHand
extends SkeletonModifier3D

const DATA := preload("res://assets/art/3d/characters/wren/definitivo/wren_impugnatura.json")
## Nearer than the first to its place on the sheath (m) the hand is on it; farther than the
## second it is free.
const ON := 0.02
const OFF := 0.08
## Half of the sheath across, and half of its thickness with that of a finger (m, in its own axes).
const HALF_WIDTH := 0.05
const SKIN := 0.0175
## How fast the fingers close on the sheath and open again, and the hand leaves it (1/s): it opens
## first, then goes.
const CLOSE := 8.0
const OPEN := 12.0
const LEAVE := 8.0
## How far beyond the edge a finger no longer needs to be moved (m).
const FADE := 0.03
## How fast it makes way and comes back (1/s).
const WAY := 90.0
const WAY_BACK := 12.0
const TIP := 0.021
const ARM: Array[StringName] = [&"DEF-upper_arm.L", &"DEF-forearm.L", &"DEF-hand.L"]
const FINGERS: Array[StringName] = [
	&"DEF-thumb.02.L",
	&"DEF-thumb.03.L",
	&"DEF-f_index.01.L",
	&"DEF-f_index.02.L",
	&"DEF-f_index.03.L",
	&"DEF-f_middle.02.L",
	&"DEF-f_middle.03.L",
	&"DEF-f_ring.03.L",
	&"DEF-f_pinky.01.L",
	&"DEF-f_pinky.02.L",
	&"DEF-f_pinky.03.L",
]

## 1 while a clip may have the hand on the sheath: only then it is drawn to its place. Out of the
## way it goes always, in a walk too.
var hold_share := 0.0
## The sheath in the axes of the hips.
var sheath := Transform3D.IDENTITY
## How far the hand is from its place on the sheath (m).
var away := INF

## How closed the fingers are, and how much the hand stays where it holds.
var _closed := 0.0
var _kept := 0.0
var _out := 0.0
var _hold := SwordGrip._transform(DATA.data["fodero"]["fodero"]).affine_inverse()
var _hips := -1
var _arm: PackedInt32Array = []
var _fingers: PackedInt32Array = []
var _joints: PackedInt32Array = []
var _fist: Array[Quaternion] = []
var _flat: Array[Quaternion] = []


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null:
		return
	if _hips < 0:
		_hips = skeleton.find_bone(&"DEF-hips")
		for bone in ARM:
			_arm.append(skeleton.find_bone(bone))
		for bone in FINGERS:
			_fingers.append(skeleton.find_bone(bone))
		for bone: String in DATA.data["fodero"]["dita"]:
			_joints.append(skeleton.find_bone(bone))
			_fist.append(SwordGrip._turn(DATA.data["fodero"]["dita"][bone]))
			_flat.append(SwordGrip._turn(DATA.data["fodero"]["aperta"][bone]))
	var place := skeleton.get_bone_global_pose(_hips) * sheath
	var hand := skeleton.get_bone_global_pose(_arm[2])
	var held := place * _hold
	var share := _keep(nearness(hand.origin.distance_to(held.origin)) * hold_share, delta)
	var goal := hand
	if share > 0.0:
		goal = Transform3D(
			Basis(
				hand.basis.get_rotation_quaternion().slerp(
					held.basis.get_rotation_quaternion(), share
				)
			),
			hand.origin.lerp(held.origin, share)
		)
		for i in _joints.size():
			var now := skeleton.get_bone_pose_rotation(_joints[i])
			var wanted := _flat[i].slerp(_fist[i], smoothstep(0.0, 1.0, _closed))
			skeleton.set_bone_pose_rotation(_joints[i], now.slerp(wanted, share))
	var out := 0.0
	if share < 1.0:
		var to_sheath := place.affine_inverse() * goal * hand.affine_inverse()
		out = _way_out(skeleton, to_sheath)
	_out = lerpf(_out, out, 1.0 - exp(-(WAY if out > _out else WAY_BACK) * delta))
	goal.origin += place.basis.z.normalized() * _out * (1.0 - share)
	_reach(skeleton, goal)
	away = goal.origin.distance_to(held.origin)


## How much the hand is on the sheath, from how much the clip wants it there: it stays until the
## fingers are open, and then leaves little by little.
func _keep(wanted: float, delta: float) -> float:
	var closes := wanted > 0.95
	_closed = move_toward(_closed, 1.0 if closes else 0.0, delta * (CLOSE if closes else OPEN))
	_kept = 1.0 if _closed > 0.0 else maxf(wanted, _kept - delta * LEAVE)
	return smoothstep(0.0, 1.0, _kept)


## 1 on the sheath, 0 far from it. Pure.
static func nearness(distance: float) -> float:
	return 1.0 - smoothstep(ON, OFF, distance)


## How far outwards a point of a finger must go not to be in the sheath (m). `at` is in the axes
## of the sheath: x across, y towards its point, z outwards. Pure.
static func depth(at: Vector3) -> float:
	var inside := minf(HALF_WIDTH + FADE - absf(at.x), at.y + FADE)
	return maxf(SKIN - at.z, 0.0) * smoothstep(0.0, FADE, inside)


## The same for the whole hand, when its wrist is on the outer side.
func _way_out(skeleton: Skeleton3D, to_sheath: Transform3D) -> float:
	var most := 0.0
	for bone in _fingers:
		var pose := to_sheath * skeleton.get_bone_global_pose(bone)
		most = maxf(most, maxf(depth(pose.origin), depth(pose * (Vector3.UP * TIP))))
	var wrist := (to_sheath * skeleton.get_bone_global_pose(_arm[2])).origin
	return most * smoothstep(0.0, SKIN, wrist.z) * sheath.basis.z.length()


func _reach(skeleton: Skeleton3D, goal: Transform3D) -> void:
	var a := skeleton.get_bone_global_pose(_arm[0])
	var b := skeleton.get_bone_global_pose(_arm[1])
	var c := skeleton.get_bone_global_pose(_arm[2])
	if goal.is_equal_approx(c):
		return
	var elbow := CreatureFooting.bend(a.origin, b.origin, c.origin, goal.origin)
	a.basis = Basis(CreatureFooting.turn(b.origin - a.origin, elbow - a.origin)) * a.basis
	b.basis = Basis(CreatureFooting.turn(c.origin - b.origin, goal.origin - elbow)) * b.basis
	skeleton.set_bone_global_pose(_arm[0], a)
	skeleton.set_bone_global_pose(_arm[1], Transform3D(b.basis, elbow))
	skeleton.set_bone_global_pose(_arm[2], goal)
