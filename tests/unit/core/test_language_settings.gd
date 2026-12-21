extends GdUnitTestSuite
## Runtime language switch (docs/tech/localizzazione.md, section 4).

const PATH := "user://test_language_settings.cfg"

var _before := ""


func before_test() -> void:
	_before = TranslationServer.get_locale()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func after_test() -> void:
	TranslationServer.set_locale(_before)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))


func test_switching_to_italian_translates_keys_and_is_remembered() -> void:
	var language := LanguageSettings.new(PATH)
	language.set_language("it")
	assert_str(TranslationServer.translate("UI.BESTIARY.TITLE")).is_equal("Bestiario")
	TranslationServer.set_locale("en")
	assert_str(TranslationServer.translate("UI.BESTIARY.TITLE")).is_equal("Bestiary")
	assert_str(LanguageSettings.new(PATH).load_saved()).is_equal("it")


func test_unknown_language_falls_back_to_english() -> void:
	var language := LanguageSettings.new(PATH)
	language.set_language("xx")
	assert_str(language.current()).is_equal("en")


func test_cycle_walks_the_offered_languages() -> void:
	var language := LanguageSettings.new(PATH)
	language.set_language("en")
	assert_str(language.cycle()).is_equal("it")
	assert_str(language.cycle()).is_equal("en")


func test_every_hint_key_has_both_languages() -> void:
	for hint in GameSession.hints.catalog:
		for code in ["en", "it"]:
			TranslationServer.set_locale(code)
			assert_str(TranslationServer.translate(hint.text_key)).is_not_equal(hint.text_key)
