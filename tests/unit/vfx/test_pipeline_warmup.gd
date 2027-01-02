extends GdUnitTestSuite
## PipelineWarmup: one drawable per runtime effect, and none of their gameplay.

const Warmup := preload("res://src/vfx/pipeline_warmup.gd")


func test_every_effect_has_a_sample() -> void:
	var samples: Node3D = auto_free(Warmup.build_samples(auto_free(Node.new())))
	for label: String in [
		"Hearth",
		"Smoke1",
		"Fever1",
		"Ripple",
		"Sweep",
		"Hazard1",
		"Smear",
		"Rain",
		"Wet",
		"Dust",
		"SkidDust",
		"ChimneySmoke",
		"Fireflies",
		"LampGlow",
		"InkSparks",
		"Shaft",
		"Trail",
	]:
		assert_object(samples.get_node_or_null(label)).override_failure_message(label).is_not_null()


## The snare brings the pictures of another land into video memory: only for who can lay one.
func test_the_snare_is_prepared_only_for_who_carries_one() -> void:
	var world: Node = auto_free(Node.new())
	var wren := Player.new()
	wren.stats = PlayerStats.new()
	auto_free(wren._veil)
	world.add_child(wren)
	assert_bool(Warmup.snare_carried(world)).is_false()
	var bare: Node3D = auto_free(Warmup.build_samples(world))
	assert_object(bare.get_node_or_null("Snare1")).is_null()

	wren.stats.quick_tools = [load("res://src/resources/tools/snare_kit.tres")]

	assert_bool(Warmup.snare_carried(world)).is_true()
	var full: Node3D = auto_free(Warmup.build_samples(world))
	assert_object(full.get_node_or_null("Snare1")).is_not_null()


func test_samples_join_no_gameplay_group() -> void:
	var samples: Node3D = auto_free(Warmup.build_samples(auto_free(Node.new())))
	add_child(samples)
	await get_tree().process_frame
	for group: StringName in [SmokeCloud.GROUP, FeverCloud.GROUP, Snare.GROUP]:
		assert_array(get_tree().get_nodes_in_group(group)).is_empty()


func test_combat_pools_are_copied_and_fire() -> void:
	var feedback: CombatFeedback = auto_free(CombatFeedback.new())
	var world: Node = auto_free(Node.new())
	world.add_child(feedback)
	add_child(world)
	var samples: Node3D = auto_free(Warmup.build_samples(world))
	var burst := samples.get_node_or_null("Burst1") as GPUParticles3D
	assert_object(burst).is_not_null()
	assert_bool(burst.emitting).is_true()
