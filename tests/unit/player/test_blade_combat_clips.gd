extends GdUnitTestSuite
## Wren's authored blade clips (wren_blade_combat.py): they exist, last as long
## as the blows they show, and never snap from one key to the next.

## Largest turn of any bone between two keys (1/60 s). A fast wrist reaches
## about 80; a limb whose roll flips turns 130 or more.
const MAX_STEP_DEGREES := 90.0
const MOVES := {
	"combat/Blade_Cut1": "res://src/resources/weapons/moves/blade_light_1.tres",
	"combat/Blade_Cut2": "res://src/resources/weapons/moves/blade_light_2.tres",
	"combat/Blade_Cut3": "res://src/resources/weapons/moves/blade_light_3.tres",
}


func _pack() -> AnimationPlayer:
	var player: AnimationPlayer = auto_free(AnimationPlayer.new())
	PlayerAnimator.add_combat_clips(player)
	return player


func test_cuts_last_as_long_as_their_blows() -> void:
	var player := _pack()
	for clip: String in MOVES:
		var attack: AttackData = load(MOVES[clip])
		assert_float(player.get_animation(clip).length).is_equal_approx(attack.total_time(), 0.02)


func test_no_bone_snaps_between_two_keys() -> void:
	var player := _pack()
	for clip: String in player.get_animation_list():
		var anim := player.get_animation(clip)
		var worst := 0.0
		for track in anim.get_track_count():
			if anim.track_get_type(track) != Animation.TYPE_ROTATION_3D:
				continue
			for key in range(1, anim.track_get_key_count(track)):
				var a: Quaternion = anim.track_get_key_value(track, key - 1)
				var b: Quaternion = anim.track_get_key_value(track, key)
				worst = maxf(worst, rad_to_deg(a.angle_to(b)))
		assert_float(worst).override_failure_message("%s turns %.0f" % [clip, worst]).is_less(
			MAX_STEP_DEGREES
		)


func test_guard_loops() -> void:
	var anim := _pack().get_animation("combat/Blade_Guard")
	assert_int(anim.loop_mode).is_equal(Animation.LOOP_LINEAR)
