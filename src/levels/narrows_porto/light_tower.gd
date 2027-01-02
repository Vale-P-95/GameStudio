## The tower of the light: a finished corner with a fire that never goes out. By day it is a flame
## to steer by, after sunset it lights the platform, the crane and the edge of the quay. Its smoke
## climbs to the hole in the top of the roof and leaves from under the hood that covers it.
## Built by tools/blender/narrows_porto/torre.py.
class_name LightTower
extends FinishedCorner

## Where the coals are, and how big the flames get (m).
@export var fire_at := Vector3(-4.5, 14.98, -4.0)
@export var fire_size := Vector3(0.95, 1.2, 0.95)
## Strength of its light at one metre after dark, and how far it reaches (m).
@export var fire_energy := 9.0
@export var fire_range := 26.0
## The share of it left by day: in full sun a fire hardly warms the stone around it.
@export_range(0.0, 1.0) var fire_by_day := 0.12
## How far the eye is open outdoors, by day and by night (`RoomFire.eye`).
@export var eye_by_day := 0.16
@export var eye_by_night := 1.5
## The middle of the hole in the roof, and the radius of the hood above it (m): `FORO` and
## `CAPPELLO` in torre.py.
@export var vent_at := Vector3(-5.0, 21.7, -4.0)
@export var hood_radius := 1.02

var fire: RoomFire


func _ready() -> void:
	super()
	fire = RoomFire.new()
	fire.name = "Fire"
	fire.position = fire_at
	fire.size = fire_size
	fire.light_energy = fire_energy
	fire.light_range = fire_range
	fire.heart_height = 0.42
	fire.casts_shadows = false
	add_child(fire)
	add_child(_smoke_inside())
	add_child(_smoke_outside())
	set_process(sun != null)


func _process(delta: float) -> void:
	super(delta)
	var night := dusk(DayNightCycle.sun_height(sun))
	fire.share = lerpf(fire_by_day, 1.0, night)
	fire.eye = lerpf(eye_by_day, eye_by_night, night)


## A veil that thickens over the tips of the flames, narrows into the hole and goes through it.
func _smoke_inside() -> SmokeColumn:
	var foot := fire_at + Vector3.UP * fire_size.y * 0.55
	var smoke := SmokeColumn.over_fire(vent_at.y + 0.55 - foot.y)
	smoke.name = "SmokeInside"
	smoke.position = foot
	smoke.density = 2.1
	smoke.climb = 2.7
	# No wider than the hole when it gets there.
	smoke.throat = 0.7
	smoke.narrows = Vector2(0.35, (vent_at.y - foot.y) / smoke.extent.y)
	smoke.appears = Vector2(0.02, 0.34)
	smoke.vanishes = Vector2(0.9, 1.0)
	# The roof and the parapet keep most of the wind and of the sky out.
	smoke.wind_carry = 0.05
	smoke.curl = 0.06
	smoke.open_sky = 0.8
	# A little blue, for the warm light of the fire to turn it grey.
	smoke.smoke_color = Color("#8FB0DC")
	smoke.seen_from = 60.0
	return smoke


## What comes out all around under the hood, joins again over it, leans with the wind and is lost.
func _smoke_outside() -> SmokeColumn:
	var smoke := SmokeColumn.from_hood(hood_radius)
	smoke.name = "SmokeOutside"
	smoke.position = vent_at + Vector3.UP * 0.22
	smoke.density = 5.5
	smoke.smoke_color = Color("#757B82")
	smoke.climb = 1.7
	smoke.appears = Vector2(0.0, 0.05)
	smoke.vanishes = Vector2(0.3, 1.0)
	smoke.wind_carry = 0.8
	smoke.curl = 0.5
	smoke.seen_from = 400.0
	return smoke
