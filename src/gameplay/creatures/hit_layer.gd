## A blow felt through whatever the body is doing: the Hit clip is added on top of the pose
## of the moment, only from the spine up, and the trunk twists away from the side it was
## struck on. The legs keep their own clip, so a creature hit while it runs keeps running.
##
## Runs before CreatureFooting in the skeleton's list of modifiers.
class_name HitLayer
extends SkeletonModifier3D

## Seconds a new blow takes to push out the one before it.
const TAKE_OVER := 0.08
## Seconds of the twist: how soon it is at its widest, and how fast it dies.
const TWIST_PEAK := 0.07
const TWIST_FADE := 0.16
const TWIST_LIGHT := 14.0
const TWIST_HEAVY := 26.0
const LEG_WORDS: Array[String] = ["upper.", "lower.", "foot", "toe", "thigh", "shin", "hook"]
const FRONT_LEGS: Array[String] = ["front_", "hind_"]
const TRUNK: Array[String] = ["spine", "chest", "neck"]


## One blow on its way through the body.
class Blow:
	var second := 0.0
	var weight := 1.0
	## Degrees, positive to the creature's left.
	var twist := 0.0
	## 1 = the newest; it falls to 0 when another takes over.
	var share := 1.0
	## Seconds it takes to come in: 0 for a blow, the crossfade when it goes on from a clip.
	var entry := 0.0
	var age := 0.0


var _clip: Animation
## Bone -> rotation track of the Hit clip, and the inverse of its first key.
var _tracks: Dictionary[int, int] = {}
var _start: Dictionary[int, Quaternion] = {}
var _trunk: Array[int] = []
var _blows: Array[Blow] = []


## Reads the bones above the legs from `clip`.
func configure(clip: Animation, skeleton: Skeleton3D) -> void:
	_clip = clip
	for bone in skeleton.get_bone_count():
		for word in TRUNK:
			if skeleton.get_bone_name(bone).begins_with(word):
				_trunk.append(bone)
	if clip == null:
		return
	for track in clip.get_track_count():
		if clip.track_get_type(track) != Animation.TYPE_ROTATION_3D:
			continue
		var bone_name := String(clip.track_get_path(track).get_concatenated_subnames())
		var bone := skeleton.find_bone(bone_name)
		if bone < 0 or not is_above_legs(bone_name):
			continue
		_tracks[bone] = track
		_start[bone] = clip.rotation_track_interpolate(track, 0.0).inverse()


## False for the legs and for the hips that carry them.
static func is_above_legs(bone: String) -> bool:
	if bone in ["root", "hips"]:
		return false
	for prefix in FRONT_LEGS:
		if bone.begins_with(prefix):
			return false
	for word in LEG_WORDS:
		if bone.begins_with(word):
			return false
	return true


## A blow lands. `side` is how much it pushes to the creature's left, -1 to 1; `weight` is
## the share of the Hit clip that shows, from `second` on and coming in over `entry` seconds.
func strike(side: float, heavy: bool, weight: float, second := 0.0, entry := 0.0) -> void:
	var blow := Blow.new()
	blow.weight = weight
	blow.second = second
	blow.entry = entry
	blow.twist = side * (TWIST_HEAVY if heavy else TWIST_LIGHT)
	_blows.append(blow)


func is_playing() -> bool:
	return not _blows.is_empty()


## Twist of the trunk `second` after the blow, 0 to 1: quick out, slower back.
static func twist_at(second: float) -> float:
	if second < TWIST_PEAK:
		return smoothstep(0.0, TWIST_PEAK, second)
	var after := (second - TWIST_PEAK) / TWIST_FADE
	return (1.0 + after) * exp(-after)


func _process_modification_with_delta(delta: float) -> void:
	var skeleton := get_skeleton()
	if skeleton == null or _blows.is_empty():
		return
	var length := maxf(_clip.length if _clip != null else 0.0, 0.9)
	for i in _blows.size():
		var blow := _blows[i]
		_apply(skeleton, blow)
		blow.second += delta
		blow.age += delta
		if i < _blows.size() - 1:
			blow.share -= delta / TAKE_OVER
	_blows = _blows.filter(
		func(blow: Blow) -> bool: return blow.share > 0.0 and blow.second < length
	)


func _apply(skeleton: Skeleton3D, blow: Blow) -> void:
	var share := blow.weight * blow.share
	if _clip != null and share > 0.0:
		# Out before the clip ends, so nothing is left to cut.
		share *= 1.0 - smoothstep(_clip.length * 0.7, _clip.length, blow.second)
		if blow.entry > 0.0:
			share *= minf(blow.age / blow.entry, 1.0)
		var second := minf(blow.second, _clip.length)
		for bone in _tracks:
			var turned := _start[bone] * _clip.rotation_track_interpolate(_tracks[bone], second)
			var part := Quaternion.IDENTITY.slerp(turned, share)
			skeleton.set_bone_pose_rotation(bone, skeleton.get_bone_pose_rotation(bone) * part)
	if _trunk.is_empty() or is_zero_approx(blow.twist):
		return
	var angle := deg_to_rad(blow.twist) * twist_at(blow.second) * blow.share / _trunk.size()
	for bone in _trunk:
		var up := skeleton.get_bone_global_pose(bone).basis.orthonormalized().inverse() * Vector3.UP
		var turn := Quaternion(up.normalized(), angle)
		skeleton.set_bone_pose_rotation(bone, skeleton.get_bone_pose_rotation(bone) * turn)
