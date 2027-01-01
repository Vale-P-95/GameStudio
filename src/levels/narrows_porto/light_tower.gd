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
	var night := dusk(sun.global_basis.z.y)
	fire.share = lerpf(fire_by_day, 1.0, night)
	fire.eye = lerpf(eye_by_day, eye_by_night, night)


## A thin column from the tips of the flames to the hole: no wider than the hole when it gets there.
func _smoke_inside() -> SixWaySmoke:
	var smoke := SixWaySmoke.new()
	smoke.name = "SmokeInside"
	smoke.position = fire_at + Vector3.UP * fire_size.y * 0.55
	var climb := vent_at.y + 0.25 - smoke.position.y
	smoke.speed = Vector2(1.1, 1.3)
	smoke.life = climb / smoke.speed.x
	smoke.puffs = 24
	smoke.size = 0.5
	smoke.growth = 2.4
	smoke.density = 0.2
	smoke.depth = 0.0
	smoke.mouth = 0.18
	smoke.spread = 3.0
	smoke.curl = 0.08
	# The roof and the parapet keep most of the wind out.
	smoke.wind_carry = 0.04
	smoke.fades = Vector2(0.12, 0.75)
	smoke.near_fade = 0.8
	_resin(smoke)
	smoke.seen_from = 60.0
	return smoke


## What comes out all around under the hood, joins again over it and leans with the wind.
func _smoke_outside() -> SixWaySmoke:
	var smoke := SixWaySmoke.new()
	smoke.name = "SmokeOutside"
	smoke.position = vent_at + Vector3.UP * 0.22
	smoke.ring = hood_radius
	smoke.mouth = 0.2
	smoke.depth = 0.0
	smoke.speed = Vector2(0.8, 1.1)
	smoke.spread = 6.0
	smoke.life = 9.0
	smoke.puffs = 60
	smoke.size = 0.85
	smoke.growth = 3.8
	smoke.density = 0.34
	smoke.curl = 0.5
	smoke.fades = Vector2(0.08, 0.25)
	smoke.mouth_glow = Color.BLACK
	_resin(smoke)
	smoke.seen_from = 400.0
	return smoke


## Pine and pitch burn dirty: grey-brown smoke, already open and torn when it leaves the flames.
func _resin(smoke: SixWaySmoke) -> void:
	smoke.lit = Color("#8A7F72")
	smoke.cool = Color("#7F8289")
	smoke.moments = Vector2(0.35, 1.0)
