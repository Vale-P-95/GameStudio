## The single preset screen of the first launch
## (design/levels/stillmere/onboarding-15-minuti.md, sections 1 and 6; I-88, I-99):
## three switches, sight, hearing and motion, each turning on a group of
## comfort options. Kept in user settings and applied at every start.
class_name ComfortPresets
extends RefCounted

const SECTION := "presets"

## Gentler on the eyes: no bright flashes, shorter hit-stop.
var sight := false
## Sounds that matter are written on screen.
var hearing := false
## Gentler on motion: no shake, no camera punches, no slow motion.
var motion := false
## True once the player went through the screen (or kept the default).
var chosen := false
## Settings file. Injected so tests can point elsewhere.
var path: String


func _init(settings_path: String = "user://settings.cfg") -> void:
	path = settings_path


## Writes the switches into `settings`. Switches left off restore the default.
func apply(settings: AccessibilitySettings) -> void:
	var defaults := AccessibilitySettings.new()
	settings.reduce_flashing = sight or defaults.reduce_flashing
	settings.hitstop_strength = 0.5 if sight else defaults.hitstop_strength
	settings.sound_captions = hearing or defaults.sound_captions
	settings.reduce_camera_motion = motion or defaults.reduce_camera_motion
	settings.shake_strength = 0.0 if motion else defaults.shake_strength
	settings.allow_slow_motion = defaults.allow_slow_motion and not motion


## Saves the switches and marks the screen as seen.
func save() -> void:
	chosen = true
	var config := ConfigFile.new()
	config.load(path)
	config.set_value(SECTION, "sight", sight)
	config.set_value(SECTION, "hearing", hearing)
	config.set_value(SECTION, "motion", motion)
	config.set_value(SECTION, "chosen", true)
	config.save(path)


## Reads the saved switches. Returns true if the screen was already seen.
func load_saved() -> bool:
	var config := ConfigFile.new()
	if config.load(path) != OK:
		return false
	sight = bool(config.get_value(SECTION, "sight", false))
	hearing = bool(config.get_value(SECTION, "hearing", false))
	motion = bool(config.get_value(SECTION, "motion", false))
	chosen = bool(config.get_value(SECTION, "chosen", false))
	return chosen
