extends GdUnitTestSuite
## Kappa and Humbaba play the clips of their own refined model: one per attack,
## on the timeline of its AttackData, and none of them may jerk or drift.

const CREATURES := [["kappa"], ["humbaba"]]
const LOOPS: Array[StringName] = [&"Idle", &"Walk", &"Run"]
const TIRED: Array[StringName] = [&"TiredIdle", &"TiredWalk"]
const ONE_SHOTS: Array[StringName] = [&"Attack", &"Hit", &"Yield", &"Roar"]
## Largest turn of a bone between two frames at 60 fps, degrees. The fastest
## real move is the thigh of the kappa's scamper, 31; a snap is above.
const MAX_STEP := 36.0


func _spawn(id: String) -> Creature:
	var path := "res://src/gameplay/creatures/%s/%s.tscn" % [id, id]
	var creature: Creature = auto_free((load(path) as PackedScene).instantiate())
	add_child(creature)
	return creature


func _player(creature: Creature) -> AnimationPlayer:
	return creature.find_children("*", "AnimationPlayer", true, false)[0]


@warning_ignore("unused_parameter")
# gdlint: disable=unused-argument
func test_every_clip_is_there(id: String, test_parameters := CREATURES) -> void:
	var creature := _spawn(id)
	await get_tree().process_frame
	var player := _player(creature)
	for clip in LOOPS + TIRED + ONE_SHOTS:
		assert_bool(player.has_animation(clip)).override_failure_message(clip).is_true()
	for clip in LOOPS:
		assert_int(player.get_animation(clip).loop_mode).is_equal(Animation.LOOP_LINEAR)
	assert_bool(creature.has_tired_clips).is_true()


@warning_ignore("unused_parameter")
func test_every_attack_has_a_clip_as_long_as_its_data(
	id: String, test_parameters := CREATURES
) -> void:
	var creature := _spawn(id)
	await get_tree().process_frame
	var player := _player(creature)
	for attack in creature.data.attacks:
		assert_bool(player.has_animation(attack.id)).override_failure_message(attack.id).is_true()
		var length := attack.windup + attack.active + attack.recovery
		assert_float(player.get_animation(attack.id).length).is_equal_approx(length, 0.02)


@warning_ignore("unused_parameter")
func test_no_bone_snaps_between_two_frames(id: String, test_parameters := CREATURES) -> void:
	var creature := _spawn(id)
	await get_tree().process_frame
	var player := _player(creature)
	for clip in player.get_animation_list():
		var animation := player.get_animation(clip)
		for track in animation.get_track_count():
			if animation.track_get_type(track) != Animation.TYPE_ROTATION_3D:
				continue
			for key in range(1, animation.track_get_key_count(track)):
				var before: Quaternion = animation.track_get_key_value(track, key - 1)
				var after: Quaternion = animation.track_get_key_value(track, key)
				var gap := (
					animation.track_get_key_time(track, key)
					- animation.track_get_key_time(track, key - 1)
				)
				var step := rad_to_deg(before.angle_to(after)) / maxf(gap * 60.0, 1.0)
				if step > MAX_STEP:
					var bone := animation.track_get_path(track).get_concatenated_subnames()
					fail("%s %s: %s turns %.1f degrees in a frame" % [id, clip, bone, step])
					return


func test_the_burning_ring_of_humbaba_glows_and_goes_out() -> void:
	var humbaba := _spawn("humbaba") as Humbaba
	await get_tree().process_frame
	var first := humbaba.find_child("Splendor_7", true, false) as MeshInstance3D
	var second := humbaba.find_child("Splendor_6", true, false) as MeshInstance3D
	assert_object(first).is_not_null()
	var glow := func(ring: MeshInstance3D) -> float:
		return (ring.get_active_material(0) as BaseMaterial3D).emission_energy_multiplier
	assert_float(glow.call(first)).is_equal(humbaba.burning_glow)
	assert_float(glow.call(second)).is_equal(humbaba.resting_glow)
	assert_array(humbaba.splendour.hide_on_break).contains([first])
	humbaba.phase = 2
	humbaba._show_splendour()
	assert_bool(first.visible).is_false()
	assert_bool(second.visible).is_true()
	assert_float(glow.call(second)).is_equal(humbaba.burning_glow)
