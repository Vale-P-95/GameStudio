extends GdUnitTestSuite
## Sounds of the lands: the storm, the gathering one-shots and the stilt village.


func test_the_storm_rains_and_stops_with_the_amount() -> void:
	var rain: RainWeather = auto_free(RainWeather.new())
	add_child(rain)
	var bed := rain.get_node("Bed") as AudioStreamPlayer
	assert_bool(bed.playing).is_false()
	rain.set_amount(1.0)
	assert_bool(bed.playing).is_true()
	assert_bool((bed.stream as AudioStreamOggVorbis).loop).is_true()
	rain.set_amount(0.0)
	assert_bool(bed.playing).is_false()


func test_every_material_has_a_pick_sound() -> void:
	for kind: String in Gathering.TAKES:
		for take in Gathering.TAKES[kind]:
			assert_bool(ResourceLoader.exists(Gathering.PICK_SOUND % [kind, take + 1])).is_true()
	for item: StringName in Gathering.PICK_KINDS:
		assert_bool(Gathering.TAKES.has(Gathering.PICK_KINDS[item])).is_true()


func test_the_stilt_village_creaks_in_a_loop() -> void:
	var holder: Node3D = auto_free(Node3D.new())
	add_child(holder)
	LandSpot.add_stilt_village(holder, Vector3.ZERO)
	var spot := holder.get_node("BoatmenVillage") as LandSpot
	assert_bool(spot.playing).is_true()
	assert_bool((spot.stream as AudioStreamOggVorbis).loop).is_true()
