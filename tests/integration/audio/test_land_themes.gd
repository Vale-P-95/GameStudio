extends GdUnitTestSuite
## Every land built from code plays its own theme over its ambience.


func test_eight_vales_plays_its_theme() -> void:
	_check(EightValesWorld.land_audio(), "eight_vales")


func test_hollow_plains_plays_its_theme() -> void:
	_check(HollowPlainsWorld.land_audio(), "hollow_plains")


func test_narrows_plays_its_theme() -> void:
	_check(NarrowsWorld.land_audio(), "narrows")


func test_floe_plays_its_theme() -> void:
	_check(FloeWorld.land_audio(), "floe")


func _check(land: LandAudio, theme: String) -> void:
	auto_free(land)
	land.first_wait = 0.0
	add_child(land)
	assert_str(land.music.resource_path).is_equal("res://audio/music/mus_%s_theme_01.ogg" % theme)
	assert_bool((land.music as AudioStreamOggVorbis).loop).is_false()
	assert_bool(land.is_ambience_playing()).is_true()
	land._process(0.1)
	assert_bool(land.is_music_playing()).is_true()
	assert_str(String(land.get_node("Music").bus)).is_equal("MusicDuck")
