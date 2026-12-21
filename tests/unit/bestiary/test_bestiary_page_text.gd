extends GdUnitTestSuite
## Text of a Bestiary page and of the notebook (BestiaryPageText).

const SLICE := preload("res://src/resources/bestiary/slice_catalog.tres")
const CEDAR := preload("res://src/resources/bestiary/cedar_deep_catalog.tres")

var _book: Bestiary


func before_test() -> void:
	_book = Bestiary.new()


func test_missing_lines_show_only_their_category() -> void:
	# Arrange
	var page: BestiaryPage = SLICE.page(&"hodag")
	# Act
	var text := BestiaryPageText.page_bbcode(page, _book)
	# Assert
	assert_str(text).contains("Savage.")
	assert_str(text).contains("(What it looks like)")
	assert_str(text).not_contains(page.line(&"tracks").text)


func test_a_written_line_replaces_its_placeholder() -> void:
	_book.add_line(&"hodag", &"tracks")
	var text := BestiaryPageText.page_bbcode(SLICE.page(&"hodag"), _book)
	assert_str(text).contains(SLICE.page(&"hodag").line(&"tracks").text)
	assert_str(text).not_contains("(What it looks like)")


func test_a_heard_line_is_shown_as_heard_not_written() -> void:
	_book.hear_line(&"tarantasio", &"drain")
	var text := BestiaryPageText.page_bbcode(SLICE.page(&"tarantasio"), _book)
	assert_str(text).contains("Heard, not yet written:")


func test_a_written_heard_line_is_in_the_slanted_hand() -> void:
	var page_line: PageLineData = CEDAR.page(&"humbaba").line(&"set_to_guard")
	var text := BestiaryPageText.line_bbcode(page_line, true, true)
	assert_str(text).is_equal("[i]%s[/i]" % page_line.text)


func test_the_squonk_page_says_only_the_name() -> void:
	var text := BestiaryPageText.page_bbcode(CEDAR.page(&"squonk"), _book)
	assert_str(text).contains("Only the name.")
	assert_str(text).contains("(What it does)")


func test_tales_and_curator_appear_only_once_catalogued() -> void:
	var page: BestiaryPage = SLICE.page(&"kappa")
	assert_str(BestiaryPageText.page_bbcode(page, _book)).not_contains(page.curator_note)
	_book.catalogue(&"kappa")
	var text := BestiaryPageText.page_bbcode(page, _book)
	assert_str(text).contains(page.curator_note)
	assert_str(text).contains(page.tale_versions[0].text)


func test_a_warden_page_counts_the_links_waiting() -> void:
	_book.add_note(&"stumps_at_great_cedars")
	_book.add_note(&"edge_paths_unharmed")
	_book.try_link(CEDAR, &"humbaba", &"stumps_at_great_cedars", &"edge_paths_unharmed")
	var text := BestiaryPageText.page_bbcode(CEDAR.page(&"humbaba"), _book)
	assert_str(text).contains("Links waiting: 1 of 3")


func test_the_notebook_groups_notes_by_creature() -> void:
	BestiaryDiscovery.route_completed(_book, SLICE, DiscoveryRoute.Kind.OBSERVE, &"stump_gouges")
	var text := BestiaryPageText.notebook_bbcode(SLICE, _book)
	assert_str(text).contains("[b]Hodag[/b]")
	assert_str(text).not_contains("[b]Kappa[/b]")


func test_an_empty_notebook_says_where_to_start() -> void:
	assert_str(BestiaryPageText.notebook_bbcode(SLICE, _book)).contains("No notes yet")
