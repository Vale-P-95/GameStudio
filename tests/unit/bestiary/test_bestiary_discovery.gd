extends GdUnitTestSuite
## Discovery routes, notebook links and reveals of the Bestiary
## (design/mechanics/incontri-e-bestiario.md, sections 8-9).

const CATALOG := preload("res://src/resources/bestiary/slice_catalog.tres")
const HODAG_DATA := preload("res://src/resources/creatures/hodag.tres")
const OBSERVE := DiscoveryRoute.Kind.OBSERVE
const FIGHT := DiscoveryRoute.Kind.FIGHT
const LISTEN := DiscoveryRoute.Kind.LISTEN

var _book: Bestiary


func before_test() -> void:
	_book = Bestiary.new()


func test_observing_a_clue_writes_the_line_and_adds_the_note() -> void:
	var written := BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"stump_gouges")
	assert_array(written).contains_exactly([&"tracks"])
	assert_bool(_book.has_line(&"hodag", &"tracks")).is_true()
	assert_bool(_book.has_note(&"stump_gouges")).is_true()


func test_a_fight_route_writes_the_same_line() -> void:
	var written := BestiaryDiscovery.route_completed(_book, CATALOG, FIGHT, &"part_broken:spines")
	assert_array(written).contains_exactly([&"tracks"])
	assert_array(_book.notes()).is_empty()


func test_one_tale_can_write_two_lines() -> void:
	var written := BestiaryDiscovery.route_completed(_book, CATALOG, LISTEN, &"drover")
	assert_array(written).contains_exactly_in_any_order([&"bow", &"cucumbers"])


func test_a_heard_line_is_remembered_not_written() -> void:
	var written := BestiaryDiscovery.route_completed(_book, CATALOG, LISTEN, &"gran_4_1")
	assert_array(written).contains_exactly([&"drain"])
	assert_bool(_book.has_line(&"tarantasio", &"drain")).is_false()
	assert_array(_book.heard_of(&"tarantasio")).contains_exactly([&"drain"])


func test_a_completed_route_does_not_write_twice() -> void:
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"stump_gouges")
	(
		assert_array(
			BestiaryDiscovery.route_completed(_book, CATALOG, FIGHT, &"part_broken:spines")
		)
		. is_empty()
	)


func test_minor_creature_link_confirms_at_once() -> void:
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"smell_zone")
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"stump_gouges")
	var result := _book.try_link(CATALOG, &"hodag", &"stump_gouges", &"smell_zone")
	assert_str(result.status).is_equal("confirmed")
	assert_bool(_book.has_line(&"hodag", &"bellow")).is_true()


func test_wrong_link_writes_nothing() -> void:
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"smell_zone")
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"bellow_heard")
	var result := _book.try_link(CATALOG, &"hodag", &"smell_zone", &"bellow_heard")
	assert_str(result.status).is_equal("wrong")
	assert_bool(_book.has_line(&"hodag", &"tracks")).is_false()


func test_link_needs_both_notes() -> void:
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"smell_zone")
	var result := _book.try_link(CATALOG, &"hodag", &"smell_zone", &"stump_gouges")
	assert_str(result.status).is_equal("missing")


func test_warden_links_confirm_in_blocks_of_three() -> void:
	var catalog := _warden_catalog()
	for note in [&"n1", &"n2", &"n3", &"n4"]:
		_book.add_note(note)
	assert_str(_book.try_link(catalog, &"warden", &"n1", &"n2").status).is_equal("pending")
	assert_bool(_book.has_line(&"warden", &"right")).is_false()
	assert_str(_book.try_link(catalog, &"warden", &"n1", &"n3").status).is_equal("pending")
	var result := _book.try_link(catalog, &"warden", &"n3", &"n4")
	assert_str(result.status).is_equal("block")
	assert_int(result.correct).is_equal(1)
	assert_bool(_book.has_line(&"warden", &"right")).is_true()
	assert_int(_book.pending_link_count(&"warden")).is_equal(0)


func test_reveals_follow_written_lines() -> void:
	assert_array(BestiaryDiscovery.reveals_for(_book, CATALOG, &"hodag")).is_empty()
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"stump_gouges")
	assert_array(BestiaryDiscovery.reveals_for(_book, CATALOG, &"hodag")).contains(
		[&"highlight_part:spines"]
	)


func test_heard_lines_already_reveal() -> void:
	BestiaryDiscovery.route_completed(_book, CATALOG, LISTEN, &"boatmen")
	assert_array(BestiaryDiscovery.reveals_for(_book, CATALOG, &"tarantasio")).contains(
		[&"map_hint:thin_flats"]
	)


func test_save_and_load_keep_notes_heard_and_pending_links() -> void:
	var catalog := _warden_catalog()
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"stump_gouges")
	BestiaryDiscovery.route_completed(_book, CATALOG, LISTEN, &"gran_4_1")
	_book.add_note(&"n1")
	_book.add_note(&"n2")
	_book.try_link(catalog, &"warden", &"n1", &"n2")
	var restored := Bestiary.new()
	restored.load_state(JSON.parse_string(JSON.stringify(_book.save_state())))
	assert_bool(restored.has_note(&"stump_gouges")).is_true()
	assert_bool(restored.has_line(&"hodag", &"tracks")).is_true()
	assert_array(restored.heard_of(&"tarantasio")).contains_exactly([&"drain"])
	assert_int(restored.pending_link_count(&"warden")).is_equal(1)


func test_every_slice_line_has_two_routes() -> void:
	for page in CATALOG.pages:
		for page_line in page.lines:
			assert_int(page_line.routes.size()).is_greater_equal(2)
			assert_array(page_line.reveals).is_not_empty()


func test_hodag_page_matches_creature_data() -> void:
	var page: BestiaryPage = CATALOG.page(&"hodag")
	assert_str(page.as_found).is_equal(HODAG_DATA.page_as_found)
	for data_line in HODAG_DATA.page_lines:
		assert_object(page.line(data_line.id)).is_not_null()
		assert_str(page.line(data_line.id).text).is_equal(data_line.text)


func test_tarantasio_is_a_warden_with_two_tellings() -> void:
	var page: BestiaryPage = CATALOG.page(&"tarantasio")
	assert_bool(page.warden).is_true()
	assert_int(page.tale_versions.size()).is_equal(2)


func _warden_catalog() -> BestiaryCatalog:
	var route := DiscoveryRoute.new()
	route.kind = DiscoveryRoute.Kind.DEDUCE
	route.note_a = &"n3"
	route.note_b = &"n4"
	var right := PageLineData.new()
	right.id = &"right"
	right.routes = [route]
	var page := BestiaryPage.new()
	page.creature_id = &"warden"
	page.warden = true
	page.lines = [right]
	var catalog := BestiaryCatalog.new()
	catalog.pages = [page]
	return catalog
