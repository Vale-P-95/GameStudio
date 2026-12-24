extends GdUnitTestSuite

const PROPS := "res://assets/art/3d/environments/hollow_plains/interiors/props.json"


func test_every_kind_in_the_rooms_has_a_sound() -> void:
	var kinds: Dictionary = InteriorRoom.load_data(PROPS)
	for label: String in kinds:
		var kind := StringName(String(kinds[label]["kind"]))
		(
			assert_str(PropSounds.format_for(kind, label, false))
			. override_failure_message(label)
			. is_not_empty()
		)


func test_every_kind_in_the_rooms_has_a_name_in_both_languages() -> void:
	var kinds: Dictionary = InteriorRoom.load_data(PROPS)
	for language: String in ["en", "it"]:
		var words := load("res://locale/%s.po" % language) as Translation
		for label: String in kinds:
			var key := "UI.PROP.%s" % String(kinds[label]["kind"]).to_upper()
			assert_str(words.get_message(key)).override_failure_message(key).is_not_empty()


func test_pewter_tankards_ring_and_wooden_ones_knock() -> void:
	assert_str(PropSounds.format_for(&"tankard", "tankard_pewter_03", true)).contains("metal_set")
	assert_str(PropSounds.format_for(&"tankard", "tankard_staves_01", true)).contains("wood_set")


func test_the_inn_follows_the_hour() -> void:
	assert_str(InteriorVisits.bed_name_of(&"inn_common", 20.0)).is_equal("inn_evening")
	assert_str(InteriorVisits.bed_name_of(&"inn_common", 11.0)).is_equal("inn_quiet")
	assert_str(InteriorVisits.bed_name_of(&"inn_common", 2.0)).is_equal("inn_night")
	assert_str(InteriorVisits.bed_name_of(&"inn_cellar", 20.0)).is_equal("cellar")


func test_unknown_kind_is_silent() -> void:
	assert_str(PropSounds.format_for(&"anvil", "anvil_00", false)).is_empty()


func test_the_new_rooms_have_their_own_sound() -> void:
	var beds := {
		&"ev_water_mill": "mill",
		&"ev_mill_loft": "mill",
		&"ev_bakery": "bakery",
		&"ev_teahouse": "tea",
		&"ev_tea_shop": "tea",
		&"ev_weaver_house": "weaver",
		&"nr_hull_cabin": "hull",
		&"nr_shell_shop": "shells",
	}
	for id: StringName in beds:
		assert_str(InteriorVisits.bed_name_of(id, 12.0)).is_equal(beds[id])
		assert_str(InteriorVisits.room_bed_of(id)).is_not_empty()
