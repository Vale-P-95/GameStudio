extends GdUnitTestSuite
## Talking to somebody in the level: the game waits until they are done.


func test_talk_pauses_the_game_and_gives_it_back() -> void:
	var talk := NpcTalk.new()
	talk.cue = "start"
	add_child(talk)
	var resource := DialogueManager.create_resource_from_text("~ start\nPim: Hello.\n=> END\n")
	var done := [false]
	talk.talk_finished.connect(func(_cue: String) -> void: done[0] = true)
	talk.talk(resource)
	assert_bool(get_tree().paused).is_true()
	for _frame in 60:
		await get_tree().process_frame
		if not done[0] and is_instance_valid(talk.balloon):
			talk.balloon.advance()
	assert_bool(done[0]).is_true()
	assert_bool(get_tree().paused).is_false()
	talk.queue_free()


func test_the_game_can_load_its_script_and_it_matches_the_written_one() -> void:
	assert_object(load(NpcTalk.SCRIPT_PATH)).is_not_null()
	var written := "res://design/narrative/dialogue/vertical_slice.dialogue"
	assert_str(FileAccess.get_file_as_string(NpcTalk.SCRIPT_PATH)).is_equal(
		FileAccess.get_file_as_string(written)
	)


func test_the_choice_made_is_kept_by_the_session() -> void:
	var before := GameSession.story.save_state()
	GameSession.story.pim_guides = false
	var talk := NpcTalk.new()
	talk.cue = "start"
	add_child(talk)
	var script := "~ start\n$> Slice.pim_guides = true\nPim: This way.\n=> END\n"
	talk.talk(DialogueManager.create_resource_from_text(script))
	for _frame in 60:
		await get_tree().process_frame
		if GameSession.story.pim_guides:
			break
	assert_bool(GameSession.story.pim_guides).is_true()
	get_tree().paused = false
	talk.free()
	GameSession.story.load_state(before)


func test_the_people_at_the_landing_are_figures_of_the_game() -> void:
	for person: Array in NpcTalk.PEOPLE:
		assert_bool(Villager.figures().has(String(person[1]))).is_true()


func test_the_opening_scenes_are_translated() -> void:
	var italian := TranslationServer.get_translation_object("it")
	for line: String in ["Then your page is short.", "It is written.", "Hodag. Stay."]:
		assert_str(String(italian.get_message(line, &"dialogue"))).is_not_empty()
