extends GdUnitTestSuite
## The Eight Vales have their own theme over the mountain wind.


func test_the_theme_starts_after_the_first_wait() -> void:
	var land: LandAudio = auto_free(EightValesWorld.land_audio())
	land.first_wait = 0.0
	add_child(land)
	assert_str(land.music.resource_path).is_equal("res://audio/music/mus_eight_vales_theme_01.ogg")
	assert_bool((land.music as AudioStreamOggVorbis).loop).is_false()
	assert_bool(land.is_ambience_playing()).is_true()
	land._process(0.1)
	assert_bool(land.is_music_playing()).is_true()
	assert_str(String(land.get_node("Music").bus)).is_equal("MusicDuck")
