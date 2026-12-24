extends GdUnitTestSuite

const WILD_MAN_CLIPS := "res://src/resources/creatures/animations/homo_salvadego_clips.res"
const MORE_CLIPS: Array[String] = [
	"res://src/resources/creatures/animations/basajaun_clips.res",
	"res://src/resources/creatures/animations/leshy_clips.res",
]
const HODAG_MODEL := "res://assets/art/creatures/hodag/hodag_rigged.glb"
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


func test_turning_on_the_spot_moves_the_feet() -> void:
	# 2 rad/s with the feet 0.9 m from the axis: they walk 1.8 m of arc a second.
	assert_float(CreatureAnimator.feet_speed(0.0, 2.0, 0.9, 2.6)).is_equal_approx(1.8, 0.001)


func test_a_fast_turn_walks_and_does_not_run() -> void:
	var speed := CreatureAnimator.feet_speed(
		0.0, 6.0, 0.9, CreatureAnimator.run_threshold(1.2, 4.0)
	)
	assert_str(String(CreatureAnimator.locomotion_clip(speed, 0.15, 1.2, 4.0))).is_equal("Walk")


func test_turning_while_running_keeps_the_run() -> void:
	assert_float(CreatureAnimator.feet_speed(5.0, 6.0, 0.9, 2.6)).is_equal(5.0)


## The feet cover the ground at every pace the creature really uses: patrol,
## chase, and both again with the posture cracked.
func test_feet_keep_up_with_the_body() -> void:
	for id: String in ["hodag", "kappa", "humbaba", "tarantasio"]:
		var scene := load("res://src/gameplay/creatures/%s/%s.tscn" % [id, id]) as PackedScene
		var creature := auto_free(scene.instantiate()) as Creature
		var feet := creature.get_node("CreatureAnimator") as CreatureAnimator
		for pace: float in [1.0, Creature.CRACKED_PACE]:
			for speed: float in [creature.data.walk_speed * pace, creature.data.run_speed * pace]:
				var clip := CreatureAnimator.locomotion_clip(
					speed, feet.idle_threshold, feet.walk_speed, feet.run_speed
				)
				var natural := feet.walk_speed if clip == &"Walk" else feet.run_speed
				var covered := (
					natural
					* CreatureAnimator.locomotion_scale(
						clip, speed, feet.walk_speed, feet.run_speed
					)
				)
				(
					assert_float(covered)
					. override_failure_message("%s a %.2f m/s copre %.2f" % [id, speed, covered])
					. is_equal_approx(speed, 0.05)
				)


func test_attack_contact_lands_at_end_of_windup() -> void:
	# 2 s clip, contact at 40 % (0.8 s), windup 0.4 s: play twice as fast.
	assert_float(CreatureAnimator.attack_scale(2.0, 0.4, 0.4)).is_equal_approx(2.0, 0.001)


func test_attack_scale_without_windup_is_normal() -> void:
	assert_float(CreatureAnimator.attack_scale(2.0, 0.4, 0.0)).is_equal(1.0)


func test_libraries_hold_the_six_clips() -> void:
	for path in [WILD_MAN_CLIPS] + MORE_CLIPS:
		var lib := load(path) as AnimationLibrary
		assert_object(lib).is_not_null()
		for clip in CLIPS:
			(
				assert_bool(lib.has_animation(clip))
				. override_failure_message(path + " " + clip)
				. is_true()
			)


func test_locomotion_loops_and_one_shots_do_not() -> void:
	var lib := load(WILD_MAN_CLIPS) as AnimationLibrary
	assert_int(lib.get_animation(&"Walk").loop_mode).is_equal(Animation.LOOP_LINEAR)
	assert_int(lib.get_animation(&"Yield").loop_mode).is_equal(Animation.LOOP_NONE)


func test_clips_stay_in_place() -> void:
	var walk := (load(WILD_MAN_CLIPS) as AnimationLibrary).get_animation(&"Walk")
	for t in walk.get_track_count():
		if walk.track_get_type(t) != Animation.TYPE_POSITION_3D:
			continue
		if not str(walk.track_get_path(t)).ends_with(":Hips"):
			continue
		var a: Vector3 = walk.track_get_key_value(t, 0)
		var b: Vector3 = walk.track_get_key_value(t, walk.track_get_key_count(t) - 1)
		assert_float(Vector2(b.x - a.x, b.z - a.z).length()).is_equal(0.0)


func _attack(windup: float, active: float, recovery: float) -> AttackData:
	var attack := AttackData.new()
	attack.windup = windup
	attack.active = active
	attack.recovery = recovery
	return attack


func test_timeline_clip_plays_at_its_own_pace() -> void:
	var speeds := CreatureAnimator.timeline_scale(1.7, _attack(0.7, 0.2, 0.8), 0.0)
	assert_float(speeds.x).is_equal_approx(1.0, 0.001)
	assert_float(speeds.y).is_equal_approx(1.0, 0.001)


func test_extra_windup_stretches_only_the_tell() -> void:
	var speeds := CreatureAnimator.timeline_scale(1.7, _attack(0.7, 0.2, 0.8), 0.3)
	assert_float(speeds.x).is_equal_approx(0.7, 0.001)
	assert_float(speeds.y).is_equal_approx(1.0, 0.001)


func test_every_hodag_attack_has_its_own_clip_on_time() -> void:
	var data := load("res://src/resources/creatures/hodag.tres") as CreatureData
	var model := (load(HODAG_MODEL) as PackedScene).instantiate()
	var player := model.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	for attack in data.attacks:
		var id := String(attack.id)
		assert_bool(player.has_animation(attack.id)).override_failure_message(id).is_true()
		var length := player.get_animation(attack.id).length
		assert_float(length).override_failure_message(id).is_equal_approx(attack.total_time(), 0.03)
	assert_bool(player.has_animation(CreatureAnimator.ROAR)).is_true()
	model.free()
