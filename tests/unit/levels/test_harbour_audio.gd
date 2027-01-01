extends GdUnitTestSuite
## What the harbour sounds like: the steps on each piece of it, the breath of sea and wind, and the
## house walls that keep the open air out.

const LAYOUT := "res://src/levels/narrows_porto/data/zone_grigio.json"
const ROOM: Array = [[0.0, 0.0, 0.0, 6.0, 3.0, 6.0]]


func _said() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(HarbourAudio.FILE))


func test_each_piece_of_the_harbour_has_its_step() -> void:
	var pieces: Array = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))["pezzi"]
	var floors := HarbourFloors.new(pieces, _said()["passi"])
	var expected := {
		"Banchina": &"wren_step_stone",
		"piano di Porta, prima rampa": &"wren_step_stone",
		"pontile della spiaggia": &"wren_step_wood",
		"asse del ponte12": &"wren_step_wood",
		"spiaggia": &"wren_step_sand",
		"prato_promontorio": &"wren_step_grass",
		"Piano della locanda": &"wren_step_grass",
		"Strada della cava": &"wren_step_gravel",
		"Pineta": &"wren_step_leaves",
		"aiuola3": &"wren_step_mud",
	}
	for piece: String in expected:
		var step := PlayerSounds.step_for(floors.of(piece), false)
		assert_str(String(step)).override_failure_message(piece).is_equal(String(expected[piece]))


func test_the_wind_dies_down_and_comes_back() -> void:
	var lowest := 0.0
	var highest := -100.0
	for second in 400:
		var level := HarbourAudio.breath(second, 37.0, 1.0, -40.0)
		lowest = minf(lowest, level)
		highest = maxf(highest, level)
	assert_float(lowest).is_less(-30.0)
	assert_float(highest).is_greater(-6.0)


func test_walls_keep_the_open_air_out() -> void:
	assert_float(HarbourAudio.open_air_at(Vector3(3, 1.5, 3), ROOM)).is_equal(0.0)
	assert_float(HarbourAudio.open_air_at(Vector3(20, 1.5, 3), ROOM)).is_equal(1.0)


func test_every_sound_named_exists_and_has_a_bus() -> void:
	var said := _said()
	for kind in HarbourAudio.AIR + HarbourAudio.COVERED:
		var spec: Dictionary = said[kind]
		for stream: String in spec.get("suoni", [spec.get("giorno"), spec.get("notte")]):
			assert_bool(ResourceLoader.exists(HarbourAudio.BED % stream)).is_true()
	for title: String in said["voci"]:
		for format: String in said["voci"][title]["suoni"]:
			assert_bool(ResourceLoader.exists(HarbourAudio.CALL % (format % 1))).is_true()
	var voices: Array = said["voci"].values()
	for kind in HarbourAudio.AIR + HarbourAudio.COVERED + ["fuochi"]:
		voices.append(said[kind])
	# Each of them can be turned down or off on its own in the options.
	for spec: Dictionary in voices:
		assert_array(AudioVolumes.BUSES).contains([StringName(spec["gruppo"])])


func test_a_wave_is_due_its_lead_before_the_crest_hits() -> void:
	var at := Vector2(3.0, -4.0)
	var here := Color(0.0, 1.0, 0.0, -3.0)
	# The moment the turns at this spot are whole.
	var crest := HarbourSwell.PERIOD * (2.0 - HarbourSwell.turns(at, here, 0.0))
	assert_int(HarbourAudio.wave_due(at, here, crest - 0.6, 0.5)).is_equal(1)
	assert_int(HarbourAudio.wave_due(at, here, crest - 0.49, 0.5)).is_equal(2)


func test_every_place_of_the_beach_is_on_the_waterline() -> void:
	var said: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HarbourAudio.FILE))
	var map := HarbourSea.read_map("res://src/levels/narrows_porto/data/porto_mare.bin")
	var sea: HarbourSea = auto_free(HarbourSea.new())
	sea.map = map
	for place: Array in said["battigia"]["punti"]:
		var at := NarrowsPorto.point_of(place)
		var depth := sea.level - sea.sea_at(Vector2(at.x, at.z)).a
		assert_float(depth).is_between(HarbourAudio.WATERLINE.x, HarbourAudio.WATERLINE.y)
