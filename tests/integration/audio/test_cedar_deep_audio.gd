extends GdUnitTestSuite
## Cedar Deep has its own ambience bed; the theme of the land does not exist yet.

const SCENE := "res://src/levels/audio/cedar_deep_audio.tscn"


func test_the_bed_plays_and_loops_on_the_ambience_bus() -> void:
	var land: LandAudio = auto_free((load(SCENE) as PackedScene).instantiate())
	add_child(land)
	assert_bool(land.is_ambience_playing()).is_true()
	assert_bool((land.ambience as AudioStreamOggVorbis).loop).is_true()
	assert_str(String(land.get_node("Ambience").bus)).is_equal("Ambience")
