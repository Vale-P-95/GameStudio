## Applies the light presets of the visual bible (D-032) to the sun and the environment.
## Values live in `data/stillmere_light_presets.json`, one preset per moment of the chapter.
class_name StillmereLighting
extends RefCounted

const DEFAULT_PATH := "res://src/levels/stillmere/data/stillmere_light_presets.json"

var presets: Dictionary = {}
var scene_presets: Dictionary = {}
## Sky, water, mist and light shafts of the land (StorybookAtmosphere); empty when absent.
var atmosphere: Dictionary = {}


## Loads the preset file. Returns null when it is missing or not valid JSON.
static func load_file(path: String = DEFAULT_PATH) -> StillmereLighting:
	if not FileAccess.file_exists(path):
		return null
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		return null
	var lighting := StillmereLighting.new()
	lighting.presets = parsed["presets"]
	lighting.scene_presets = parsed["scene_presets"]
	lighting.atmosphere = parsed.get("atmosphere", {})
	lighting._put_away()
	return lighting


## A preset with "off" is kept in the file but out of the game: no rest and no scene brings it, and
## the scenes that asked for it get the preset that "off" names.
func _put_away() -> void:
	for preset_name: String in presets.keys():
		var instead: String = presets[preset_name].get("off", "")
		if instead == "":
			continue
		presets.erase(preset_name)
		for scene_id: String in scene_presets:
			if scene_presets[scene_id] == preset_name:
				scene_presets[scene_id] = instead


## Preset name for a dialogue/scene id, or an empty string when the scene keeps the light.
func preset_for_scene(scene_id: String) -> String:
	return scene_presets.get(scene_id, "")


## Sets sun and environment to a preset. Returns false for an unknown name.
func apply(preset_name: String, sun: DirectionalLight3D, env: Environment) -> bool:
	if not presets.has(preset_name):
		return false
	var p: Dictionary = presets[preset_name]
	sun.light_color = Color(p["light_color"])
	sun.light_energy = float(p["energy"])
	sun.rotation_degrees = Vector3(float(p["rot_x"]), float(p["rot_y"]), 0.0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(p["ambient_color"])
	env.ambient_light_energy = float(p["ambient_energy"])
	env.fog_enabled = true
	env.fog_light_color = Color(p["fog_color"])
	env.fog_density = float(p["fog_density"])
	# Optional: distant planes take the colour of the sky, and the haze glows toward the sun.
	env.fog_aerial_perspective = float(p.get("fog_aerial", 0.0))
	env.fog_sun_scatter = float(p.get("fog_sun_scatter", 0.0))
	return true


## Names of the presets sorted by their `moment` (the order of the chapter).
func ordered_names() -> PackedStringArray:
	var names: Array = presets.keys()
	names.sort_custom(func(a: String, b: String) -> bool: return _moment(a) < _moment(b))
	return PackedStringArray(names)


## The preset that follows `current` in moment order, wrapping to the first. This is what a
## rest does: the day moves on. An unknown or empty `current` gives the first preset.
func next_preset(current: String) -> String:
	var names := ordered_names()
	if names.is_empty():
		return ""
	var index := names.find(current)
	return names[(index + 1) % names.size()]


func _moment(preset_name: String) -> int:
	return int(presets[preset_name].get("moment", 0))
