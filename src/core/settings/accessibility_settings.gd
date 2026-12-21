## Comfort options that every feedback effect must respect
## (design/mechanics/meccaniche-di-gioco.md, section 8, "Accessibilita").
class_name AccessibilitySettings
extends Resource

## Camera shake strength, 0 = none, 1 = full.
@export_range(0.0, 1.0) var shake_strength: float = 1.0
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
