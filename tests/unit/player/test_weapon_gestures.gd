extends GdUnitTestSuite
## Draw and stow gestures: the clips exist, run long enough for the hand to
## reach the weapon, and animate the same bones as the combat pack.


func test_every_gesture_has_a_clip_on_the_body_bones() -> void:
	var animations: AnimationPlayer = auto_free(AnimationPlayer.new())
	PlayerAnimator.add_combat_clips(animations)
	WeaponGestures.add_clips(animations)
	var guard := animations.get_animation(&"combat/Blade_Guard")
	var known: Array[NodePath] = []
	for track in guard.get_track_count():
		known.append(guard.track_get_path(track))
	for clips: Array in WeaponGestures.CLIPS.values():
		for index in clips.size():
			assert_bool(animations.has_animation(clips[index])).is_true()
			var clip := animations.get_animation(clips[index])
			var swap: float = clip.length * WeaponGestures.SWAP[index]
			assert_float(swap).is_between(0.3, 0.9)
			for track in clip.get_track_count():
				assert_bool(known.has(clip.track_get_path(track))).is_true()


func test_the_sling_has_a_reach_to_the_belt() -> void:
	var animations: AnimationPlayer = auto_free(AnimationPlayer.new())
	WeaponGestures.add_clips(animations)
	assert_bool(animations.has_animation(WeaponGestures.HIP_CLIP)).is_true()
	var clip := animations.get_animation(WeaponGestures.HIP_CLIP)
	assert_float(clip.length * WeaponGestures.HIP_SWAP).is_between(0.1, 0.4)


func test_without_a_body_the_weapon_changes_hands_at_once() -> void:
	var animator: PlayerAnimator = auto_free(PlayerAnimator.new())
	assert_float(animator.gestures.play(true)).is_equal(0.0)
