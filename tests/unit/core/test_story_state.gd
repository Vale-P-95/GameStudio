extends GdUnitTestSuite
## The choices made in conversations are remembered and saved.


func test_choices_survive_a_save_and_old_saves_load_as_new_games() -> void:
	var story := StoryState.new()
	story.pim_guides = true
	story.wild_man_choice = "spare"
	var other := StoryState.new()
	other.load_state(JSON.parse_string(JSON.stringify(story.save_state())))
	assert_bool(other.pim_guides).is_true()
	assert_str(other.wild_man_choice).is_equal("spare")
	other.load_state({})
	assert_bool(other.pim_guides).is_false()
	assert_str(other.wild_man_choice).is_empty()


func test_the_session_saves_the_story() -> void:
	assert_bool(GameSession.collect_state().has("story")).is_true()


func test_loading_an_older_save_forgets_the_choices_made_since() -> void:
	var before := GameSession.story.save_state()
	GameSession.story.pim_guides = true
	GameSession.apply_state({})
	assert_bool(GameSession.story.pim_guides).is_false()
	GameSession.story.load_state(before)
