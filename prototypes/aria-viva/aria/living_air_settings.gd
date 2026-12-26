# PROTOTYPE - NOT FOR PRODUCTION
## Every number of the air that a designer may touch, with its unit. Colours are linear light.
## Usage: `air.settings.take({"low_sigma": 0.02, "sun_gain": 0.8})`, also while it runs.
class_name LivingAirSettings
extends Resource

@export_group("Base air")
## Low mist: extinction at `base_y` (1/m), metres to thin to a third, and the stretch from the eye
## (m) along which it grows in: before it the near blacks are untouched.
@export var low_sigma := 0.024
@export var low_height := 8.0
@export var low_ramp := Vector2(8.0, 45.0)
## Haze of the distance, thin and high.
@export var high_sigma := 0.002
@export var high_height := 220.0
@export var high_ramp := Vector2(40.0, 420.0)
## Height (m of the world) where the two densities are given.
@export var base_y := -4.0
## Share of the extinction for red, green, blue; and of that, the share sent on.
@export var low_extinction := Vector3(0.95, 1.0, 1.08)
@export var high_extinction := Vector3(0.66, 1.0, 1.65)
@export var low_albedo := Vector3(0.97, 0.98, 1.0)
@export var high_albedo := Vector3(0.88, 0.94, 1.0)
## Length of the rays that end in the sky (m).
@export var sky_distance := 1500.0
## Eddies of the low mist: strength 0..1 and size (m).
@export var noise_strength := 0.7
@export var noise_period := 5.0

@export_group("Light")
## Multiplies the sun of the scene; with `sun_irradiance` not zero that colour is used instead.
## 1 = light scattered once, as physics has it. The rest stands for the light that the mist hands
## on inside itself and for the eye, which opens up in the shade: it is a choice of the look.
@export var sun_gain := 2.1
## Most light the air can send to the eye, before the exposure of the picture; 0 = no end.
@export var light_most := 0.0
@export var sun_irradiance := Vector3.ZERO
## How much the air above dims the sun. 0: the colour of the sun is what arrives at the ground,
## the same that lights the things (as in volume/, nubi/, riferimento/). Above 0 it is dimmed twice.
@export var sun_fade := 0.0
## Light of the surroundings on air in the sun and on air in shadow.
@export var lit_ambient := Vector3(0.12, 0.1, 0.08)
@export var shade_ambient := Vector3(0.026, 0.058, 0.14)
## Phase: forward lobe, backward lobe, share of the second.
@export var lobes := Vector3(0.72, -0.2, 0.2)

@export_group("Flowing fog")
@export var fog_on := true
## Multiplies the density of HeavyAir.
@export var fog_gain := 1.7
@export var fog_sun_gain := 0.9
@export var fog_lobes := Vector3(0.7, -0.15, 0.55)
## Light handed on inside the fog: share, and depth it reaches compared with a straight ray.
@export var fog_deep_share := 0.35
@export var fog_deep_reach := 0.25
## Light of the sky on its top, part left at the bottom, how soon it dims.
@export var fog_sky := Vector3(0.24, 0.345, 0.58)
@export var fog_sky_floor := 0.14
@export var fog_sky_dims := 0.9
## Metres from the eye along which the fog grows in: around who looks it would only wash out the
## near blacks. Equal numbers: whole from the eye on.
@export var fog_near := Vector2.ZERO
## Farthest fog (m).
@export var fog_reach := 450.0

@export_group("Canopy")
## Crowns of a tall wood over the air, up to this height (m) above `base_y`; 0 = open sky. Drawn
## trees have few big leaves and, past the shadow map, none at all: this gives back the many small
## gaps, so the sun comes down in shafts and the air between and far under the wood stays in shade.
@export var canopy_height := 0.0
## Part of the sun that finds a gap, and how wide the gaps are (m).
@export var canopy_open := 0.4
@export var canopy_gap := 6.0
## Part of `sun_gain` that lights the air over the crowns: a gain chosen to make shafts in the wood
## strong would paint the open sky with the colour of the sun.
@export var canopy_above := 1.0
## From the first to the second distance from the eye (m) the wood closes: no more sun comes in, so
## the air far between the trunks keeps the colour of the shade. Zero = it never closes.
@export var canopy_closes := Vector2.ZERO

@export_group("Clouds")
@export var clouds_on := true
@export var cloud_height := 300.0
## Metres for one repeat of the noise of the sky.
@export var cloud_tile := 1400.0
@export var cloud_coverage := 0.4
@export var cloud_depth := 1.2
## Radius of the soft edge for each metre from the cloud.
@export var cloud_penumbra := 0.015
@export var cloud_window := 4096.0
## `cloud_place` of the painted sky.
@export var cloud_place := Vector2(0.31, 0.12)
## Part of the light of a lit surface that is direct sun: what a cloud can take away. 0 leaves the
## ground alone (CloudShadows of the game still on).
@export var cloud_on_ground := 0.0

@export_group("Weather")
## Metres per second along x and z; it carries the eddies, the lumps of the fog and the clouds.
@export var wind := Vector2(1.4, 0.6)
## Seconds since the start. Given by the caller: the same time gives the same picture.
@export var time := 0.0
## Tint of the brownest puffs (landing dust); the others are mixed between white and this.
@export var dust_tint := Vector3(0.86, 0.74, 0.58)


## Copies the values whose names are known; a wrong name is an error. Colours become Vector3.
func take(values: Dictionary) -> void:
	for key: StringName in values:
		var value: Variant = values[key]
		if value is Color:
			value = Vector3(value.r, value.g, value.b)
		if not key in self or typeof(get(key)) not in [typeof(value), TYPE_FLOAT]:
			push_error("LivingAirSettings: no number called %s of this kind" % key)
			continue
		set(key, value)


## Reads what `AirSettings.read` of `terra/` returns: sun, colours, density, wind and hour.
func take_land(state: Dictionary) -> void:
	low_sigma = state["sigma"]
	low_height = state["height"]
	base_y = state["floor_y"]
	high_sigma = state["far_sigma"]
	lobes = Vector3(state["forward_g"], state["back_g"], state["back_share"])
	var sun: Color = state["sun_light"]
	sun_irradiance = Vector3(sun.r, sun.g, sun.b) * PI
	var sky: Color = state["sky_light"]
	shade_ambient = Vector3(sky.r, sky.g, sky.b)
	# Air in the sun is also lit by the ground around it: warmer and a little stronger.
	var warm := Vector3(sun.r, sun.g, sun.b)
	lit_ambient = (
		shade_ambient * 0.5 + warm * (0.6 * _luma(shade_ambient) / maxf(_luma(warm), 1e-4))
	)
	fog_sky = shade_ambient * 1.6
	wind = state["wind"]


static func _luma(c: Vector3) -> float:
	return c.dot(Vector3(0.2126, 0.7152, 0.0722))
