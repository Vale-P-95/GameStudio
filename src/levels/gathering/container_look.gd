## How much the containers stand out (design/mechanics/scrigni-e-ricompense.md): size, colour,
## light. Read once from container_look.json, the only place where these numbers are.
class_name ContainerLook
extends RefCounted

const PATH := "res://src/resources/containers/container_look.json"
## Colours of weapon_part.gdshader that take the light of a paint.
const TONES: PackedStringArray = ["colour", "light_colour", "dark_colour", "worn_colour"]

static var _file: Dictionary = {}


## One group of the file: "scale", "paint", "glow", "glint", "light", "motes" or "opening".
static func part(group: String) -> Dictionary:
	if _file.is_empty():
		_file = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	return _file[group]


## How many times its modelled size a kind of container is; the caches and their signs keep theirs.
static func scale_of(kind: String) -> float:
	return float(part("scale").get(kind, 1.0))


## Sets `paint` of the container `model_id` apart from its land, in place: wood and metal lighter
## and with less dirt, or deeper where the land is all snow (a gain below 1).
static func set_apart(paint: ShaderMaterial, model_id: String) -> void:
	var values := part("paint").duplicate()
	for land: String in values["lands"]:
		if model_id.begins_with(land):
			values.merge(values["lands"][land], true)
	var metal: Variant = paint.get_shader_parameter("metallic")
	var is_metal := metal != null and float(metal) >= float(values["metal_from"])
	var gain := float(values["metal_gain" if is_metal else "wood_gain"])
	for tone in TONES:
		var was: Variant = paint.get_shader_parameter(tone)
		if was is Color:
			paint.set_shader_parameter(tone, lit(was, gain))
	var grime: Variant = paint.get_shader_parameter("grime")
	if grime != null:
		paint.set_shader_parameter("grime", float(grime) * float(values["grime"]))


## `tone` made `gain` times lighter, less and less the paler it is, or darker; the hue stays.
static func lit(tone: Color, gain: float) -> Color:
	var peak := maxf(tone.r, maxf(tone.g, tone.b))
	var by := lerpf(gain, 1.0, peak) if gain > 1.0 else gain
	return Color(tone.r * by, tone.g * by, tone.b * by, tone.a)
