## How the camera answers the mouse and the right stick, kept in user settings.
class_name CameraSettings
extends RefCounted

const SECTION := "camera"
const KEYS: Array[StringName] = [
	&"mouse_sensitivity", &"stick_sensitivity", &"invert_x", &"invert_y"
]
const MIN_SENSITIVITY := 0.25
const MAX_SENSITIVITY := 2.0

## Settings file. Injected so tests can point elsewhere.
var path: String
## Multipliers on the camera's own speed, 1 = as designed.
var mouse_sensitivity := 1.0
var stick_sensitivity := 1.0
var invert_x := false
var invert_y := false


func _init(settings_path: String = "user://settings.cfg") -> void:
	path = settings_path


func save() -> void:
	var config := ConfigFile.new()
	config.load(path)
	for key in KEYS:
		config.set_value(SECTION, key, get(key))
	config.save(path)


## Reads the saved values; missing or impossible ones keep a safe value.
func load_saved() -> void:
	var config := ConfigFile.new()
	if config.load(path) != OK:
		return
	for key in KEYS:
		set(key, config.get_value(SECTION, key, get(key)))
	mouse_sensitivity = clampf(mouse_sensitivity, MIN_SENSITIVITY, MAX_SENSITIVITY)
	stick_sensitivity = clampf(stick_sensitivity, MIN_SENSITIVITY, MAX_SENSITIVITY)
