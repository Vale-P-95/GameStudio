extends GdUnitTestSuite

const LAYOUT := "res://src/levels/narrows/data/narrows_layout.json"


func test_every_voice_has_its_takes() -> void:
	for voice: String in NarrowsAudio.VOICES:
		assert_object(Sfx.takes(NarrowsAudio.CALL % voice)).is_not_null()


func test_night_runs_across_midnight() -> void:
	assert_bool(NarrowsAudio.is_night(23)).is_true()
	assert_bool(NarrowsAudio.is_night(3)).is_true()
	assert_bool(NarrowsAudio.is_night(12)).is_false()


func test_every_voice_stands_somewhere_on_the_land() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
	var voices: NarrowsAudio = auto_free(NarrowsAudio.new())
	add_child(voices)
	voices.setup(data, func(_x: float, _z: float) -> float: return 10.0, 10.0)
	for voice: String in NarrowsAudio.VOICES:
		assert_object(voices.get_node_or_null(voice.to_pascal_case())).is_not_null()
