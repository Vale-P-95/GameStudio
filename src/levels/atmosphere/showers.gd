## Passing showers: on some game days it rains for a while, then clears. The clock keeps
## running, unlike the weather presets of the story. The same day always brings the same
## weather. Data: `day_cycle.showers` of a land's light presets, {"chance": 0-1 per day,
## "hours": how long it lasts, "peak": 0-1, above 0.5 it thunders}.
class_name Showers
extends RefCounted

## Game hours in which a shower starts and stops.
const RAMP := 0.5
const FIRST_START := 7.0
const LAST_START := 16.0


## How hard it rains at a time of a day. Day 0 is always dry: the game opens clear.
static func amount(day: int, hour: float, spec: Dictionary) -> float:
	if spec.is_empty() or day <= 0:
		return 0.0
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("shower %d" % day)
	if rng.randf() >= float(spec.get("chance", 0.0)):
		return 0.0
	var start := rng.randf_range(FIRST_START, LAST_START)
	var length := float(spec.get("hours", 2.0))
	var rise := smoothstep(start, start + RAMP, hour)
	var fall := 1.0 - smoothstep(start + length - RAMP, start + length, hour)
	return float(spec.get("peak", 1.0)) * rise * fall


## The light and sky of an hour as they look under `wet` rain: a weak sun, a closed grey sky
## and thicker fog. `values` is a sample of the day cycle.
static func overcast(values: Dictionary, wet: float) -> Dictionary:
	if wet <= 0.0:
		return values
	var out := values.duplicate()
	out["energy"] = float(values["energy"]) * (1.0 - 0.7 * wet)
	out["fog_density"] = float(values["fog_density"]) * (1.0 + 0.9 * wet)
	out["cloud_coverage"] = lerpf(float(values.get("cloud_coverage", 0.5)), 0.92, wet)
	for key: String in ["light_color", "ambient_color", "fog_color", "sky_top", "sky_horizon"]:
		if values.has(key):
			var colour: Color = values[key]
			var grey := colour.get_luminance()
			var shade := Color(grey * 0.92, grey * 0.97, grey * 1.04)
			out[key] = colour.lerp(shade, 0.75 * wet)
	if values.has("cloud_light"):
		var cloud: Color = values["cloud_light"]
		out["cloud_light"] = cloud.lerp(cloud.darkened(0.35), wet)
	return out
