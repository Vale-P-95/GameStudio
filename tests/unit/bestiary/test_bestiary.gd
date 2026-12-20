extends GdUnitTestSuite

const HODAG := &"hodag"
const HODAG_DATA := preload("res://src/resources/creatures/hodag.tres")

var _book: Bestiary


func before_test() -> void:
	_book = Bestiary.new()


func test_new_creature_is_unknown() -> void:
	assert_int(_book.state_of(HODAG)).is_equal(Bestiary.State.UNKNOWN)
	assert_array(_book.lines_of(HODAG)).is_empty()


func test_sight_then_line_moves_to_studied() -> void:
	_book.sight(HODAG)
	assert_int(_book.state_of(HODAG)).is_equal(Bestiary.State.SIGHTED)
	assert_bool(_book.add_line(HODAG, &"smell")).is_true()
	assert_int(_book.state_of(HODAG)).is_equal(Bestiary.State.STUDIED)
	assert_bool(_book.has_line(HODAG, &"smell")).is_true()


func test_a_line_is_written_once() -> void:
	_book.add_line(HODAG, &"smell")
	assert_bool(_book.add_line(HODAG, &"smell")).is_false()
	assert_int(_book.lines_of(HODAG).size()).is_equal(1)


func test_catalogue_grants_passage_once() -> void:
	assert_bool(_book.catalogue(HODAG, &"bellow")).is_true()
	assert_bool(_book.catalogue(HODAG, &"bellow")).is_false()
	assert_int(_book.state_of(HODAG)).is_equal(Bestiary.State.CATALOGUED)
	assert_array(_book.passages()).contains_exactly([&"bellow"])
	assert_int(_book.catalogued_count()).is_equal(1)


func test_sight_does_not_lower_a_catalogued_page() -> void:
	_book.catalogue(HODAG)
	_book.sight(HODAG)
	_book.add_line(HODAG, &"tracks")
	assert_int(_book.state_of(HODAG)).is_equal(Bestiary.State.CATALOGUED)


func test_save_and_load_round_trip() -> void:
	_book.add_line(HODAG, &"tracks")
	_book.catalogue(HODAG, &"bellow")
	var restored := Bestiary.new()
	restored.load_state(JSON.parse_string(JSON.stringify(_book.save_state())))
	assert_int(restored.state_of(HODAG)).is_equal(Bestiary.State.CATALOGUED)
	assert_bool(restored.has_line(HODAG, &"tracks")).is_true()
	assert_bool(restored.has_passage(&"bellow")).is_true()


func test_page_text_shows_only_found_lines() -> void:
	var data: CreatureData = HODAG_DATA
	assert_array(_book.page_text(data)).is_empty()
	_book.add_line(HODAG, &"smell")
	var page := _book.page_text(data)
	assert_array(page).contains_exactly([data.page_as_found, data.get_line(&"smell").text])


func test_page_bbcode_hides_missing_lines_and_shows_passage() -> void:
	var data: CreatureData = HODAG_DATA
	_book.add_line(HODAG, &"smell")
	var text := BestiaryPanel.page_bbcode(data, _book)
	assert_str(text).contains(data.get_line(&"smell").text)
	assert_str(text).not_contains(data.get_line(&"tracks").text)
	assert_str(text).not_contains("Passage:")
	_book.catalogue(HODAG, &"bellow")
	assert_str(BestiaryPanel.page_bbcode(data, _book)).contains("Passage: Bellow")
