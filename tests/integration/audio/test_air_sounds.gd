extends GdUnitTestSuite
## Cloths, signs and hives of the lands: the places are found and the loops go to the nearest.

const LAYOUT := "res://src/levels/%s/data/%s_layout.json"


func _flat(_x: float, _z: float) -> float:
	return 0.0


func _sounds_of(land: String) -> AirSounds:
	var sounds: AirSounds = auto_free(AirSounds.new())
	var layout := StillmereLayout.load_file(LAYOUT % [land, land])
	sounds.add_pieces(layout.data["objects"], _flat)
	return sounds


func test_every_sound_of_the_air_has_its_file() -> void:
	assert_bool(ResourceLoader.exists(AirSounds.CLOTH)).is_true()
	assert_bool(ResourceLoader.exists(AirSounds.BEES)).is_true()
	assert_object(Sfx.takes(AirSounds.CREAK)).is_not_null()


func test_the_towns_have_cloths_and_signs() -> void:
	for land: String in ["scrivenhold", "narrows"]:
		var sounds := _sounds_of(land)
		assert_int(sounds.cloth.places.size()).is_greater(10)
		assert_int(sounds.signs.size()).is_greater(3)
	assert_int(_sounds_of("hollow_plains").cloth.places.size()).is_greater(10)


func test_the_nearest_place_wins_but_a_loop_does_not_hop() -> void:
	var places: Array[Vector3] = [Vector3(5, 0, 0), Vector3(-4, 0, 0), Vector3(90, 0, 0)]
	assert_int(AirSounds.nearest(places, Vector3.ZERO, 20.0)).is_equal(1)
	assert_int(AirSounds.nearest(places, Vector3.ZERO, 20.0, 0)).is_equal(0)
	assert_int(AirSounds.nearest(places, Vector3(0, 0, 60), 20.0)).is_equal(-1)


func test_a_loop_plays_near_its_place_and_stops_far_from_it() -> void:
	var camera: Camera3D = auto_free(Camera3D.new())
	add_child(camera)
	camera.make_current()
	var sounds: AirSounds = auto_free(AirSounds.new())
	sounds.add_hive(Vector3(2, 0, 0), func() -> float: return 1.0)
	add_child(sounds)
	for i in 60:
		sounds._process(0.1)
	assert_bool(sounds.bees.player.playing).is_true()
	assert_float(sounds.bees.player.volume_db).is_equal_approx(AirSounds.BEES_DB, 0.1)
	camera.global_position = Vector3(0, 0, 80)
	for i in 60:
		sounds._process(0.1)
	assert_bool(sounds.bees.player.playing).is_false()


func test_startled_birds_have_a_voice() -> void:
	for kind: String in ["gull", "crow", "pigeon"]:
		assert_object(Sfx.takes(WildlifeVoices.SOUND % kind)).is_not_null()
