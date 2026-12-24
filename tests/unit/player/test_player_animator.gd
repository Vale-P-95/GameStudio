extends GdUnitTestSuite


func test_ground_move_is_the_blend_space() -> void:
	assert_str(String(PlayerAnimator.pick(Player.State.MOVE, true, 0.0))).is_equal("move")


func test_airborne_splits_rising_and_falling() -> void:
	assert_str(String(PlayerAnimator.pick(Player.State.MOVE, false, 3.0))).is_equal("jump")
	assert_str(String(PlayerAnimator.pick(Player.State.MOVE, false, -3.0))).is_equal("fall")


func test_actions_map_to_their_clips() -> void:
	assert_str(String(PlayerAnimator.pick(Player.State.DODGE, true, 0.0))).is_equal("roll")
	assert_str(String(PlayerAnimator.pick(Player.State.ATTACK, false, 0.0))).is_equal("attack")
	assert_str(String(PlayerAnimator.pick(Player.State.BLOCK, true, 0.0))).is_equal("guard")
	assert_str(String(PlayerAnimator.pick(Player.State.SKID, true, 0.0))).is_equal("skid")
	assert_str(String(PlayerAnimator.pick(Player.State.FORMULA, true, 0.0))).is_equal("formula")


func test_every_clip_name_is_in_the_wren_body() -> void:
	var scene: PackedScene = load("res://assets/art/3d/characters/wren/char_wren_v01.glb")
	var body := scene.instantiate()
	var player: AnimationPlayer = body.find_children("*", "AnimationPlayer", true, false)[0]
	PlayerAnimator.add_combat_clips(player)
	for clip: StringName in PlayerAnimator.CLIPS.values():
		assert_bool(player.has_animation(clip)).override_failure_message(String(clip)).is_true()
	for clip: StringName in PlayerAnimator.MOVE_POINTS:
		assert_bool(player.has_animation(clip)).override_failure_message(String(clip)).is_true()
	for clip: StringName in PlayerAnimator.FAMILY_IDLES.values():
		assert_bool(player.has_animation(clip)).override_failure_message(String(clip)).is_true()
	body.free()


func test_every_catalog_family_has_a_grip_idle() -> void:
	for family: String in ["blade", "twin", "maul", "flail", "hook", "sling", "crossbow"]:
		var clip := PlayerAnimator.idle_clip(StringName(family), &"Idle")
		assert_str(String(clip)).override_failure_message(family).is_not_equal("Idle")


func test_the_pole_idles_with_a_free_arm() -> void:
	# The two-handed library idle left the left hand open in the air and laid the haft
	# through the coat: HaftCarry holds the pole over the plain idle instead.
	assert_str(String(PlayerAnimator.idle_clip(&"pole", &"Idle"))).is_equal("Idle")


func test_unknown_family_keeps_the_plain_idle() -> void:
	assert_str(String(PlayerAnimator.idle_clip(&"lute", &"Idle"))).is_equal("Idle")


func test_attack_uses_its_own_anim_first() -> void:
	assert_str(String(PlayerAnimator.attack_state(&"thrust", &"pole"))).is_equal("thrust")


func test_attack_without_anim_uses_the_family_base_attack() -> void:
	assert_str(String(PlayerAnimator.attack_state(&"attack_x", &"maul"))).is_equal("maul_attack")
	assert_str(String(PlayerAnimator.attack_state(&"", &"crossbow"))).is_equal("crossbow_attack")
	assert_str(String(PlayerAnimator.attack_state(&"attack", &"blade"))).is_equal("blade_attack")


func test_attack_without_family_clip_falls_back_to_the_swing() -> void:
	assert_str(String(PlayerAnimator.attack_state(&"", &"lute"))).is_equal("attack")


func test_gait_points_match_the_three_player_speeds() -> void:
	var stats := PlayerStats.new()
	assert_float(PlayerAnimator.MOVE_POINTS[&"combat/Gait_Walk"]).is_equal(stats.stroll_speed)
	assert_float(PlayerAnimator.MOVE_POINTS[&"combat/Gait_Jog"]).is_equal(stats.walk_speed)
	assert_float(PlayerAnimator.MOVE_POINTS[&"combat/Gait_Sprint"]).is_equal(stats.sprint_speed)


func test_side_step_picks_its_direction() -> void:
	var all := func(_id: StringName) -> bool: return true
	assert_str(String(PlayerAnimator.step_state(Vector2(0, 1), all))).is_equal("step_fwd")
	assert_str(String(PlayerAnimator.step_state(Vector2(0, -1), all))).is_equal("step_back")
	assert_str(String(PlayerAnimator.step_state(Vector2(1, 0.2), all))).is_equal("step_right")
	assert_str(String(PlayerAnimator.step_state(Vector2(-1, -0.2), all))).is_equal("step_left")


func test_side_step_without_its_clip_is_a_low_dip_not_a_roll() -> void:
	var none := func(_id: StringName) -> bool: return false
	var id := PlayerAnimator.step_state(Vector2(1, 0), none)
	assert_str(String(id)).is_equal(String(PlayerAnimator.STEP_FALLBACK))
	assert_str(String(id)).is_not_equal("roll")


func test_gait_scale_matches_feet_to_ground_speed() -> void:
	# At rest the idle plays at its own pace.
	assert_float(PlayerAnimator.gait_time_scale(0.0)).is_equal(1.0)
	# On each gait point the clip runs at speed / natural speed.
	for clip: StringName in PlayerAnimator.NATURAL_SPEEDS:
		var speed: float = PlayerAnimator.MOVE_POINTS[clip]
		var expected := clampf(
			speed / PlayerAnimator.NATURAL_SPEEDS[clip],
			PlayerAnimator.GAIT_SCALE_MIN,
			PlayerAnimator.GAIT_SCALE_MAX
		)
		assert_float(PlayerAnimator.gait_time_scale(speed)).is_equal_approx(expected, 0.001)
	# Never outside the clamp, even far past the sprint.
	assert_float(PlayerAnimator.gait_time_scale(50.0)).is_equal(PlayerAnimator.GAIT_SCALE_MAX)


func test_the_body_pitches_into_a_start_and_back_from_a_stop() -> void:
	var full := deg_to_rad(PlayerAnimator.PUSH_PITCH_DEGREES)
	assert_float(PlayerAnimator.push_pitch(100.0)).is_equal_approx(full, 0.001)
	assert_float(PlayerAnimator.push_pitch(-100.0)).is_equal_approx(-full, 0.001)
	assert_float(PlayerAnimator.push_pitch(0.0)).is_equal(0.0)


func test_skid_uses_the_sprint_brake_when_wren_has_it() -> void:
	var with_clip := func(clip: StringName) -> bool: return clip == &"combat/Move_Stop"
	var without := func(_clip: StringName) -> bool: return false
	assert_str(PlayerAnimator.clip_for(&"skid", with_clip)).is_equal("combat/Move_Stop")
	assert_str(PlayerAnimator.clip_for(&"skid", without)).is_equal("Jump_Land")
	assert_str(PlayerAnimator.clip_for(&"roll", with_clip)).is_equal("Roll")


func test_third_wave_clips_replace_the_stand_ins() -> void:
	var all := func(_clip: StringName) -> bool: return true
	var none := func(_clip: StringName) -> bool: return false
	var expected := {
		&"vault": "Vault",
		&"ledge": "Ledge_Climb",
		&"slide": "Slide",
		&"climb": "Climb",
		&"bow": "Bow",
		&"use": "Use_Tool",
		&"hit": "Hit_Front",
		&"death": "Knock_Down",
	}
	for id: StringName in expected:
		assert_str(PlayerAnimator.clip_for(id, all)).is_equal(expected[id])
		assert_str(PlayerAnimator.clip_for(id, none)).is_equal(PlayerAnimator.CLIPS[id])


func test_amplified_pushes_only_the_named_bones_further_from_the_first_key() -> void:
	var clip := Animation.new()
	for bone in ["DEF-spine.001", "DEF-thigh.L"]:
		var track := clip.add_track(Animation.TYPE_ROTATION_3D)
		clip.track_set_path(track, NodePath("Skeleton3D:%s" % bone))
		clip.rotation_track_insert_key(track, 0.0, Quaternion.IDENTITY)
		clip.rotation_track_insert_key(track, 1.0, Quaternion(Vector3.RIGHT, deg_to_rad(40.0)))
	var bones: Array[String] = ["DEF-spine.001"]
	var out := PlayerAnimator.amplified(clip, bones, 1.5)
	var spine: Quaternion = out.track_get_key_value(0, 1)
	var thigh: Quaternion = out.track_get_key_value(1, 1)
	assert_float(rad_to_deg(spine.get_angle())).is_equal_approx(60.0, 0.1)
	assert_float(rad_to_deg(thigh.get_angle())).is_equal_approx(40.0, 0.1)
	var source_spine: Quaternion = clip.track_get_key_value(0, 1)
	assert_float(rad_to_deg(source_spine.get_angle())).is_equal_approx(40.0, 0.1)


func test_trimmed_keeps_only_the_middle_of_a_clip() -> void:
	var source := Animation.new()
	source.length = 2.0
	var track := source.add_track(Animation.TYPE_POSITION_3D)
	source.track_set_path(track, NodePath("rig:bone"))
	source.position_track_insert_key(track, 0.0, Vector3.ZERO)
	source.position_track_insert_key(track, 2.0, Vector3(2.0, 0.0, 0.0))

	var cut := PlayerAnimator.trimmed(source, 0.5, 1.5)

	assert_float(cut.length).is_equal_approx(1.0, 0.001)
	assert_float(cut.position_track_interpolate(0, 0.0).x).is_equal_approx(0.5, 0.001)
	assert_float(cut.position_track_interpolate(0, 1.0).x).is_equal_approx(1.5, 0.001)


func test_take_off_lasts_until_the_apex() -> void:
	assert_float(PlayerAnimator.rise_time(5.0, 10.0)).is_equal_approx(0.5, 0.001)
	assert_float(PlayerAnimator.rise_time(1.0, 10.0)).is_equal(PlayerAnimator.RISE_TIME_MIN)
	assert_float(PlayerAnimator.rise_time(20.0, 10.0)).is_equal(PlayerAnimator.RISE_TIME_MAX)


func test_the_landing_spring_dips_and_returns() -> void:
	var offset := 0.0
	var speed := -6.0 * FootPlanter.DIP_GAIN
	var deepest := 0.0
	for i in 90:
		var next := FootPlanter.dip_step(offset, speed, 1.0 / 60.0)
		offset = next[0]
		speed = next[1]
		deepest = minf(deepest, offset)
	assert_float(deepest).is_between(-FootPlanter.DIP_MAX, -0.08)
	assert_float(offset).is_equal_approx(0.0, 0.005)
