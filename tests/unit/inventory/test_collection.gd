extends GdUnitTestSuite


func test_stillmere_has_25_pieces_with_texts_in_both_languages() -> void:
	var rows := Collection.new().rows("stillmere")
	assert_int(rows.size()).is_equal(25)
	var ids := {}
	for locale: String in ["en", "it"]:
		var words := load("res://locale/%s.po" % locale) as Translation
		for row: Dictionary in rows:
			var id := StringName(row["id"])
			ids[id] = true
			assert_bool(Collection.FAMILIES.has(StringName(row["family"]))).is_true()
			for what: String in ["NAME", "TEXT", "HINT"]:
				assert_str(words.get_message(Collection.key(id, what))).is_not_empty()
	assert_int(ids.size()).is_equal(25)


func test_a_piece_is_written_once_and_survives_a_save() -> void:
	var collection := Collection.new()
	assert_bool(collection.add(&"reed_whistle")).is_true()
	assert_bool(collection.add(&"reed_whistle")).is_false()
	var other := Collection.new()
	other.load_state(collection.save_state())
	assert_bool(other.has(&"reed_whistle")).is_true()
	assert_int(other.count("stillmere", &"keepsake")).is_equal(1)


func test_a_full_set_of_sketches_is_worth_one_point() -> void:
	var collection := Collection.new()
	var skills := SkillTree.new()
	var land: Collectibles = auto_free(Collectibles.new())
	add_child(land)
	land.build("stillmere", collection, func(_x: float, _z: float) -> float: return 0.0, -INF, 2)
	for spot in land.spots:
		if spot.family == &"sketch":
			assert_bool(land.collect(spot, skills)).is_true()
	assert_int(skills.points).is_equal(1)
	assert_bool(collection.is_complete("stillmere", &"sketch")).is_true()


func test_a_room_is_furnished_with_its_pieces() -> void:
	var collection := Collection.new()
	collection.rows("stillmere").append(
		{"id": "probe", "family": "tale", "room": "marsh_probe", "pos": [1, 0, 2], "model": "slab"}
	)
	var land: Collectibles = auto_free(Collectibles.new())
	add_child(land)
	land.build("stillmere", collection, func(_x: float, _z: float) -> float: return 0.0, -INF, 2)
	var room: Node3D = auto_free(Node3D.new())
	add_child(room)
	land.furnish(room, &"marsh_probe")
	assert_vector((room.get_child(0) as Node3D).position).is_equal(Vector3(1, 0, 2))


func test_the_notebook_page_hides_what_is_missing() -> void:
	var collection := Collection.new()
	collection.add(&"reed_whistle")
	var page: CollectionPage = auto_free(CollectionPage.new())
	page.setup(collection)
	add_child(page)
	assert_str(page.entry_of(&"reed_whistle").text).is_equal(tr("COLL.REED_WHISTLE.NAME"))
	assert_str(page.entry_of(&"serpent_token").text).is_equal("· · · · ·")
	page.entry_of(&"serpent_token").pressed.emit()
	assert_str(page.shown_text()).is_equal(tr("COLL.SERPENT_TOKEN.HINT"))


func test_every_land_row_has_texts_and_a_model() -> void:
	var collection := Collection.new()
	var seen := {}
	for land: String in Collection.LANDS:
		for row: Dictionary in collection.rows(land):
			var id := StringName(row["id"])
			assert_bool(seen.has(id)).is_false()
			seen[id] = true
			for what in ["NAME", "TEXT", "HINT"]:
				var key := Collection.key(id, what)
				assert_str(tr(key)).is_not_equal(key)
			var model := CollectibleSpot.MODELS % String(row["model"])
			assert_bool(ResourceLoader.exists(model)).is_true()
