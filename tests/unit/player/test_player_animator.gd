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


func test_every_clip_name_is_in_the_mannequin() -> void:
	var scene: PackedScene = load(
		"res://assets/art/3d/characters/mannequin/char_mannequin_ual_v01.glb"
	)
	var body := scene.instantiate()
	var player: AnimationPlayer = body.find_children("*", "AnimationPlayer", true, false)[0]
	for clip: StringName in PlayerAnimator.CLIPS.values():
		assert_bool(player.has_animation(clip)).override_failure_message(String(clip)).is_true()
	for clip: StringName in PlayerAnimator.MOVE_POINTS:
		assert_bool(player.has_animation(clip)).override_failure_message(String(clip)).is_true()
	body.free()
