extends GdUnitTestSuite
## Cloths, signs and hives of the lands: the places are found and the loops go to the nearest.

const STILLMERE_PIECES := "res://src/levels/stillmere/data/stillmere_levels.json"
const STILLMERE_LIFE := "res://src/levels/life/data/stillmere_life.json"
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
	assert_bool(ResourceLoader.exists(AirSounds.CRACK)).is_true()
	for kind in AirSounds.BOILS:
		var boil := load(AirSounds.BOILS[kind]) as AudioStream
		assert_float(boil.get_length()).is_greater(5.0)
	for kind in AirSounds.NOW_AND_THEN:
		assert_object(Sfx.takes(AirSounds.TAKES % kind)).is_not_null()


func test_the_towns_have_cloths_and_signs() -> void:
	for land: String in ["scrivenhold", "narrows"]:
		var sounds := _sounds_of(land)
		assert_int(sounds.cloth.places.size()).is_greater(10)
		assert_int(sounds.tellers[&"sign_creak"].places.size()).is_greater(3)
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


func test_chimes_cauldrons_and_pieces_of_stillmere_are_found() -> void:
	var valley := _sounds_of("eight_vales")
	assert_int(valley.tellers[&"chime_bronze"].places.size()).is_greater(2)
	var floe := _sounds_of("floe")
	assert_int(floe.tellers[&"chime_bronze"].places.size()).is_greater(2)
	assert_int(floe.tellers[&"chime_shell"].places.size()).is_greater(1)
	assert_int(_sounds_of("scrivenhold").boils.size()).is_equal(2)
	var marsh: AirSounds = auto_free(AirSounds.new())
	var levels := "res://src/levels/stillmere/data/stillmere_levels.json"
	marsh.add_pieces(JSON.parse_string(FileAccess.get_file_as_string(levels))["pieces"], _flat)
	assert_int(marsh.tellers[&"chime_shell"].places.size()).is_greater(5)


func test_only_the_birds_that_call_are_noted() -> void:
	var sounds: AirSounds = auto_free(AirSounds.new())
	sounds.add_flock("gull_fly", Vector3.ZERO, Callable())
	assert_bool(sounds.tellers.is_empty()).is_true()
	sounds.add_flock("crane_fly", Vector3(0, 60, 0), Callable())
	assert_int(sounds.tellers[&"crane_call"].places.size()).is_equal(1)


func test_the_sea_in_the_crack_is_at_the_nearest_point() -> void:
	var line := PackedVector3Array([Vector3.ZERO, Vector3(0, 0, 10), Vector3(10, 0, 10)])
	assert_vector(AirSounds.nearest_on(line, Vector3(3, 0, 6))).is_equal_approx(
		Vector3(0, 0, 6), Vector3.ONE * 0.01
	)
	var sounds: AirSounds = auto_free(AirSounds.new())
	sounds.add_crack([[0, 0], [0, 10]], _flat)
	assert_int(sounds.crack.places.size()).is_equal(1)


func test_birds_that_have_left_do_not_call() -> void:
	var camera: Camera3D = auto_free(Camera3D.new())
	add_child(camera)
	camera.make_current()
	var sounds: AirSounds = auto_free(AirSounds.new())
	var out := [0.0]
	sounds.add_flock("kite_fly", Vector3(0, 40, 0), func() -> float: return out[0])
	add_child(sounds)
	var kite := sounds.tellers[&"kite_cry"]
	kite.wait = 0.0
	sounds._process(0.1)
	assert_bool(kite.player.playing).is_false()
	out[0] = 1.0
	kite.wait = 0.0
	sounds._process(0.1)
	assert_bool(kite.player.playing).is_true()


func _nature_of(land: String) -> AirSounds:
	var sounds: AirSounds = auto_free(AirSounds.new())
	var layout := StillmereLayout.load_file(LAYOUT % [land, land])
	var path := "res://src/levels/life/data/%s_life.json" % land
	var life: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	sounds.add_nature(life["sounds"], layout.data["objects"], layout.data.get("lines", {}), _flat)
	return sounds


func test_every_sound_of_nature_has_its_file_and_its_places() -> void:
	var heard: Array[StringName] = []
	for land: String in [
		"cedar_deep", "hollow_plains", "eight_vales", "floe", "narrows", "scrivenhold"
	]:
		var sounds := _nature_of(land)
		for sound in sounds.nature:
			assert_int(sounds.nature[sound].places.size()).is_greater(3)
			heard.append(sound)
		for kind in sounds.tellers:
			assert_int(sounds.tellers[kind].places.size()).is_greater(1)
			heard.append(kind)
	# Stillmere keeps its pieces in a file of their own.
	var marsh: AirSounds = auto_free(AirSounds.new())
	var levels: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(STILLMERE_PIECES))
	var marsh_life: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(STILLMERE_LIFE))
	marsh.add_nature(marsh_life["sounds"], levels["pieces"], {}, _flat)
	assert_int(marsh.nature[&"stillmere_reeds"].places.size()).is_greater(3)
	assert_int(marsh.tellers[&"stillmere_heron"].places.size()).is_greater(1)
	heard.append_array([&"stillmere_reeds", &"stillmere_heron"])
	for sound in AirSounds.NATURE_LOOPS:
		assert_bool(heard.has(sound)).is_true()
		for take in int(AirSounds.NATURE_LOOPS[sound]["takes"]):
			var path := AirSounds.NATURE_BED % [sound, take + 1]
			assert_bool(ResourceLoader.exists(path)).is_true()
	for kind in AirSounds.NATURE_NOW_AND_THEN:
		assert_bool(heard.has(kind)).is_true()
		assert_object(Sfx.takes(AirSounds.TAKES % kind)).is_not_null()


func test_a_loop_of_nature_keeps_its_take_at_each_place() -> void:
	var camera: Camera3D = auto_free(Camera3D.new())
	add_child(camera)
	camera.make_current()
	var sounds: AirSounds = auto_free(AirSounds.new())
	var pieces := [{"k": "sage_bush", "x": 0.0, "z": 0.0}, {"k": "sage_bush", "x": 100.0, "z": 0.0}]
	sounds.add_nature([{"sound": "plains_grass", "pieces": ["sage_bush"]}], pieces, {}, _flat)
	add_child(sounds)
	var grass := sounds.nature[&"plains_grass"]
	for i in 30:
		sounds._process(0.1)
	var first := grass.player.stream
	assert_bool(grass.player.playing).is_true()
	camera.global_position = Vector3(100, 0, 0)
	for i in 60:
		sounds._process(0.1)
	assert_bool(grass.player.playing).is_true()
	assert_object(grass.player.stream).is_not_same(first)


func test_birds_of_the_day_sleep_at_night() -> void:
	assert_bool(AirSounds.is_day(12.0)).is_true()
	assert_bool(AirSounds.is_day(23.0)).is_false()
	assert_bool(AirSounds.is_day(3.0)).is_false()


func test_a_place_never_grows_louder_than_the_ceiling() -> void:
	var spot: LandSpot = auto_free(LandSpot.new())
	assert_float(spot.max_db).is_equal(LandSpot.CEILING_DB)
	var sounds: AirSounds = auto_free(AirSounds.new())
	sounds.add_hive(Vector3.ZERO, Callable())
	add_child(sounds)
	assert_float(sounds.bees.player.max_db).is_equal(LandSpot.CEILING_DB)
