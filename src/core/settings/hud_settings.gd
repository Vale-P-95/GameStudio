## What stays written on the screen while playing, kept in user settings.
class_name HudSettings
extends RefCounted

## The player showed or put away a piece of the HUD.
signal changed

const SECTION := "hud"
const KEYS: Array[StringName] = [&"vitals", &"minimap"]

## Settings file. Injected so tests can point elsewhere.
var path: String
## The health bar, with the stamina line under it.
var vitals := true
## The small round map in the top right corner.
var minimap := true


func _init(settings_path: String = "user://settings.cfg") -> void:
	path = settings_path


## Shows `key` if hidden, hides it if shown, keeps the choice and tells the HUD.
func toggle(key: StringName) -> void:
	set(key, not get(key))
	save()
	changed.emit()


func save() -> void:
	var config := ConfigFile.new()
	config.load(path)
	for key in KEYS:
		config.set_value(SECTION, key, get(key))
	config.save(path)


func load_saved() -> void:
	var config := ConfigFile.new()
	if config.load(path) != OK:
		return
	for key in KEYS:
		set(key, bool(config.get_value(SECTION, key, get(key))))
