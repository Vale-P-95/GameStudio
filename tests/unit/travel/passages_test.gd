extends GdUnitTestSuite
## The ways between Stillmere and the castle of Wyrmcrest, on paper: they lead back, they are named
## in both languages and the light comes along.

const LOCALES: Array[String] = ["res://locale/en.po", "res://locale/it.po"]


func test_every_end_leads_to_another_land_and_back() -> void:
	var ends := LandPassages.load_ends()
	for id: String in ends:
		var end: Dictionary = ends[id]
		assert_bool(ends.has(end["to"])).override_failure_message(id).is_true()
		var there: Dictionary = ends[end["to"]]
		assert_str(there["land"]).override_failure_message(id).is_not_equal(end["land"])
		assert_str(there["means"]).override_failure_message(id).is_equal(end["means"])
		assert_str(ends[there["to"]]["land"]).override_failure_message(id).is_equal(end["land"])
		assert_bool(ResourceLoader.exists(end["land"])).is_true()


func test_every_end_is_named_in_both_languages() -> void:
	var ends := LandPassages.load_ends()
	for path in LOCALES:
		var texts := FileAccess.get_file_as_string(path)
		for id: String in ends:
			assert_str(texts).contains('msgid "UI.PASSAGE.%s"\nmsgstr "{key}: ' % id)
			if ends[id]["means"] != "door":
				var place: String = ends[id]["to"]
				assert_str(texts).contains('msgid "UI.TRAVEL.REFUGE.%s"' % place)


func test_the_castle_takes_the_light_of_the_hour() -> void:
	assert_str(LandSwap.castle_light(3.0)).is_equal("night")
	assert_str(LandSwap.castle_light(6.5)).is_equal("dawn")
	assert_str(LandSwap.castle_light(12.0)).is_equal("golden")
	assert_str(LandSwap.castle_light(22.0)).is_equal("night")


func test_the_castle_has_its_name_on_the_page() -> void:
	assert_str(TravelScreen.land_key(LandPassages.CASTLE)).is_equal("UI.TRAVEL.LAND.WYRMCREST")
