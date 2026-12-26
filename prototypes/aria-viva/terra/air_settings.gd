## The air of a land hour by hour, from its data file (`data/<land>.json`), and what the running
## game says right now: sun, colours, wind, rain. No number of the look lives in this code.
##
## `sample(hour, wet)` needs no game and is what a test calls; `read(world)` adds the light of the
## moment. Colours come back linear, lengths in metres, wind in metres per second.
class_name AirSettings
extends RefCounted

const FOLDER := "data"
const PRESETS_TAIL := "_light_presets"

var data: Dictionary = {}


## The settings of a running land, or null if it has no air file.
static func for_world(world: Node) -> RefCounted:
	var path := str(world.get("lighting_path"))
	return for_land(path.get_file().get_basename().trim_suffix(PRESETS_TAIL))


## The settings of a land by name ("cedar_deep"), or null if it has no air file.
static func for_land(land: String) -> RefCounted:
	var settings := new()
	var folder := (settings.get_script() as Script).resource_path.get_base_dir()
	var path := folder.path_join(FOLDER).path_join(land + ".json")
	if land.is_empty() or not FileAccess.file_exists(path):
		return null
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		push_error("AirSettings: %s is not valid" % path)
		return null
	settings.data = parsed
	return settings


## The air at an hour (0-24) under `wet` rain (0-1): "sigma" 1/m at `floor_y`, falling by 1/e
## every "height" m; "far_sigma" past the volume; "sun_tint" and "shade_tint"; "forward_g",
## "back_g", "back_share" of the two lobes; and the low mist, see `mist`.
func sample(hour: float, wet := 0.0) -> Dictionary:
	var out := blend(data["keys"], hour)
	out.merge(data["air"])
	var rain: Dictionary = data["rain"]
	out["sigma"] *= lerpf(1.0, float(rain["sigma_gain"]), wet)
	out["far_sigma"] *= lerpf(1.0, float(rain["sigma_gain"]), wet)
	out["height"] *= lerpf(1.0, float(rain["height_gain"]), wet)
	out["sun_gain"] *= lerpf(1.0, float(rain["sun_gain"]), wet)
	for key: String in ["sun_tint", "shade_tint"]:
		var tint: Color = out[key]
		var level := tint.get_luminance()
		out[key] = tint.lerp(Color(level, level, level), float(rain["grey"]) * wet)
	out["mist"] = mist(hour, wet)
	return out


## The mist that lies on the ground. "amount" (0-1) is how much there should be at this hour:
## enough for who draws it still. Who makes it flow uses "birth" and "death" instead, in shares of
## a full layer per hour of the game: it is born after sunset, more over water ("over_water"),
## and the sun eats it in the morning. "sigma" (1/m) and "depth" (m) are those of a full layer.
func mist(hour: float, wet := 0.0) -> Dictionary:
	var spec: Dictionary = data["mist"]
	var rain: Dictionary = data["rain"]
	var rising := _ramp(hour, spec["rises"])
	var burning := _ramp(hour, spec["burns"])
	var left := float(spec["left_at_noon"])
	var amount := left
	var birth := 0.0
	var death := 0.0
	if burning >= 0.0:
		amount = lerpf(1.0, left, burning)
		death = float(spec["death_per_hour"]) * smoothstep(0.0, 0.3, burning)
	elif rising >= 0.0:
		amount = lerpf(left, 1.0, rising)
		birth = float(spec["birth_per_hour"])
	elif _between(hour, float(spec["rises"][1]), float(spec["burns"][0])):
		amount = 1.0
		birth = float(spec["birth_per_hour"]) * 0.5
	else:
		death = float(spec["death_per_hour"])
	# Falling rain beats the mist down; then the wet ground keeps a little of it alive.
	amount *= lerpf(1.0, float(rain["washes_mist"]), wet)
	amount = maxf(amount, float(rain["mist_floor"]) * wet)
	return {
		"amount": amount,
		# 1 = the ground cools as on a clear night, 0 = the sun warms it.
		"night": clampf(inverse_lerp(left, 1.0, amount), 0.0, 1.0),
		"birth": birth,
		"death": death,
		"sigma": float(spec["sigma"]),
		"depth": float(spec["depth_m"]),
		"over_water": float(spec["over_water"]),
	}


## Everything the air needs from a running land. On top of `sample`: "hour", "wet", "to_sun" (unit
## vector), "sun_light" and "sky_light" (linear colour times energy, tints and gains applied),
## "wind" (x, z in m/s in the open) and "wind_in_forest" (share left under the crowns).
func read(world: Node) -> Dictionary:
	var nodes: Dictionary = data["clock_nodes"]
	var clock := world.get_node_or_null(NodePath(String(nodes["clock"])))
	var hour := float(clock.get("time_of_day")) if clock != null else 12.0
	var wet := _wetness(world.get_node_or_null(NodePath(String(nodes["rain"]))))
	var out := sample(hour, wet)
	out["hour"] = hour
	out["wet"] = wet
	var sun: DirectionalLight3D = world.get("sun")
	var env: Environment = world.get("environment")
	out["to_sun"] = sun.global_basis.z.normalized()
	var strength := sun.light_energy * float(out["sun_gain"])
	out["sun_light"] = _lit(sun.light_color, out["sun_tint"], strength)
	var sky := env.ambient_light_energy * float(out["shade_gain"])
	out["sky_light"] = _lit(env.ambient_light_color, out["shade_tint"], sky)
	if data["air"].get("land_colours", false):
		# Who lights the land chose the colour of its distances: the fog of the engine. Air in shade
		# ends on that very colour, air in the sun has the colour of the sun; ours is only how much.
		out["sun_light"] = sun.light_color.srgb_to_linear() * strength
		var haze := env.fog_light_color.srgb_to_linear() * env.fog_light_energy
		out["sky_light"] = haze * float(out["shade_gain"])
	out["wind"] = _wind(world.get_node_or_null(NodePath(String(nodes["wind"]))))
	out["wind_in_forest"] = float(data["wind"]["in_forest"])
	return out


## Numbers of the effect itself (`aria/living_air_settings.gd`) chosen for this land: the block
## "effect" of its file, where lists of two and three numbers are vectors; "flow_gain" of the hour
## thickens the flowing fog and "gaps", if the land has it, is the "canopy_open" of the hour.
func effect_numbers(state: Dictionary) -> Dictionary:
	var out := {}
	var spec: Dictionary = data["effect"]
	for key: String in spec:
		var value: Variant = spec[key]
		if value is Array and value.size() == 2:
			value = Vector2(value[0], value[1])
		elif value is Array:
			value = Vector3(value[0], value[1], value[2])
		out[StringName(key)] = value
	out[&"fog_gain"] = float(spec["fog_gain"]) * float(state.get("flow_gain", 1.0))
	if state.has("gaps"):
		out[&"canopy_open"] = float(state["gaps"])
	return out


## Values at an hour, blended between the two keys around it; the day wraps at midnight. Strings
## are colours.
static func blend(keys: Array, hour: float) -> Dictionary:
	var h := fposmod(hour, 24.0)
	var next := 0
	while next < keys.size() and float(keys[next]["hour"]) <= h:
		next += 1
	var a: Dictionary = keys[posmod(next - 1, keys.size())]
	var b: Dictionary = keys[next % keys.size()]
	var span := fposmod(float(b["hour"]) - float(a["hour"]), 24.0)
	var t := 0.0 if span <= 0.0 else fposmod(h - float(a["hour"]), 24.0) / span
	var out := {}
	for key: String in a:
		if key == "hour":
			continue
		if a[key] is String:
			out[key] = Color(a[key]).lerp(Color(b[key]), t)
		else:
			out[key] = lerpf(float(a[key]), float(b[key]), t)
	return out


## How far an hour is through a stretch of the day that may cross midnight, or -1 out of it.
static func _ramp(hour: float, stretch: Array) -> float:
	var from := float(stretch[0])
	var to := float(stretch[1])
	if not _between(hour, from, to):
		return -1.0
	return fposmod(hour - from, 24.0) / fposmod(to - from, 24.0)


static func _between(hour: float, from: float, to: float) -> bool:
	return fposmod(hour - from, 24.0) < fposmod(to - from, 24.0)


## The colour of the air under a light: the tint chosen for the land, as bright as the light of
## the game is now. The light gives the strength and the tint the hue, so nothing is coloured twice.
static func _lit(light: Color, tint: Color, energy: float) -> Color:
	var strength := light.srgb_to_linear().get_luminance() * energy
	var hue := tint.srgb_to_linear()
	var level := strength / maxf(hue.get_luminance(), 0.001)
	return Color(hue.r * level, hue.g * level, hue.b * level)


## The rain has no public value: its private one is read, and without it the day is dry.
static func _wetness(rain: Node) -> float:
	var amount: Variant = rain.get("_amount") if rain != null else null
	return clampf(float(amount), 0.0, 1.0) if amount != null else 0.0


func _wind(field: Node) -> Vector2:
	if field == null:
		return Vector2.ZERO
	var time: Variant = field.get("_time")
	var strength: float = field.call(
		"strength_at",
		float(time) if time != null else 0.0,
		field.get("strength"),
		field.get("breathing"),
		field.get("breathing_period")
	)
	# The same rule by which the wind of the game grows with the storm.
	strength *= 1.0 + float(data["wind"]["storm_gain"]) * float(field.get("storm"))
	var way: Vector2 = field.call("direction")
	return way * strength * float(data["wind"]["metres_per_second"])
