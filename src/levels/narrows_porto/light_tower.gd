## The tower of the light: a finished corner with a fire that never goes out. By day it is a flame
## to steer by, after sunset it lights the platform, the crane and the edge of the quay.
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
	set_process(sun != null)


func _process(delta: float) -> void:
	super(delta)
	var night := dusk(sun.global_basis.z.y)
	fire.share = lerpf(fire_by_day, 1.0, night)
	fire.eye = lerpf(eye_by_day, eye_by_night, night)
