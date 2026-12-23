extends GdUnitTestSuite
## What the Wild Man says and when (vertical slice script, 2.1, 2.2 and 4.2).

const SCRIPT := "res://src/data/dialogue/vertical_slice.dialogue"


func _book(kappa := false, lake := false) -> Bestiary:
	var book := Bestiary.new()
	if kappa:
		book.catalogue(WildManScenes.CREATURE_BEFORE)
	if lake:
		book.catalogue(WildManScenes.CREATURE_AFTER)
	return book


func test_his_conversations_come_one_after_the_other() -> void:
	var story := StoryState.new()
	assert_str(WildManScenes.cue_for(story, _book())).is_equal(WildManScenes.FIRST_TALK)
	story.teach("tracking")
	assert_str(WildManScenes.cue_for(story, _book())).is_equal(WildManScenes.BOOK_TALK)
	story.clue_wild_man_page = true
	assert_str(WildManScenes.cue_for(story, _book())).is_empty()
	assert_str(WildManScenes.cue_for(story, _book(true))).is_equal(WildManScenes.ADVICE)
	assert_str(WildManScenes.cue_for(story, _book(true, true))).is_empty()
	story.wild_man_advised = true
	assert_str(WildManScenes.cue_for(story, _book(true))).is_empty()


func test_offended_he_has_nothing_to_say() -> void:
	var story := StoryState.new()
	story.wild_man_angry = true
	assert_str(WildManScenes.cue_for(story, _book())).is_empty()


func test_what_he_teaches_and_his_mood_are_saved() -> void:
	var story := StoryState.new()
	story.teach("tracking")
	story.wild_man_angry = true
	var other := StoryState.new()
	other.load_state(JSON.parse_string(JSON.stringify(story.save_state())))
	assert_bool(other.tracking_taught).is_true()
	assert_bool(other.wild_man_angry).is_true()


## The gestures count the lines of the script: this fails if somebody adds or cuts one.
func test_the_gestures_fall_on_the_lines_they_were_made_for() -> void:
	var text := FileAccess.get_file_as_string(SCRIPT)
	var scene := text.split("~ s2_wild_man\n")[1].split("\n~ ")[0]
	var said := 0
	var on_line: Dictionary[String, StringName] = {}
	var answered := false
	for raw in scene.split("\n"):
		var line := raw.strip_edges()
		if line.begins_with("- "):
			# Only one of the answers is heard: the lines under the others do not count.
			said -= 1 if answered else 0
			answered = true
		elif line.begins_with("Wild Man: "):
			said += 1
			var gesture := WildManScenes.gesture_for("s2_wild_man", "Wild Man", said)
			on_line[line.trim_prefix("Wild Man: ")] = gesture
		elif line.begins_with("He leans in"):
			assert_str(String(WildManScenes.gesture_for("s2_wild_man", "", 1))).is_equal("Sniff")
	for line: String in on_line:
		var wanted := "Talk"
		if line.begins_with("Stop there"):
			wanted = "Study"
		elif line.begins_with("First watch") or line.begins_with("Look low"):
			wanted = "Teach"
		assert_str(String(on_line[line])).override_failure_message(line).is_equal(wanted)


func test_he_sits_and_stands_on_clear_ground() -> void:
	var discs := WildManScenes.footprints()
	assert_int(discs.size()).is_equal(2)
	for i in 2:
		var spot: Vector2 = [WildManScenes.OAK, WildManScenes.SEAT][i]
		assert_float(Vector2(discs[i][0], discs[i][1]).distance_to(spot)).is_less(0.01)
		assert_float(discs[i][2]).is_greater(2.0)
