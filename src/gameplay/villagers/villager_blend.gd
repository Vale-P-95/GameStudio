## Leads a villager from one clip into the next: at the change it keeps how far the body is from the
## new clip, and how fast it was moving, and lets both fade away. Unlike a cross-fade it can be
## interrupted at any moment by another clip without a jerk. First of the modifiers.
class_name VillagerBlend
extends SkeletonModifier3D

## The fading ends after this many times its own time (1/rate).
const LASTS := 9.0
## Faster than this a bone was not moving, it was put there (rad/s).
const FASTEST := 14.0

var _rate := 13.0
var _hips := -1
var _last: Array[Quaternion] = []
var _before: Array[Quaternion] = []
var _gaps := PackedVector3Array()
var _speeds := PackedVector3Array()
var _hips_last := Vector3.ZERO
var _hips_before := Vector3.ZERO
var _hips_gap := Vector3.ZERO
var _hips_speed := Vector3.ZERO
var _starts := false
var _left := 0.0


func configure(skeleton: Skeleton3D, seconds: float) -> void:
	_rate = 4.0 / maxf(seconds, 0.01)
	_hips = skeleton.find_bone("DEF-hips")
	_gaps.resize(skeleton.get_bone_count())
	_speeds.resize(skeleton.get_bone_count())


## To be called when another clip starts.
func start() -> void:
	_starts = not _last.is_empty()


## The body was moved elsewhere, out of sight: there is nothing to blend from.
func forget() -> void:
	_starts = false
	_left = 0.0
	_last.clear()


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	var count := skeleton.get_bone_count()
	if _last.is_empty():
		_last.resize(count)
		for bone in count:
			_last[bone] = skeleton.get_bone_pose_rotation(bone)
		_before = _last.duplicate()
		_hips_last = skeleton.get_bone_pose_position(_hips)
		_hips_before = _hips_last
		return
	if delta <= 0.0:
		# Asked again in the same frame: the same pose.
		_show_last(skeleton)
		return
	if _starts:
		_measure(skeleton, delta)
	_left -= delta
	var fades := exp(-_rate * delta) if _left > 0.0 else 0.0
	for bone in count:
		var turned := skeleton.get_bone_pose_rotation(bone)
		if _left > 0.0:
			var push := (_speeds[bone] + _gaps[bone] * _rate) * delta
			_gaps[bone] = (_gaps[bone] + push) * fades
			_speeds[bone] = (_speeds[bone] - push * _rate) * fades
			var angle := _gaps[bone].length()
			if angle > 0.0001:
				turned = Quaternion(_gaps[bone] / angle, angle) * turned
				skeleton.set_bone_pose_rotation(bone, turned)
		_before[bone] = _last[bone]
		_last[bone] = turned
	var at := skeleton.get_bone_pose_position(_hips)
	if _left > 0.0:
		var push := (_hips_speed + _hips_gap * _rate) * delta
		_hips_gap = (_hips_gap + push) * fades
		_hips_speed = (_hips_speed - push * _rate) * fades
		at += _hips_gap
		skeleton.set_bone_pose_position(_hips, at)
	_hips_before = _hips_last
	_hips_last = at


func _show_last(skeleton: Skeleton3D) -> void:
	if _left <= 0.0 and not _starts:
		return
	for bone in skeleton.get_bone_count():
		skeleton.set_bone_pose_rotation(bone, _last[bone])
	skeleton.set_bone_pose_position(_hips, _hips_last)


## How far the body is from the clip that starts, and how fast it was going.
func _measure(skeleton: Skeleton3D, delta: float) -> void:
	_starts = false
	_left = LASTS / _rate
	for bone in skeleton.get_bone_count():
		_gaps[bone] = _turn(skeleton.get_bone_pose_rotation(bone), _last[bone])
		_speeds[bone] = (_turn(_before[bone], _last[bone]) / delta).limit_length(FASTEST)
	_hips_gap = _hips_last - skeleton.get_bone_pose_position(_hips)
	_hips_speed = (_hips_last - _hips_before) / delta


## The turn from `a` to `b` the short way, as axis times angle.
static func _turn(a: Quaternion, b: Quaternion) -> Vector3:
	var by := b * a.inverse()
	if by.w < 0.0:
		by = -by
	var way := Vector3(by.x, by.y, by.z)
	var half := way.length()
	return way * (2.0 if half < 0.00001 else 2.0 * atan2(half, by.w) / half)
