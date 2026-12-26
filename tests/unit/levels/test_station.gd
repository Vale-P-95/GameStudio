## The prompt over a station: it speaks the language of the moment, not the one it was born in.
extends GdUnitTestSuite

const KEY := "UI.NPC.TALK"

var _locale := ""


func before_test() -> void:
	_locale = TranslationServer.get_locale()


func after_test() -> void:
	TranslationServer.set_locale(_locale)


func test_prompt_follows_a_change_of_language() -> void:
	TranslationServer.set_locale("en")
	var station: Station = auto_free(Station.create(KEY, 1.0))
	add_child(station)
	var english := station.prompt_text()
	TranslationServer.set_locale("it")
	station._write()
	assert_str(station.prompt_text()).is_not_equal(english)


func test_tail_is_added_with_the_key_filled_in() -> void:
	var station: Station = auto_free(Station.create("Anything", 1.0, "  [{key}]"))
	assert_str(station.prompt_text()).starts_with("Anything  [").not_contains("{key}")
