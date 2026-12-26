## The numbered takes of the sounds chosen for the game.
extends GdUnitTestSuite


func test_takes_finds_every_numbered_file() -> void:
	var takes := Sfx.takes("res://audio/sfx/sfx_work_chop_%02d.wav")
	assert_int(takes.streams_count).is_equal(3)


func test_takes_of_a_missing_sound_is_null() -> void:
	assert_object(Sfx.takes("res://audio/sfx/sfx_nothing_%02d.wav")).is_null()


func test_painted_grounds_have_their_own_step() -> void:
	for ground: String in ["gravel", "leaves", "snow", "ice", "sand"]:
		assert_str(PlayerSounds.step_for(ground, false)).is_equal("wren_step_" + ground)


func test_every_step_and_move_of_wren_has_its_takes() -> void:
	for sound: StringName in PlayerSounds.TAKES:
		for i: int in PlayerSounds.TAKES[sound]:
			var path := PlayerSounds.DIR % [sound, i + 1]
			assert_bool(ResourceLoader.exists(path)).override_failure_message(path).is_true()


func test_a_work_blow_is_heard_once_a_loop() -> void:
	assert_bool(WorkSounds.crossed(0.2, 0.5, 0.4)).is_true()
	assert_bool(WorkSounds.crossed(0.5, 0.8, 0.4)).is_false()
	assert_bool(WorkSounds.crossed(0.9, 0.45, 0.4)).is_true()


func test_every_work_has_its_sound() -> void:
	for clip in WorkSounds.WORK:
		assert_object(Sfx.takes(WorkSounds.WORK[clip])).is_not_null()


func test_strokes_of_a_work_are_in_order_and_inside_its_clip() -> void:
	for clip in WorkSounds.STROKES:
		assert_bool(WorkSounds.WORK.has(clip)).is_true()
		var last := 0.0
		for share: float in WorkSounds.STROKES[clip]:
			assert_float(share).is_greater(last)
			assert_float(share).is_less(1.0)
			last = share


func test_every_surface_has_an_impact() -> void:
	for surface: int in CreatureData.Surface.values():
		var format := CreatureFoley.IMPACT_DIR % CreatureFoley.IMPACTS[surface]
		assert_object(Sfx.takes(format)).is_not_null()
