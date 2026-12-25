## The weight of a moving body, worked out over its clips: the head looks into a turn before the
## trunk, the spine bends along the curve, the trunk leans into it, pitches when the body gathers
## speed or brakes, and settles after. CreatureFooting owns it and keeps the feet where they are.
class_name CreatureWeight
extends RefCounted

const GRAVITY := 9.8
const SPINE: Array[String] = ["spine", "spine_01", "spine_02", "chest"]
const NECK: Array[String] = ["neck", "neck_01", "neck_02", "head"]
## How far ahead the head and the trunk look, in seconds of the turn, and at most (radians).
const HEAD_AHEAD := 0.3
const HEAD_MOST := 0.5
const SPINE_AHEAD := 0.17
const SPINE_MOST := 0.42
## Two legs twist less than four bend.
const TWIST_ON_TWO := 0.45
## The croup stays behind on the curve, as a share of the bend.
const CROUP_BEHIND := 0.35
## Lean into the curve and pitch with the pace: share of what balance asks for, and at most.
const LEAN := 0.5
const LEAN_MOST := 0.15
const PITCH_ON_TWO := 0.3
const PITCH_ON_FOUR := 0.13
const PITCH_MOST := 0.2
## On four legs the shoulders rise with the length of the back: by no more than this, in legs, or
## the front feet would leave the ground.
const SHOULDERS_RISE := 0.1
## The neck takes back this much of the trunk's lean: the eyes stay level.
const EYES_LEVEL := 0.5
## Swings per second, for legs a metre long, and damping of each part. The head is the quickest
## and the trunk's mass the slowest, so they never start together.
const HEAD_PACE := 2.4
const SPINE_PACE := 1.5
const MASS_PACE := 1.15
const CALM := 0.9
const SETTLES := 0.6
## How fast the weight comes and goes when a blow takes the body over, per second.
const FADE := 7.0
## The measured acceleration is smoothed over this many seconds.
const FEEL := 0.06

## 1 while the body moves by itself, 0 in a blow: its clip has weight of its own.
var share := 1.0
## What is shown now, in radians: head and spine towards the left, lean to the left, pitch
## forward.
var head := 0.0
var bend := 0.0
var lean := 0.0
var pitch := 0.0

var _hips := -1
var _spine: Array[int] = []
var _neck: Array[int] = []
var _on_four := false
var _size := 1.0
## Farthest the trunk pitches: less on a long back.
var _pitch_most := PITCH_MOST
var _shown := 1.0
var _yaw := INF
var _speed := 0.0
var _gain := 0.0
var _speeds := PackedFloat64Array([0.0, 0.0, 0.0, 0.0])


func configure(skeleton: Skeleton3D, on_four: bool) -> void:
	_hips = skeleton.find_bone("hips")
	_on_four = on_four
	for part: Array in [[SPINE, _spine], [NECK, _neck]]:
		for bone_name: String in part[0]:
			var bone := skeleton.find_bone(bone_name)
			if bone >= 0:
				part[1].append(bone)
	_pitch_most = PITCH_MOST
	if on_four:
		_pitch_most = minf(PITCH_MOST, SHOULDERS_RISE / _length_of_back(skeleton))


## From the hind legs to the front ones, in legs.
static func _length_of_back(skeleton: Skeleton3D) -> float:
	var places: Array[Vector3] = []
	for bone_name: String in ["hind_upper.L", "hind_lower.L", "hind_foot.L", "front_upper.L"]:
		var bone := skeleton.find_bone(bone_name)
		if bone < 0:
			return 1.0
		places.append(skeleton.get_bone_global_rest(bone).origin)
	var leg := places[0].distance_to(places[1]) + places[1].distance_to(places[2])
	return maxf(places[0].distance_to(places[3]) / maxf(leg, 0.01), 0.1)


## Forgets the motion: after a jump of the body, or when nobody looked.
func reset() -> void:
	head = 0.0
	bend = 0.0
	lean = 0.0
	pitch = 0.0
	_yaw = INF
	_gain = 0.0
	_speeds.fill(0.0)


## Reads how the body moves: `front` is where it looks, `velocity` its pace over the ground and
## `leg` the length of its legs.
func feel(front: Vector3, velocity: Vector3, leg: float, delta: float) -> void:
	_size = maxf(leg, 0.05)
	var yaw := atan2(front.x, front.z)
	var speed := velocity.dot(front)
	if _yaw == INF:
		_yaw = yaw
		_speed = speed
	var turn := angle_difference(_yaw, yaw) / delta
	_gain = lerpf(_gain, (speed - _speed) / delta, 1.0 - exp(-delta / FEEL))
	_yaw = yaw
	_speed = speed
	_shown = lerpf(_shown, share, 1.0 - exp(-FADE * delta))
	var wide := 1.0 if _on_four else TWIST_ON_TWO
	var hold := (-PITCH_ON_FOUR if _on_four else PITCH_ON_TWO) * _shown
	head = _follow(0, head, bounded(turn * HEAD_AHEAD, HEAD_MOST) * _shown, delta)
	bend = _follow(1, bend, bounded(turn * SPINE_AHEAD, SPINE_MOST) * wide * _shown, delta)
	var curve := atan(speed * turn / GRAVITY) * LEAN
	lean = _follow(2, lean, bounded(curve, LEAN_MOST) * _shown, delta)
	pitch = _follow(3, pitch, bounded(atan(_gain / GRAVITY) * hold, _pitch_most), delta)


## Bends the body along the curve. Before the feet are looked at: those in the air go with it.
func turn_into_curve(skeleton: Skeleton3D, up: Vector3) -> void:
	if absf(bend) + absf(head) < 0.0005:
		return
	if _on_four:
		_twist(skeleton, _hips, up, -bend * CROUP_BEHIND)
	var whole := bend * (1.0 + CROUP_BEHIND) if _on_four else bend
	for bone in _spine:
		_twist(skeleton, bone, up, whole / _spine.size())
	for bone in _neck:
		_twist(skeleton, bone, up, head / _neck.size())


## Leans the trunk around the middle of its legs. After the feet were looked at: they stay.
func lean_trunk(skeleton: Skeleton3D, up: Vector3, front: Vector3) -> void:
	if _hips < 0 or absf(lean) + absf(pitch) < 0.0005:
		return
	var left := up.cross(front)
	var tilt := Basis(left, pitch) * Basis(-front, lean)
	var hips := skeleton.get_bone_global_pose(_hips)
	var pivot := up * hips.origin.dot(up) * 0.5
	hips = Transform3D(tilt * hips.basis, pivot + tilt * (hips.origin - pivot))
	skeleton.set_bone_global_pose(_hips, hips)
	for bone in _neck:
		_twist(skeleton, bone, left, -pitch * EYES_LEVEL / _neck.size())
		_twist(skeleton, bone, -front, -lean * EYES_LEVEL / _neck.size())


## Never past `most`, and slower and slower near it.
static func bounded(angle: float, most: float) -> float:
	return most * tanh(angle / most)


static func _twist(skeleton: Skeleton3D, bone: int, axis: Vector3, angle: float) -> void:
	if bone < 0:
		return
	var here := skeleton.get_bone_global_pose(bone).basis.orthonormalized()
	var turn := Quaternion((here.inverse() * axis).normalized(), angle)
	skeleton.set_bone_pose_rotation(bone, skeleton.get_bone_pose_rotation(bone) * turn)


## Exact step of a damped spring, the same at any frame rate. Big bodies are slower.
func _follow(part: int, from: float, goal: float, delta: float) -> float:
	var pace: float = [HEAD_PACE, SPINE_PACE, MASS_PACE, MASS_PACE][part]
	var damping := CALM if part < 2 else SETTLES
	var omega := TAU * pace / sqrt(_size)
	var swing := omega * sqrt(1.0 - damping * damping)
	var x := from - goal
	var v := _speeds[part]
	var b := (v + x * damping * omega) / swing
	var fade := exp(-damping * omega * delta)
	var c := cos(swing * delta)
	var s := sin(swing * delta)
	_speeds[part] = (v * c - (x * omega + v * damping) * (omega / swing) * s) * fade
	return goal + (x * c + b * s) * fade
