## PROTOTYPE - NOT FOR PRODUCTION
## Every number of the heavy air that a designer may touch, with its unit.
## Usage: `var set_up := HeavyAirSettings.new(); set_up.cooling = 0.004; air.settings = set_up`.
class_name HeavyAirSettings
extends Resource

## Pull on the layer (m/s2): 9.8 x how much colder it is / 290. 3 degrees give 0.10.
@export var gravity := 0.10
## Rubbing on the ground, and of the wind on the top. Bushes and trees add their own to the first.
@export var drag := 0.02
@export var wind_drag := 0.004
## Slows everything a little (1/s): without it a hollow full of fog rocks for twenty minutes.
@export var damping := 0.006
## Cold air made by the ground at night (m/s) and thickness at which it stops (m).
@export var cooling := 0.006
@export var cool_depth := 7.0
## Share of the layer that mixes away each second, at night, by day and for each m/s of wind.
@export var loss_night := 0.0015
@export var loss_day := 0.012
@export var wind_loss := 0.0004
## Water in the air (g/m3): in a film, more for each metre of depth, at most.
@export var water_thin := 0.05
@export var water_deep := 0.045
@export var water_most := 0.4
## How soon the water appears (1/s) and what the sun takes (g/m2/s).
@export var condense := 0.02
@export var evaporate := 0.02
## How unevenly the ground warms (0 = as one, 1 = some places not at all) and the length after which
## the pattern repeats (m): four warm places in it.
@export var patchy := 0.7
@export var patch_size := 150.0
## Light stopped by one gram of water per square metre (m2/g).
@export var extinction := 0.17
## How slowly the map for the drawing follows the layer (s).
@export var smoothing := 1.0
## How long the opening behind a body lasts (s).
@export var wake_time := 5.0


## The numbers in the order of `Settings` in heavy_flow.glslinc.
func to_floats() -> PackedFloat32Array:
	return PackedFloat32Array(
		[
			gravity,
			drag,
			wind_drag,
			damping,
			cooling,
			cool_depth,
			loss_night,
			loss_day,
			water_thin,
			water_deep,
			water_most,
			condense,
			evaporate,
			extinction,
			wind_loss,
			smoothing,
		]
	)


## The numbers that follow the two windows in `Settings`.
func to_more_floats() -> PackedFloat32Array:
	return PackedFloat32Array([patchy, patch_size, 0.0, 0.0])
