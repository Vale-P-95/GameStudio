extends GdUnitTestSuite
## Bestiary pages of Cedar Deep (design/mechanics/incontri-cedar-deep.md):
## Act II writes heard lines, the squonk's line is a choice, Ḫumbaba is a
## Warden whose deduction waits for a block of three.

const CATALOG := preload("res://src/resources/bestiary/cedar_deep_catalog.tres")
const OBSERVE := DiscoveryRoute.Kind.OBSERVE
const LISTEN := DiscoveryRoute.Kind.LISTEN

var _book: Bestiary


func before_test() -> void:
	_book = Bestiary.new()


func test_every_cedar_deep_line_has_two_routes() -> void:
	for page in CATALOG.pages:
		for page_line in page.lines:
			assert_int(page_line.routes.size()).is_greater_equal(2)


func test_humbaba_is_the_warden_and_the_others_are_not() -> void:
	for page in CATALOG.pages:
		assert_bool(page.warden).is_equal(page.creature_id == &"humbaba")


func test_the_wife_is_remembered_before_act_two_teaches_writing() -> void:
	var heard := BestiaryDiscovery.route_completed(_book, CATALOG, LISTEN, &"woodcutter_wife")
	assert_array(heard).contains_exactly_in_any_order([&"offering", &"inside_out"])
	assert_bool(_book.has_line(&"leshy", &"offering")).is_false()
	assert_array(BestiaryDiscovery.reveals_for(_book, CATALOG, &"leshy")).contains(
		[&"prompt:tale_action:bread_and_salt", &"prompt:tale_action:coat_inside_out"]
	)


func test_in_act_two_listening_writes_the_line() -> void:
	var written := BestiaryDiscovery.route_completed(
		_book, CATALOG, LISTEN, &"woodcutter_wife", true
	)
	assert_array(written).contains_exactly_in_any_order([&"offering", &"inside_out"])
	assert_bool(_book.has_line(&"leshy", &"inside_out")).is_true()


func test_write_heard_writes_what_was_remembered() -> void:
	BestiaryDiscovery.route_completed(_book, CATALOG, LISTEN, &"old_cutters")
	var written := BestiaryDiscovery.write_heard(_book, CATALOG)
	assert_array(written).contains_exactly_in_any_order([&"set_to_guard", &"felling_calls_him"])
	assert_bool(_book.has_line(&"humbaba", &"set_to_guard")).is_true()
	assert_array(BestiaryDiscovery.write_heard(_book, CATALOG)).is_empty()


func test_seen_lines_from_the_old_cutters_are_written_at_once() -> void:
	var out := BestiaryDiscovery.route_completed(_book, CATALOG, LISTEN, &"old_cutters")
	assert_array(out).contains([&"seven_splendours"])
	assert_bool(_book.has_line(&"humbaba", &"seven_splendours")).is_true()


func test_the_squonk_line_is_never_written_by_a_route() -> void:
	var out := BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"empty_sack", true)
	assert_array(out).is_empty()
	assert_bool(_book.has_note(&"empty_sack")).is_true()
	assert_array(_book.lines_of(&"squonk")).is_empty()


func test_the_squonk_page_has_one_line_written_by_choice() -> void:
	var page: BestiaryPage = CATALOG.page(&"squonk")
	assert_str(page.as_found).is_equal("Unseen.")
	assert_int(page.lines.size()).is_equal(1)
	assert_bool(page.lines[0].by_choice).is_true()


func test_loose_notes_count_as_observations() -> void:
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"stumps_at_great_cedars")
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"edge_paths_unharmed")
	assert_bool(_book.has_note(&"stumps_at_great_cedars")).is_true()
	assert_bool(_book.has_note(&"edge_paths_unharmed")).is_true()


func test_humbaba_deduction_waits_for_a_block_of_three() -> void:
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"stumps_at_great_cedars")
	BestiaryDiscovery.route_completed(_book, CATALOG, OBSERVE, &"edge_paths_unharmed")
	var result := _book.try_link(
		CATALOG, &"humbaba", &"stumps_at_great_cedars", &"edge_paths_unharmed"
	)
	assert_str(result.status).is_equal("pending")
	assert_bool(_book.has_line(&"humbaba", &"felling_calls_him")).is_false()
