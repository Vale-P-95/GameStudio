extends GdUnitTestSuite
## Kappa and Humbaba slump when their posture cracks (piano A2). Their tired
## loops must be there, close seamlessly and never snap between two frames.

const MAX_STEP_DEGREES := 8.0
const CREATURES := [["kappa"], ["humbaba"]]

@warning_ignore("unused_parameter")
# gdlint: disable=unused-argument
func test_the_exhausted_loops_are_wired(id: String, test_parameters := CREATURES) -> void:
	var path := "res://src/gameplay/creatures/%s/%s.tscn" % [id, id]
	var creature: Creature = auto_free((load(path) as PackedScene).instantiate())
	add_child(creature)
	await get_tree().process_frame
	assert_bool(creature.has_tired_clips).is_true()


## Largest turn of any bone between two keys, the loop seam included.
func _worst_step(clip: Animation) -> float:
	var worst := 0.0
	for track in clip.get_track_count():
		if clip.track_get_type(track) != Animation.TYPE_ROTATION_3D:
			continue
		var keys := clip.track_get_key_count(track)
		for k in keys:
			var now: Quaternion = clip.track_get_key_value(track, k)
			var next: Quaternion = clip.track_get_key_value(track, (k + 1) % keys)
			worst = maxf(worst, rad_to_deg(now.angle_to(next)))
	return worst


@warning_ignore("unused_parameter")
func test_the_loops_are_no_rougher_than_the_healthy_ones(
	id: String, test_parameters := CREATURES
) -> void:
	var path := "res://assets/art/creatures/%s/%s_rigged.glb" % [id, id]
	var model: Node = auto_free((load(path) as PackedScene).instantiate())
	var player: AnimationPlayer = model.find_children("*", "AnimationPlayer", true, false)[0]
	for pair in [["Idle", "TiredIdle"], ["Walk", "TiredWalk"]]:
		var before := _worst_step(player.get_animation(pair[0]))
		var after := _worst_step(player.get_animation(pair[1]))
		(
			assert_float(after)
			. override_failure_message(
				"%s %s jumps %.1f degrees, %s %.1f" % [id, pair[1], after, pair[0], before]
			)
			. is_less(maxf(before, MAX_STEP_DEGREES) + 2.0)
		)
