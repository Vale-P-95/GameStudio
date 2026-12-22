## Builds the exhausted loops of a two-legged creature (piano A2) from its own
## Idle and Walk clips: bent back, hanging arms, heavy breathing, giving knees,
## short dragged steps. The feet follow the source clip through leg IK, so they
## stay planted. Rotations are applied in skeleton space, so it works on any rig
## with the humanoid bone names of kappa and humbaba.
##
## godot --headless -s res://tools/godot/build_tired_biped.gd -- kappa humbaba
extends SceneTree

const FPS := 60.0
const STRIDE := 0.7  ## Share of the source step; set `tired_stride` to match.
const LIFT := 0.6  ## Share of the source foot lift.
const SIDES := ["Left", "Right"]
## Neck and head pitch [neck, head, neck per breath, head per breath]. The kappa
## holds his dish level: a bowed head would read as the bow that spills it.
const HEAD := {"kappa": [-13.0, -15.0, -3.0, 2.0], "humbaba": [7.0, 1.0, -4.0, 6.0]}

var _skeleton: Skeleton3D
var _up := Vector3.UP
var _forward := Vector3.FORWARD
var _pitch_axis := Vector3.RIGHT
var _height := 1.0
var _head: Array = []


func _init() -> void:
	for id in OS.get_cmdline_user_args():
		_build(id)
	quit()


func _build(id: String) -> void:
	var scene: PackedScene = load("res://assets/ai-generated/rigs/%s_rigged.glb" % id)
	var model := scene.instantiate()
	_skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	_measure()
	_head = HEAD[id]
	var path := "res://src/resources/creatures/animations/%s_clips.res" % id
	var source: AnimationLibrary = load(path)
	var tired := AnimationLibrary.new()
	tired.add_animation(&"TiredIdle", _tired(source.get_animation(&"Idle"), false))
	tired.add_animation(&"TiredWalk", _tired(source.get_animation(&"Walk"), true))
	var out := "res://src/resources/creatures/animations/%s_tired.res" % id
	print(id, " ", error_string(ResourceSaver.save(tired, out, ResourceSaver.FLAG_COMPRESS)))
	model.free()


func _measure() -> void:
	var hips := _rest("Hips")
	var head := _rest("Head")
	_up = (head - hips).normalized()
	_up = _up.snapped(Vector3.ONE) if _up.snapped(Vector3.ONE).length() == 1.0 else _up
	var toe := _rest("LeftToeBase") - _rest("LeftFoot")
	_forward = (toe - _up * toe.dot(_up)).normalized()
	_pitch_axis = _up.cross(_forward).normalized()
	_height = (hips - _rest("LeftFoot")).dot(_up)


func _rest(bone: String) -> Vector3:
	return _skeleton.get_bone_global_rest(_skeleton.find_bone(bone)).origin


## Local transforms of every bone at time t of the source clip.
func _sample(clip: Animation, t: float) -> Array[Transform3D]:
	var pose: Array[Transform3D] = []
	for i in _skeleton.get_bone_count():
		var rest := _skeleton.get_bone_rest(i)
		var position := rest.origin
		var rotation := rest.basis.get_rotation_quaternion()
		var scale := rest.basis.get_scale()
		var bone := NodePath("Armature/Skeleton3D:%s" % _skeleton.get_bone_name(i))
		var track := clip.find_track(bone, Animation.TYPE_POSITION_3D)
		if track >= 0:
			position = clip.position_track_interpolate(track, t)
		track = clip.find_track(bone, Animation.TYPE_ROTATION_3D)
		if track >= 0:
			rotation = clip.rotation_track_interpolate(track, t)
		track = clip.find_track(bone, Animation.TYPE_SCALE_3D)
		if track >= 0:
			scale = clip.scale_track_interpolate(track, t)
		pose.append(Transform3D(Basis(rotation).scaled_local(scale), position))
	return pose


func _global(pose: Array[Transform3D], bone: int) -> Transform3D:
	var parent := _skeleton.get_bone_parent(bone)
	return pose[bone] if parent < 0 else _global(pose, parent) * pose[bone]


func _at(pose: Array[Transform3D], bone: String) -> Transform3D:
	return _global(pose, _skeleton.find_bone(bone))


## Turns a bone around its own head by a rotation given in skeleton space.
func _turn(pose: Array[Transform3D], bone: String, turn: Quaternion) -> void:
	var i := _skeleton.find_bone(bone)
	var parent := _skeleton.get_bone_parent(i)
	var frame := Quaternion.IDENTITY
	if parent >= 0:
		frame = _global(pose, parent).basis.get_rotation_quaternion()
	var scale := pose[i].basis.get_scale()
	var local := frame.inverse() * turn * frame * pose[i].basis.get_rotation_quaternion()
	pose[i].basis = Basis(local.normalized()).scaled_local(scale)


func _pitch(pose: Array[Transform3D], bone: String, degrees: float) -> void:
	_turn(pose, bone, Quaternion(_pitch_axis, deg_to_rad(degrees)))


## Mean and lowest point of each foot over the source cycle.
func _feet(clip: Animation) -> Dictionary:
	var feet := {}
	for side in SIDES:
		var total := Vector3.ZERO
		var lowest := INF
		for i in 30:
			var at := _at(_sample(clip, clip.length * i / 30.0), side + "Foot").origin
			total += at
			lowest = minf(lowest, at.dot(_up))
		feet[side] = {"mean": total / 30.0, "lowest": lowest}
	return feet


func _tired(source: Animation, walking: bool) -> Animation:
	var frames := roundi(source.length * FPS)
	var breaths := maxi(1, roundi(source.length / (0.95 if walking else 1.15)))
	var feet := _feet(source)
	var poses: Array = []
	for f in frames:
		var t := float(f) / frames
		var pose := _sample(source, t * source.length)
		# -1 lungs empty, 1 full: the in-breath is quicker than the out-breath.
		var phase := TAU * t * breaths
		var breath := sin(phase + 0.5 * sin(phase))
		var sway := sin(TAU * t)
		var targets := {}
		for side in SIDES:
			var foot := _at(pose, side + "Foot")
			var at := foot.origin
			if walking:
				var mean: Vector3 = feet[side]["mean"]
				var along := (at - mean).dot(_forward)
				var lift: float = at.dot(_up) - feet[side]["lowest"]
				at -= _forward * along * (1.0 - STRIDE) + _up * lift * (1.0 - LIFT)
			var knee := _at(pose, side + "Leg").origin
			targets[side] = {"at": at, "basis": foot.basis, "knee": knee}
		_slump(pose, breath, sway, walking)
		for side in SIDES:
			_plant(pose, side, targets[side])
		poses.append(pose)
	return _bake(source, poses)


func _slump(pose: Array[Transform3D], breath: float, sway: float, walking: bool) -> void:
	var hips := _skeleton.find_bone("Hips")
	var drop := 0.075 - 0.012 * breath
	if walking:
		drop = 0.06 - 0.008 * breath
	var shift := _pitch_axis * sway * (0.0 if walking else 0.025) - _up * drop
	pose[hips].origin += shift * _height
	_pitch(pose, "Hips", 3.0)
	_pitch(pose, "Spine02", 9.0 - 2.0 * breath)
	_pitch(pose, "Spine01", 9.0 - 3.0 * breath)
	_pitch(pose, "Spine", 7.0 - 3.5 * breath)
	_pitch(pose, "neck", _head[0] + _head[2] * breath)
	_pitch(pose, "Head", _head[1] + _head[3] * breath)
	_turn(pose, "Head", Quaternion(_forward, deg_to_rad(5.0 * sway)))
	_turn(pose, "Spine01", Quaternion(_forward, deg_to_rad(2.5 * sway)))
	for side in SIDES:
		# Shoulders sink and rise with the breath; the arms hang under them.
		_turn(pose, side + "Shoulder", _lowering(pose, side, 9.0 - 7.0 * breath))
		var arm := _at(pose, side + "Arm").origin
		var elbow := _at(pose, side + "ForeArm").origin
		var hang := Quaternion((elbow - arm).normalized(), -_up)
		_turn(pose, side + "Arm", Quaternion.IDENTITY.slerp(hang, 0.4 if walking else 0.55))
		_pitch(pose, side + "ForeArm", -6.0 - 3.0 * breath)


## Rotation that lowers a shoulder tip by the given angle.
func _lowering(pose: Array[Transform3D], side: String, degrees: float) -> Quaternion:
	var shoulder := _at(pose, side + "Shoulder").origin
	var tip := _at(pose, side + "Arm").origin
	var out := (tip - shoulder).normalized()
	var axis := out.cross(-_up).normalized()
	return Quaternion(axis, deg_to_rad(degrees))


## Two-bone leg IK: the foot goes back to its target, the knee bends forward.
func _plant(pose: Array[Transform3D], side: String, target: Dictionary) -> void:
	var hip := _at(pose, side + "UpLeg").origin
	var knee := _at(pose, side + "Leg").origin
	var foot := _at(pose, side + "Foot").origin
	var a := hip.distance_to(knee)
	var b := knee.distance_to(foot)
	var goal: Vector3 = target["at"]
	var reach := clampf(hip.distance_to(goal), absf(a - b) + 0.001, (a + b) * 0.999)
	var along := (goal - hip).normalized()
	var pole: Vector3 = target["knee"] - hip + _forward * a * 0.35
	pole = (pole - along * pole.dot(along)).normalized()
	var angle := acos(clampf((a * a + reach * reach - b * b) / (2.0 * a * reach), -1.0, 1.0))
	var new_knee := hip + (along * cos(angle) + pole * sin(angle)) * a
	_turn(
		pose, side + "UpLeg", Quaternion((knee - hip).normalized(), (new_knee - hip).normalized())
	)
	knee = _at(pose, side + "Leg").origin
	foot = _at(pose, side + "Foot").origin
	_turn(
		pose,
		side + "Leg",
		Quaternion((foot - knee).normalized(), (hip + along * reach - knee).normalized())
	)
	var now := _at(pose, side + "Foot").basis.get_rotation_quaternion()
	var wanted: Quaternion = (target["basis"] as Basis).get_rotation_quaternion()
	_turn(pose, side + "Foot", (wanted * now.inverse()).normalized())


## A copy of the source clip with every bone re-keyed at FPS.
func _bake(source: Animation, poses: Array) -> Animation:
	var clip := Animation.new()
	clip.length = source.length
	clip.loop_mode = Animation.LOOP_LINEAR
	for i in _skeleton.get_bone_count():
		var path := NodePath("Armature/Skeleton3D:%s" % _skeleton.get_bone_name(i))
		var rotation := clip.add_track(Animation.TYPE_ROTATION_3D)
		clip.track_set_path(rotation, path)
		var position := -1
		if _skeleton.get_bone_name(i) == "Hips":
			position = clip.add_track(Animation.TYPE_POSITION_3D)
			clip.track_set_path(position, path)
		for f in poses.size():
			var at := source.length * f / poses.size()
			var local: Transform3D = poses[f][i]
			clip.rotation_track_insert_key(rotation, at, local.basis.get_rotation_quaternion())
			if position >= 0:
				clip.position_track_insert_key(position, at, local.origin)
	return clip
