extends GdUnitTestSuite
## The book never takes or releases a pause that belongs to another screen.


func after_test() -> void:
	get_tree().paused = false


func test_the_book_stays_shut_over_a_paused_game_and_focuses_its_tab() -> void:
	var book: BestiaryPanel = auto_free(BestiaryPanel.new())
	add_child(book)
	get_tree().paused = true
	book.toggle()
	assert_bool(book.is_open()).is_false()
	assert_bool(get_tree().paused).is_true()
	get_tree().paused = false
	book.toggle()
	assert_bool(book.is_open()).is_true()
	var focused := get_viewport().gui_get_focus_owner() as Button
	assert_bool(focused != null and focused.button_pressed).is_true()
	book.toggle()
	assert_bool(get_tree().paused).is_false()


func test_cancel_closes_presets_opened_over_the_book_only() -> void:
	var book: BestiaryPanel = auto_free(BestiaryPanel.new())
	add_child(book)
	book.toggle()
	var screen := PresetScreen.new()
	screen.presets = ComfortPresets.new()
	screen.settings = AccessibilitySettings.new()
	add_child(screen)
	var cancel := InputEventAction.new()
	cancel.action = &"ui_cancel"
	cancel.pressed = true
	screen._unhandled_input(cancel)
	assert_bool(screen.is_queued_for_deletion()).is_true()
	assert_bool(book.is_open()).is_true()
	assert_bool(get_tree().paused).is_true()
	book.toggle()
