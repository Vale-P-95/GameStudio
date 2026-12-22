extends GdUnitTestSuite
## The first scenes of Stillmere and their places.


func test_every_scene_it_plays_is_a_trigger_of_the_layout_and_of_the_script() -> void:
	var layout := StillmereLayout.load_file(StillmereLayout.DEFAULT_PATH)
	var placed := []
	for poi: Dictionary in layout.pois():
		placed.append_array(poi["dialogue"])
	var script: DialogueResource = load(NpcTalk.SCRIPT_PATH)
	var cues := ["s1_landing", "s1_binding"]
	for trace: Array in OpeningScenes.TRACES:
		cues.append(trace[0])
	for cue: String in cues:
		assert_bool(placed.has(cue)).is_true()
		assert_bool(script.cues.has(cue)).is_true()


func test_every_trace_is_a_line_of_the_hodag_page() -> void:
	var data: CreatureData = load("res://src/resources/creatures/hodag.tres")
	var lines := data.page_lines.map(func(line: PageLineData) -> StringName: return line.id)
	for trace: Array in OpeningScenes.TRACES:
		assert_bool(lines.has(trace[1])).is_true()


func test_the_binding_script_runs_on_the_story_without_writing_twice() -> void:
	var story := StoryState.new()
	var resource: DialogueResource = load(NpcTalk.SCRIPT_PATH)
	var line := await DialogueManager.get_next_dialogue_line(
		resource, "s1_binding", [{"Slice": story}]
	)
	for _step in 30:
		if line == null:
			break
		line = await DialogueManager.get_next_dialogue_line(
			resource, line.next_id, [{"Slice": story}]
		)
	assert_object(line).is_null()
