extends GdUnitTestSuite
## A looping clip ends in the pose it starts from (AnimationEdits.close_loop).

const AnimationEdits := preload("res://src/gameplay/player/animation_edits.gd")


func after_test() -> void:
	OldWren.restore()


func test_the_end_of_a_loop_meets_its_start() -> void:
	var clip := Animation.new()
	clip.length = 2.0
	var hips := clip.add_track(Animation.TYPE_POSITION_3D)
	clip.position_track_insert_key(hips, 0.0, Vector3(0, 0.76, 0))
	clip.position_track_insert_key(hips, 1.0, Vector3(0, 1.0, 0))
	clip.position_track_insert_key(hips, 2.0, Vector3(0, 0.84, 0))
	var arm := clip.add_track(Animation.TYPE_ROTATION_3D)
	clip.rotation_track_insert_key(arm, 0.0, Quaternion(Vector3.RIGHT, 0.2))
	clip.rotation_track_insert_key(arm, 2.0, Quaternion(Vector3.RIGHT, 0.5))
	AnimationEdits.close_loop(clip)
	assert_vector(clip.position_track_interpolate(hips, 0.0)).is_equal(Vector3(0, 0.76, 0))
	assert_float(clip.position_track_interpolate(hips, 1.0).y).is_equal_approx(0.96, 0.001)
	assert_float(clip.position_track_interpolate(hips, 2.0).y).is_equal_approx(0.76, 0.001)
	var first := clip.rotation_track_interpolate(arm, 0.0)
	assert_float(first.angle_to(clip.rotation_track_interpolate(arm, 2.0))).is_less(0.001)


func test_wren_does_not_jump_at_every_turn_of_her_climb() -> void:
	OldWren.use()
	var player := (
		auto_free((load("res://src/gameplay/player/player.tscn") as PackedScene).instantiate())
		as Player
	)
	add_child(player)
	var animator := player.find_children("*", "PlayerAnimator", true, false)[0] as PlayerAnimator
	var clip := animator.animation_player.get_animation(&"Climb")
	for track in clip.get_track_count():
		if clip.track_get_type(track) != Animation.TYPE_POSITION_3D:
			continue
		var from := clip.position_track_interpolate(track, 0.0)
		assert_float(from.distance_to(clip.position_track_interpolate(track, clip.length))).is_less(
			0.002
		)
