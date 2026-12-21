extends GdUnitTestSuite
## One-line hints, shown once (design/levels/stillmere/onboarding-15-minuti.md, section 5).


func _hint(id: StringName, key: String) -> HintData:
	var hint := HintData.new()
	hint.id = id
	hint.text_key = key
	return hint


func _book() -> HintBook:
	var hints: Array[HintData] = [
		_hint(&"move", "HINT.MOVE"),
		_hint(&"lock_on", "HINT.LOCK_ON"),
		_hint(&"dodge", "HINT.DODGE")
	]
	return HintBook.new(hints)


func test_a_hint_shows_once_and_only_one_at_a_time() -> void:
	var book := _book()
	assert_bool(book.request(&"move")).is_true()
	assert_bool(book.request(&"lock_on")).is_false()
	book.complete(&"move")
	assert_object(book.current).is_null()
	assert_bool(book.request(&"move")).is_false()
	assert_bool(book.request(&"lock_on")).is_true()


func test_completing_another_hint_leaves_the_line_alone() -> void:
	var book := _book()
	book.request(&"move")
	book.complete(&"dodge")
	assert_str(String(book.current.id)).is_equal("move")


func test_the_help_page_lists_shown_hints_in_catalog_order() -> void:
	var book := _book()
	book.request(&"dodge")
	book.complete(&"dodge")
	book.request(&"move")
	var ids := book.help_page().map(func(h: HintData) -> String: return String(h.id))
	assert_array(ids).is_equal(["move", "dodge"])


func test_shown_hints_survive_a_save_and_load() -> void:
	var book := _book()
	book.request(&"lock_on")
	var state := book.save_state()
	var other := _book()
	other.load_state(state)
	assert_bool(other.was_shown(&"lock_on")).is_true()
	assert_bool(other.request(&"lock_on")).is_false()
	assert_object(other.current).is_null()


func test_the_text_puts_the_bound_key_in_place() -> void:
	var hint := _hint(&"lock_on", "HINT.LOCK_ON")
	hint.action = &"lock_on"
	var text := hint.text(func(_key: String) -> String: return "{key}: lock on")
	assert_str(text).is_equal("%s: lock on" % HintData.key_label(&"lock_on"))
	assert_str(HintData.key_label(&"lock_on")).is_not_empty()
