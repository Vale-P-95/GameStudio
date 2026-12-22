extends GdUnitTestSuite

const KAPPA_CLIPS := "res://src/resources/creatures/animations/kappa_clips.res"
const WILD_MAN_CLIPS := "res://src/resources/creatures/animations/homo_salvadego_clips.res"
const MORE_CLIPS: Array[String] = [
	"res://src/resources/creatures/animations/humbaba_clips.res",
	"res://src/resources/creatures/animations/basajaun_clips.res",
	"res://src/resources/creatures/animations/leshy_clips.res",
]
const CLIPS: Array[StringName] = [&"Idle", &"Walk", &"Run", &"Attack", &"Hit", &"Yield"]


func test_standing_still_is_idle() -> void:
	assert_str(String(CreatureAnimator.locomotion_clip(0.05, 0.15, 1.2, 4.0))).is_equal("Idle")


func test_slow_pace_walks_fast_pace_runs() -> void:
	assert_str(String(CreatureAnimator.locomotion_clip(1.5, 0.15, 1.2, 4.0))).is_equal("Walk")
	assert_str(String(CreatureAnimator.locomotion_clip(3.0, 0.15, 1.2, 4.0))).is_equal("Run")


func test_walk_speeds_up_with_the_body() -> void:
	assert_float(CreatureAnimator.locomotion_scale(&"Walk", 1.8, 1.2, 4.0)).is_equal_approx(
		1.5, 0.001
	)


func test_scale_stays_readable() -> void:
	assert_float(CreatureAnimator.locomotion_scale(&"Run", 20.0, 1.2, 4.0)).is_equal(1.8)
	assert_float(CreatureAnimator.locomotion_scale(&"Idle", 3.0, 1.2, 4.0)).is_equal(1.0)


func test_attack_contact_lands_at_end_of_windup() -> void:
	# 2 s clip, contact at 40 % (0.8 s), windup 0.4 s: play twice as fast.
	assert_float(CreatureAnimator.attack_scale(2.0, 0.4, 0.4)).is_equal_approx(2.0, 0.001)


func test_attack_scale_without_windup_is_normal() -> void:
	assert_float(CreatureAnimator.attack_scale(2.0, 0.4, 0.0)).is_equal(1.0)


func test_libraries_hold_the_six_clips() -> void:
	for path in [KAPPA_CLIPS, WILD_MAN_CLIPS] + MORE_CLIPS:
		var lib := load(path) as AnimationLibrary
		assert_object(lib).is_not_null()
		for clip in CLIPS:
			(
				assert_bool(lib.has_animation(clip))
				. override_failure_message(path + " " + clip)
				. is_true()
			)


func test_locomotion_loops_and_one_shots_do_not() -> void:
	var lib := load(KAPPA_CLIPS) as AnimationLibrary
	assert_int(lib.get_animation(&"Walk").loop_mode).is_equal(Animation.LOOP_LINEAR)
	assert_int(lib.get_animation(&"Yield").loop_mode).is_equal(Animation.LOOP_NONE)


func test_clips_stay_in_place() -> void:
	var walk := (load(KAPPA_CLIPS) as AnimationLibrary).get_animation(&"Walk")
	for t in walk.get_track_count():
		if walk.track_get_type(t) != Animation.TYPE_POSITION_3D:
			continue
		if not str(walk.track_get_path(t)).ends_with(":Hips"):
			continue
		var a: Vector3 = walk.track_get_key_value(t, 0)
		var b: Vector3 = walk.track_get_key_value(t, walk.track_get_key_count(t) - 1)
		assert_float(Vector2(b.x - a.x, b.z - a.z).length()).is_equal(0.0)
