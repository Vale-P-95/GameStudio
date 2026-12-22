## Comfort options that every feedback effect must respect
## (design/mechanics/meccaniche-di-gioco.md, section 8, "Accessibilita").
class_name AccessibilitySettings
extends Resource

## The values of the "pencil pages" screen, kept in user settings.
const ASSIST: Array[StringName] = [
	&"offscreen_indicator",
	&"shake_strength",
	&"vibration_strength",
	&"parry_window_scale",
	&"dodge_window_scale",
	&"posture_scale",
	&"damage_taken_scale",
	&"game_speed",
	&"aim_assist",
]
const SECTION := "assist"

## Camera shake strength, 0 = none, 1 = full.
@export_range(0.0, 1.0) var shake_strength: float = 1.0
## Controller rumble strength, 0 = off, 1 = full (I-161).
@export_range(0.0, 1.0) var vibration_strength: float = 1.0
## Hit-stop length, 0 = never freeze, 1 = full (I-103).
@export_range(0.0, 1.0) var hitstop_strength: float = 1.0
## Replaces bright flashes with a soft tint.
@export var reduce_flashing := false
## Turns off FOV kicks and camera punches; shake follows `shake_strength`.
@export var reduce_camera_motion := false
## Lets the perfect-dodge slow motion run (off keeps time steady).
@export var allow_slow_motion := true
## Writes on screen what important sounds say (the hodag's hoof scrape).
@export var sound_captions := false
## Edge marker for attacks that start out of view (I-98).
@export var offscreen_indicator := true
@export_group("Pencil pages")
## Widens the parry window (I-102).
@export_range(1.0, 2.0) var parry_window_scale: float = 1.0
## Lengthens dodge invulnerability, never past the dodge itself.
@export_range(1.0, 2.0) var dodge_window_scale: float = 1.0
## How fast creature posture breaks.
@export_range(1.0, 2.0) var posture_scale: float = 1.0
## Damage Wren takes.
@export_range(0.25, 1.0) var damage_taken_scale: float = 1.0
## Speed of the whole game.
@export_range(0.7, 1.0) var game_speed: float = 1.0
## Light pull of the sling toward a target near the crosshair, gamepad only.
@export_range(0.0, 1.0) var aim_assist: float = 0.5


## Saves the assist values into the settings file at `path`.
func save_assist(path: String = "user://settings.cfg") -> void:
	var config := ConfigFile.new()
	config.load(path)
	for key in ASSIST:
		config.set_value(SECTION, key, get(key))
	config.save(path)


## Reads the assist values; missing ones keep their default.
func load_assist(path: String = "user://settings.cfg") -> void:
	var config := ConfigFile.new()
	if config.load(path) != OK:
		return
	for key in ASSIST:
		set(key, config.get_value(SECTION, key, get(key)))
