extends GdUnitTestSuite
## Cedar Deep has its own ambience bed and its own theme.

const SCENE := "res://src/levels/audio/cedar_deep_audio.tscn"


func test_the_bed_plays_and_loops_on_the_ambience_bus() -> void:
	var land: LandAudio = auto_free((load(SCENE) as PackedScene).instantiate())
	add_child(land)
	assert_bool(land.is_ambience_playing()).is_true()
	assert_bool((land.ambience as AudioStreamOggVorbis).loop).is_true()
	assert_str(String(land.get_node("Ambience").bus)).is_equal("Ambience")


func test_the_theme_starts_after_the_first_wait() -> void:
	var land: LandAudio = auto_free((load(SCENE) as PackedScene).instantiate())
	land.first_wait = 0.0
	add_child(land)
	assert_str(land.music.resource_path).is_equal("res://audio/music/mus_cedar_deep_theme_01.ogg")
	assert_bool((land.music as AudioStreamOggVorbis).loop).is_false()
	land._process(0.1)
	assert_bool(land.is_music_playing()).is_true()
	assert_str(String(land.get_node("Music").bus)).is_equal("MusicDuck")


func test_a_fire_loops_and_a_detail_waits() -> void:
	var bed: LandSpot = auto_free(LandSpot.new())
	bed.stream = load("res://audio/ambience/amb_seven_fires_01.ogg")
	add_child(bed)
	var saw: LandSpot = auto_free(LandSpot.new())
	saw.stream = load("res://audio/sfx/sfx_amb_saw_far_01.wav")
	saw.pause_min = 0.1
	saw.pause_max = 0.1
	add_child(saw)
	assert_bool(bed.playing).is_true()
	assert_bool(saw.playing).is_false()
	# Poll: a busy machine can take a while to run the frames that count the pause.
	for i in 30:
		if saw.playing:
			break
		await await_millis(100)
	assert_bool(saw.playing).is_true()


func test_the_level_places_the_fires_the_saw_and_the_creak() -> void:
	var world: CedarDeepWorld = auto_free(
		(load("res://src/levels/cedar_deep/cedar_deep_world.tscn") as PackedScene).instantiate()
	)
	add_child(world)
	assert_int(world.find_children("Crackle", "", true, false).size()).is_equal(7)
	for spot_name: String in ["YardBed", "FarSaw", "CedarCreak"]:
		assert_int(world.find_children(spot_name, "", true, false).size()).is_equal(1)
	# The level is slow to build: its other sound, the squonk that sobs in the glen, is checked here.
	var squonk := world.get_node_or_null(^"Squonk") as Squonk
	assert_object(squonk).is_not_null()
	var glen := world.layout.poi_position("C05a")
	assert_float(squonk.global_position.x).is_equal_approx(glen.x, 0.01)
	assert_float(squonk.global_position.z).is_equal_approx(glen.z, 0.01)
	assert_float(squonk.global_position.y).is_equal_approx(world.height_at(glen.x, glen.z), 0.5)
