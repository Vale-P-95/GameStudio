## The grey weather of the new harbour, on top of what the clock sets for the hour: an overcast sky
## with layers and dark bellies, whose light comes from everywhere and throws no hard shadow, and a
## sea mist that takes the colour of the low sky and veils the sky as well. At 0 nothing changes.
class_name HarbourWeather
extends Node

## The air in the thickest mist: it glows by itself, evenly, and hides the sky instead of taking its
## colour.
const MISTY: Dictionary[StringName, float] = {
	&"fog_light_energy": 1.0, &"fog_aerial_perspective": 0.0, &"fog_sun_scatter": 0.0
}

## What is left of the sun under a closed sky, and how much stronger the light of the sky is there.
@export_range(0.0, 1.0) var sun_left := 0.12
@export_range(1.0, 5.0) var sky_gain := 2.7
## Share of that light that does not reach the deepest corner under a roof.
@export_range(0.0, 1.0) var shelter := 0.6
## Share of the lanterns lit by day under the darkest sky.
@export_range(0.0, 1.0) var lamps_lit := 0.4
## Colours of the closed sky by day: where it is thin, its bellies, the horizon and the zenith.
@export var pale := Color("#DADEE1")
@export var belly := Color("#939BA1")
@export var horizon := Color("#DDE0E1")
@export var zenith := Color("#B4BBC0")
## Light that bounces about in a grey day, and the mist by day.
@export var ambient := Color("#C4CAD0")
@export var mist_colour := Color("#DAD9D5")
## Thickness of the thickest mist: at 0.043 things fade at some 60 metres.
@export var mist_density := 0.043

## How closed the sky is and how thick the mist, from 0 to 1.
var overcast := 0.0:
	set(value):
		overcast = clampf(value, 0.0, 1.0)
var mist := 0.0:
	set(value):
		mist = clampf(value, 0.0, 1.0)

## What the mist changes in the air and the clock may not say again: as it is when the air is clear.
var _clear := {}

@onready var _clock := get_node_or_null("../DayNightCycle") as DayNightCycle


func _ready() -> void:
	if _clock != null:
		_clock.lit.connect(_dress)


func _dress() -> void:
	var port := get_parent() as NarrowsPorto
	var environment := port.environment
	if _clear.is_empty():
		for title: StringName in MISTY:
			_clear[title] = environment.get(title)
	for title: StringName in MISTY:
		environment.set(title, lerpf(_clear[title], MISTY[title], mist))
	var paint := environment.sky.sky_material as ShaderMaterial
	var grey := maxf(overcast, mist)
	paint.set_shader_parameter(&"stratus", overcast)
	paint.set_shader_parameter(&"mist_veil", mist)
	var rain := port.get_node_or_null("Rain") as HarbourRain
	if rain != null:
		# In the mist the light comes from the air itself, under the roofs as well.
		rain.shelter = shelter * grey * (1.0 - 0.85 * mist)
	for corner: FinishedCorner in port.find_children("*", "FinishedCorner", false, false):
		corner.gloom = lamps_lit * smoothstep(0.75, 1.0, overcast)
	if grey <= 0.0:
		return
	# The colours are those of the day: by night the same weather is as dark as the night is.
	var day := 1.0 - DayNightCycle.night_amount(_clock.time_of_day)
	var share := grey * day
	port.sun.light_energy *= lerpf(1.0, sun_left, grey)
	environment.ambient_light_color = environment.ambient_light_color.lerp(ambient, share)
	environment.ambient_light_energy *= lerpf(1.0, sky_gain, share)
	environment.fog_light_color = environment.fog_light_color.lerp(horizon, share)
	for told: Array in [
		[&"cloud_light_color", pale],
		[&"cloud_shade_color", belly],
		[&"sky_horizon_color", horizon],
		[&"sky_top_color", zenith],
	]:
		var now: Color = paint.get_shader_parameter(told[0])
		paint.set_shader_parameter(told[0], now.lerp(told[1], share))
	# Behind a closed sky no side of the horizon burns.
	var two_sided := float(paint.get_shader_parameter(&"far_side"))
	paint.set_shader_parameter(&"far_side", two_sided * (1.0 - share))
	var covered := float(paint.get_shader_parameter(&"cloud_coverage"))
	paint.set_shader_parameter(&"cloud_coverage", lerpf(covered, 0.92, overcast))
	if mist > 0.0:
		var veil := environment.fog_light_color.lerp(mist_colour, mist * day)
		environment.fog_light_color = veil
		environment.fog_density = lerpf(environment.fog_density, mist_density, mist)
		paint.set_shader_parameter(&"mist_color", veil)
