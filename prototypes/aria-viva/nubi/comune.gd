## PROTOTYPE - NOT FOR PRODUCTION
## Parameters shared by the picture test and the numeric test.
extends RefCounted

const NubiMap := preload("res://nubi/nubi_map.gd")

const LAYER_HEIGHT := 300.0
## Metres per repeat of the sky noise: the wind then runs at 0.0063 * 1400 = 8.8 m/s
## (the game's CloudShadows run at 6 m/s).
const TILE := 1400.0
const COVERAGE := 0.45
const CLOUD_TAU := 1.2
const PENUMBRA := 0.015
const WINDOW_SIDE := 4096.0
const WIND := Vector2(0.94, 0.33)
const SECONDS := 40.0

## Two hours of the Stillmere day cycle (colours as in its light presets).
const HOURS := {
	"basso":
	{
		"elevation": 14.0,
		"sun": Color("#FFC488"),
		"energy": 1.4,
		"top": Color("#5f86b4"),
		"horizon": Color("#F9D3A4"),
		"ambient": Color("#918FB4"),
	},
	"alto":
	{
		"elevation": 52.0,
		"sun": Color("#FFE9C4"),
		"energy": 1.7,
		"top": Color("#4A8CC6"),
		"horizon": Color("#E5E0C8"),
		"ambient": Color("#8d9fc4"),
	},
}

## Haze: low dense layer in the valley and high thin one. Extinction bluer in the high one.
const HAZE := {
	"far_low": Vector4(-4.0, 11.0, 0.0030, 0.0),
	"far_high": Vector4(0.0, 220.0, 0.0030, 0.0),
	"far_low_ext": Vector3(0.93, 1.0, 1.1),
	"far_high_ext": Vector3(0.74, 1.0, 1.5),
	"far_low_albedo": Vector3(0.96, 0.97, 0.98),
	"far_high_albedo": Vector3(0.88, 0.94, 1.0),
	"far_clear": Vector2(100.0, 560.0),
}


## Unit vector toward the sun, heading in degrees as in AriaValle.
static func to_sun(elevation: float, heading: float) -> Vector3:
	var up := deg_to_rad(elevation)
	var turn := deg_to_rad(heading)
	return Vector3(cos(up) * sin(turn), sin(up), cos(up) * cos(turn))


## The five vectors of nubi.glslinc for an eye at `eye`.
static func cloud_params(
	sun: Vector3, eye: Vector3, coverage := COVERAGE, penumbra := PENUMBRA
) -> Array[Vector4]:
	var centre := Vector2(eye.x, eye.z)
	centre += Vector2(sun.x, sun.z) * (LAYER_HEIGHT - eye.y) / maxf(sun.y, 0.1)
	var texel := WINDOW_SIDE / NubiMap.SIZE
	var origin := ((centre - Vector2.ONE * WINDOW_SIDE * 0.5) / texel).floor() * texel
	var wind := WIND.normalized()
	var out: Array[Vector4] = [
		Vector4(sun.x, sun.y, sun.z, 0.0),
		Vector4(LAYER_HEIGHT, TILE, coverage, CLOUD_TAU),
		Vector4(wind.x, wind.y, SECONDS, penumbra),
		Vector4(origin.x, origin.y, WINDOW_SIDE, NubiMap.SIZE),
		Vector4(0.0, 0.0, 0.31, 0.12),
	]
	return out


static func linear(colour: Color) -> Vector3:
	var c := colour.srgb_to_linear()
	return Vector3(c.r, c.g, c.b)


## Sun and sky light of the air for an hour. A low sun crosses more air before it gets here: in
## the haze it is more golden than on the ground, with the same luminance.
static func air_light(hour: Dictionary) -> Dictionary:
	var sun := linear(hour.sun)
	var low := 1.0 - smoothstep(0.2, 0.7, sin(deg_to_rad(float(hour.elevation))))
	var weights := Vector3(0.2126, 0.7152, 0.0722)
	var gold := Vector3(pow(sun.x, 1.0 + low), pow(sun.y, 1.0 + low), pow(sun.z, 1.0 + low))
	gold *= sun.dot(weights) / gold.dot(weights)
	var sky := linear(hour.top) * 0.55 + linear(hour.ambient) * 0.3
	return {"far_sun": gold * float(hour.energy) * PI * 1.65, "far_sky": sky * 0.56}
