## The game's language (docs/tech/localizzazione.md, section 4, point 4):
## switched at runtime with TranslationServer and kept in user settings.
class_name LanguageSettings
extends RefCounted

## Languages offered, in menu order: locale code and its own name.
const LANGUAGES := [["en", "English"], ["it", "Italiano"]]
const SECTION := "language"
const KEY := "locale"

## Settings file. Injected so tests can point elsewhere.
var path: String


func _init(settings_path: String = "user://settings.cfg") -> void:
	path = settings_path


## Current locale code ("en", "it").
func current() -> String:
	return TranslationServer.get_locale().substr(0, 2)


## Sets the locale and saves it. Unknown codes fall back to English.
func set_language(code: String) -> void:
	if not has_language(code):
		code = "en"
	TranslationServer.set_locale(code)
	var config := ConfigFile.new()
	config.load(path)
	config.set_value(SECTION, KEY, code)
	config.save(path)


## Moves to the next offered language and returns its code.
func cycle() -> String:
	var codes := LANGUAGES.map(func(entry: Array) -> String: return entry[0])
	var index := codes.find(current())
	var next: String = codes[(index + 1) % codes.size()]
	set_language(next)
	return next


## The language's own name, for the menu.
func display_name(code: String) -> String:
	for entry: Array in LANGUAGES:
		if entry[0] == code:
			return entry[1]
	return code


## True if `code` is offered.
func has_language(code: String) -> bool:
	for entry: Array in LANGUAGES:
		if entry[0] == code:
			return true
	return false


## Applies the saved language, if any. Returns the locale in use.
func load_saved() -> String:
	var config := ConfigFile.new()
	if config.load(path) == OK:
		var code := str(config.get_value(SECTION, KEY, ""))
		if has_language(code):
			TranslationServer.set_locale(code)
	return current()
