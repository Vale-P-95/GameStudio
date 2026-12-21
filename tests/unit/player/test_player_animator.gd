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
	for clip: StringName in PlayerAnimator.CLIPS.values():
		assert_bool(player.has_animation(clip)).override_failure_message(String(clip)).is_true()
	for clip: StringName in PlayerAnimator.MOVE_POINTS:
		assert_bool(player.has_animation(clip)).override_failure_message(String(clip)).is_true()
	for clip: StringName in PlayerAnimator.FAMILY_IDLES.values():
		assert_bool(player.has_animation(clip)).override_failure_message(String(clip)).is_true()
	body.free()


func test_every_catalog_family_has_a_grip_idle() -> void:
	for family: String in ["pole", "blade", "twin", "maul", "flail", "hook", "sling", "crossbow"]:
		var clip := PlayerAnimator.idle_clip(StringName(family), &"Idle")
		assert_str(String(clip)).override_failure_message(family).is_not_equal("Idle")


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
