## Inertialization of Wren's skeleton: the animation tree cuts to the new clip at once
## and this modifier hides the cut, carrying the old pose and its velocity into an
## offset that dies out without overshoot. Nothing is delayed: the new clip plays from
## its first tick.
##
## Use: first child of the Skeleton3D (so every other modifier works on its result),
## with [member mixer] set to the AnimationTree and the skeleton's modifiers on the
## physics callback. Call [method request] when the tree is hard-switched (xfade 0).
##
## The skeleton restores the unmodified pose after its modifiers, so the output never
## feeds back into the next tick.
class_name InertialBlend
extends SkeletonModifier3D

## Time of the curve's largest answer to a unit initial velocity, as a share of it.
const VELOCITY_PEAK := 0.2
## Largest closing speed, in offsets per duration, that cannot cross zero.
const MAX_CLOSING := 2.5
## A fast closing offset may shorten its decay down to this share of the duration.
const MIN_DURATION_SHARE := 0.5
## Offsets smaller than this (radians or metres) have no side to overshoot.
const NO_DIRECTION := 0.05

## The mixer that poses the skeleton. When set, a request waits for the mixer's next
## apply, so it works whether request() comes before or after the tree's tick.
@export var mixer: AnimationMixer:
	set(value):
		if mixer != null and mixer.mixer_applied.is_connected(_on_mixer_applied):
			mixer.mixer_applied.disconnect(_on_mixer_applied)
		mixer = value
		if mixer != null:
			mixer.mixer_applied.connect(_on_mixer_applied)
## Bones whose position is blended too. Missing names are skipped.
@export var position_bones: Array[StringName] = [&"root", &"DEF-hips"]
## Applications of `mixer` after a request on which the offset is taken. A
## state machine that cuts (xfade 0) may show the new pose on the first or only
## on the second, so both take it: taking it twice is continuous.
@export var capture_applies := 2
## Furthest, in radians, that the old velocity may carry a bone off its path.
@export_range(0.0, 1.0, 0.01) var max_bulge_angle: float = 0.25
## The same for positions, in metres.
@export_range(0.0, 0.5, 0.005) var max_bulge_distance: float = 0.05


## One decaying offset: a rotation vector or a position.
class Channel:
	extends RefCounted
	var x0 := Vector3.ZERO
	var v0 := Vector3.ZERO
	var duration := 0.0
	var elapsed := 0.0

	func value() -> Vector3:
		return InertialBlend.offset_at(x0, v0, duration, elapsed)


## Bones that may not keep an offset longer than this (s), whatever is asked: a hand that has to
## take hold of something cannot be late.
var limits: Dictionary[int, float] = {}

var _rotations: Array[Channel] = []
var _positions: Dictionary[int, Channel] = {}
var _out_rotation: Array[Quaternion] = []
var _out_position: PackedVector3Array = []
var _spin: PackedVector3Array = []
var _motion: PackedVector3Array = []
var _target_rotation: Array[Quaternion] = []
var _target_position: PackedVector3Array = []
var _pending := 0.0
var _armed := false
## Captures still to make for the pending request.
var _captures := 0
## True on the tick after a capture, when the new clip's velocity is first known.
var _correct := false
var _has_history := false


## Blends from the pose now on screen into the newly switched one over `duration` seconds.
## Call it together with the switch of the tree, not ticks ahead of it.
## Calling it during a blend is continuous: it starts again from what is on screen.
func request(duration: float) -> void:
	_pending = maxf(duration, 0.0)
	_armed = mixer == null
	_captures = 1 if mixer == null else capture_applies


## Forgets the history and every offset, so the next pose shows as it is (respawn).
func reset() -> void:
	_has_history = false
	_correct = false
	_pending = 0.0
	_positions.clear()
	for channel in _rotations:
		channel.duration = 0.0


## True while some offset is still dying out, or a request waits for the new pose.
func is_blending() -> bool:
	if _pending > 0.0:
		return true
	for channel in _rotations:
		if channel.elapsed < channel.duration:
			return true
	return false


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null:
		return
	if skeleton.get_bone_count() != _rotations.size():
		_resize(skeleton.get_bone_count())
	if delta <= 0.0:
		# An extra update within a tick: show the same offsets, advance nothing.
		_show_again(skeleton)
		return
	var capture := _pending > 0.0 and _armed and _has_history
	var correct := _correct and not capture
	for bone in _rotations.size():
		_blend_rotation(skeleton, bone, delta, capture, correct)
	for name in position_bones:
		var bone := skeleton.find_bone(name)
		if bone >= 0:
			_blend_position(skeleton, bone, delta, capture, correct)
	if _armed:
		_captures -= 1
		if _captures <= 0:
			_pending = 0.0
		_armed = mixer == null and _pending > 0.0
	_correct = capture
	_has_history = true


func _blend_rotation(
	skeleton: Skeleton3D, bone: int, delta: float, capture: bool, correct: bool
) -> void:
	var target := skeleton.get_bone_pose_rotation(bone)
	var channel := _rotations[bone]
	if capture:
		var offset := rotation_vector(_out_rotation[bone] * target.inverse())
		var lasts := minf(_pending, limits.get(bone, INF))
		_start(channel, offset, _spin[bone], lasts, max_bulge_angle)
	elif correct and channel.elapsed < channel.duration:
		var turn := rotation_vector(target * _target_rotation[bone].inverse()) / delta
		var left := channel.duration - channel.elapsed
		_start(channel, channel.value(), _spin[bone] - turn, left, max_bulge_angle)
	var output := target
	if channel.elapsed < channel.duration:
		channel.elapsed += delta
		output = (from_rotation_vector(channel.value()) * target).normalized()
		skeleton.set_bone_pose_rotation(bone, output)
	if _has_history:
		_spin[bone] = rotation_vector(output * _out_rotation[bone].inverse()) / delta
	_out_rotation[bone] = output
	_target_rotation[bone] = target


func _blend_position(
	skeleton: Skeleton3D, bone: int, delta: float, capture: bool, correct: bool
) -> void:
	var target := skeleton.get_bone_pose_position(bone)
	if not _positions.has(bone):
		_positions[bone] = Channel.new()
		_out_position[bone] = target
		_target_position[bone] = target
		_motion[bone] = Vector3.ZERO
	var channel: Channel = _positions[bone]
	if capture:
		var offset := _out_position[bone] - target
		_start(channel, offset, _motion[bone], _pending, max_bulge_distance)
	elif correct and channel.elapsed < channel.duration:
		var travel := (target - _target_position[bone]) / delta
		var left := channel.duration - channel.elapsed
		_start(channel, channel.value(), _motion[bone] - travel, left, max_bulge_distance)
	var output := target
	if channel.elapsed < channel.duration:
		channel.elapsed += delta
		output = target + channel.value()
		skeleton.set_bone_pose_position(bone, output)
	_motion[bone] = (output - _out_position[bone]) / delta
	_out_position[bone] = output
	_target_position[bone] = target


func _show_again(skeleton: Skeleton3D) -> void:
	for bone in _rotations.size():
		var channel := _rotations[bone]
		if channel.elapsed < channel.duration:
			var pose := skeleton.get_bone_pose_rotation(bone)
			var shown := from_rotation_vector(channel.value()) * pose
			skeleton.set_bone_pose_rotation(bone, shown.normalized())
	for bone in _positions:
		var channel: Channel = _positions[bone]
		if channel.elapsed < channel.duration:
			var shown := skeleton.get_bone_pose_position(bone) + channel.value()
			skeleton.set_bone_pose_position(bone, shown)


func _resize(count: int) -> void:
	reset()
	_rotations.clear()
	for bone in count:
		_rotations.append(Channel.new())
	_out_rotation.resize(count)
	_target_rotation.resize(count)
	_out_position.resize(count)
	_target_position.resize(count)
	_spin.resize(count)
	_spin.fill(Vector3.ZERO)
	_motion.resize(count)


func _on_mixer_applied() -> void:
	if _pending > 0.0:
		_armed = true


static func _start(
	channel: Channel, offset: Vector3, velocity: Vector3, duration: float, bulge: float
) -> void:
	channel.x0 = offset
	channel.duration = fitted_duration(offset, velocity, duration)
	channel.v0 = limited_velocity(offset, velocity, channel.duration, bulge)
	channel.elapsed = 0.0


## The offset `time` seconds into its decay: the quintic that starts at `x0` with
## velocity `v0` and ends at zero with no velocity or acceleration. Pure.
static func offset_at(x0: Vector3, v0: Vector3, duration: float, time: float) -> Vector3:
	if duration <= 0.0 or time >= duration:
		return Vector3.ZERO
	var s := maxf(time, 0.0) / duration
	var s3 := s * s * s
	var from_offset := 1.0 + s3 * (-10.0 + s * (15.0 - 6.0 * s))
	var from_velocity := s + s3 * (-6.0 + s * (8.0 - 3.0 * s))
	return x0 * from_offset + v0 * (duration * from_velocity)


## `duration`, shortened (at most by half) when the offset is already closing too fast
## to stop at zero in that time. Pure.
static func fitted_duration(x0: Vector3, v0: Vector3, duration: float) -> float:
	var distance := x0.length()
	if distance < NO_DIRECTION:
		return duration
	var closing := -v0.dot(x0) / distance
	if closing * duration <= MAX_CLOSING * distance:
		return duration
	return maxf(MAX_CLOSING * distance / closing, duration * MIN_DURATION_SHARE)


## `v0` cut down so that nothing flings: the closing part cannot cross zero, the rest
## cannot carry the offset further than `bulge`. Pure.
static func limited_velocity(x0: Vector3, v0: Vector3, duration: float, bulge: float) -> Vector3:
	if duration <= 0.0:
		return Vector3.ZERO
	var distance := x0.length()
	var closing := Vector3.ZERO
	var other := v0
	if distance >= NO_DIRECTION:
		var side := x0 / distance
		var speed := maxf(-v0.dot(side), 0.0)
		other = v0 + side * speed
		closing = -side * minf(speed, MAX_CLOSING * distance / duration)
	return closing + other.limit_length(bulge / (VELOCITY_PEAK * duration))


## The shortest turn of `q` as axis times angle in radians. Pure.
static func rotation_vector(q: Quaternion) -> Vector3:
	var shortest := -q if q.w < 0.0 else q
	var axis := Vector3(shortest.x, shortest.y, shortest.z)
	var sine := axis.length()
	if sine < 1e-7:
		return axis * 2.0
	return axis * (2.0 * atan2(sine, shortest.w) / sine)


## The turn described by the rotation vector `v`. Pure.
static func from_rotation_vector(v: Vector3) -> Quaternion:
	var angle := v.length()
	if angle < 1e-7:
		return Quaternion.IDENTITY
	return Quaternion(v / angle, angle)
