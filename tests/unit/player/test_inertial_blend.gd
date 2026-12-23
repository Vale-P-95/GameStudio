## InertialBlend: the decay curve, and the modifier on a real Skeleton3D.
extends GdUnitTestSuite

const DT := 1.0 / 60.0
const HIPS := 0


## Records the pose the skin would get, after InertialBlend.
class Probe:
	extends SkeletonModifier3D
	var angle := 0.0
	var height := 0.0

	func _process_modification_with_delta(_delta: float) -> void:
		var pose := get_skeleton().get_bone_pose_rotation(0)
		angle = InertialBlend.rotation_vector(pose).y
		height = get_skeleton().get_bone_pose_position(0).y


var _skeleton: Skeleton3D
var _blend: InertialBlend
var _probe: Probe


func before_test() -> void:
	_skeleton = Skeleton3D.new()
	_skeleton.add_bone("DEF-hips")
	_skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS
	_blend = InertialBlend.new()
	_probe = Probe.new()
	_skeleton.add_child(_blend)
	_skeleton.add_child(_probe)
	add_child(_skeleton)
	auto_free(_skeleton)
	await get_tree().physics_frame


## Poses the bone as a clip would, runs one tick and returns the angle shown.
func _tick(angle: float, height: float = 0.0) -> float:
	_skeleton.set_bone_pose_rotation(HIPS, Quaternion(Vector3.UP, angle))
	_skeleton.set_bone_pose_position(HIPS, Vector3(0.0, height, 0.0))
	await get_tree().physics_frame
	return _probe.angle


func test_offset_starts_at_offset_and_velocity_and_ends_at_rest() -> void:
	var x0 := Vector3(1.0, 0.0, 0.0)
	var v0 := Vector3(0.0, 2.0, 0.0)
	assert_vector(InertialBlend.offset_at(x0, v0, 0.2, 0.0)).is_equal(x0)
	var early := (InertialBlend.offset_at(x0, v0, 0.2, 0.0001) - x0) / 0.0001
	assert_vector(early).is_equal_approx(v0, Vector3.ONE * 0.01)
	assert_vector(InertialBlend.offset_at(x0, v0, 0.2, 0.1999)).is_equal_approx(
		Vector3.ZERO, Vector3.ONE * 0.0001
	)


func test_limited_velocity_never_overshoots_zero() -> void:
	for speed: float in [0.0, 3.0, 20.0, 200.0]:
		var x0 := Vector3(0.8, 0.0, 0.0)
		var v0 := Vector3(-speed, 0.0, 0.0)
		var duration := InertialBlend.fitted_duration(x0, v0, 0.25)
		var v := InertialBlend.limited_velocity(x0, v0, duration, 0.25)
		for i in 101:
			var x := InertialBlend.offset_at(x0, v, duration, duration * i / 100.0)
			assert_float(x.x).is_greater_equal(-0.00001)


func test_limited_velocity_bounds_the_fling() -> void:
	var v := InertialBlend.limited_velocity(Vector3.ZERO, Vector3(0.0, 500.0, 0.0), 0.2, 0.25)
	for i in 101:
		var x := InertialBlend.offset_at(Vector3.ZERO, v, 0.2, 0.002 * i)
		assert_float(x.length()).is_less_equal(0.251)


func test_rotation_vector_takes_the_short_way() -> void:
	var v := InertialBlend.rotation_vector(-Quaternion(Vector3.UP, 0.5))
	assert_vector(v).is_equal_approx(Vector3(0.0, 0.5, 0.0), Vector3.ONE * 0.0001)


func test_output_is_not_fed_back_into_the_pose() -> void:
	await _tick(0.0)
	_blend.request(0.2)
	await _tick(1.0)
	assert_float(_probe.angle).is_less(0.5)
	var kept := InertialBlend.rotation_vector(_skeleton.get_bone_pose_rotation(HIPS)).y
	assert_float(kept).is_equal_approx(1.0, 0.001)


func test_switch_does_not_pop_and_settles() -> void:
	await _tick(0.0, 1.0)
	await _tick(0.0, 1.0)
	_blend.request(0.2)
	var last := await _tick(1.2, 0.6)
	assert_float(last).is_less(0.05)
	assert_float(_probe.height).is_greater(0.98)
	for i in 14:
		var now := await _tick(1.2, 0.6)
		assert_float(now - last).is_between(-0.0001, 0.2)
		last = now
	assert_float(last).is_equal_approx(1.2, 0.001)
	assert_float(_probe.height).is_equal_approx(0.6, 0.001)
	assert_bool(_blend.is_blending()).is_false()


func test_velocity_carries_through_the_switch_and_a_re_request() -> void:
	var shown: Array[float] = []
	for i in 6:
		shown.append(await _tick(0.05 * i))
	_blend.request(0.25)
	for i in 4:
		shown.append(await _tick(-0.8))
	_blend.request(0.25)
	for i in 4:
		shown.append(await _tick(0.9))
	for i in range(2, shown.size()):
		var jerk := (shown[i] - shown[i - 1]) - (shown[i - 1] - shown[i - 2])
		assert_float(absf(jerk)).is_less(0.06)


func test_moving_target_keeps_the_old_velocity() -> void:
	var last := 0.0
	for i in 5:
		last = await _tick(0.05 * i)
	_blend.request(0.25)
	for i in 3:
		var now := await _tick(1.0 - 0.05 * i)
		assert_float(now - last).is_between(0.02, 0.08)
		last = now


func test_extra_update_within_a_tick_does_not_advance() -> void:
	await _tick(0.0)
	_blend.request(0.2)
	var shown := await _tick(1.0)
	# The skeleton has restored the clip's pose: a zero-delta pass must rebuild the same one.
	_blend._process_modification_with_delta(0.0)
	var pose := _skeleton.get_bone_pose_rotation(HIPS)
	assert_float(InertialBlend.rotation_vector(pose).y).is_equal_approx(shown, 0.001)


func test_request_after_the_mixer_tick_waits_for_the_new_pose() -> void:
	var player := AnimationPlayer.new()
	var library := AnimationLibrary.new()
	for clip: Array in [["a", 0.0], ["b", 1.0]]:
		var anim := Animation.new()
		var track := anim.add_track(Animation.TYPE_ROTATION_3D)
		anim.track_set_path(track, NodePath("Skeleton:DEF-hips"))
		anim.rotation_track_insert_key(track, 0.0, Quaternion(Vector3.UP, clip[1]))
		library.add_animation(clip[0], anim)
	player.add_animation_library(&"", library)
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
	_skeleton.name = "Skeleton"
	add_child(player)
	auto_free(player)
	_blend.mixer = player
	# An AnimationPlayer shows the new clip at once: nothing to skip.
	_blend.skip_applies = 0
	player.play(&"a")
	for i in 3:
		await get_tree().physics_frame
	# Asked right after the mixer has posed "a": the request must not be spent on it.
	var switch := func() -> void:
		_blend.request(0.2)
		player.play(&"b")
	player.mixer_applied.connect(switch, CONNECT_ONE_SHOT)
	while player.current_animation != "b":
		await get_tree().physics_frame
	# The next tick poses "b": the screen must still be near "a".
	while _probe.angle == 0.0:
		await get_tree().physics_frame
	assert_float(_probe.angle).is_between(0.0, 0.1)
