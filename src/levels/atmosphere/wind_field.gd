## The one wind of a land: it feeds the shader global `wind_field` that moves leaves, reeds,
## their ink outlines, the water waves and the clouds. The direction is fixed per land (a
## moving direction would make waves and clouds jump); strength and gusts breathe slowly.
## Add it as a child of a land scene; with `vegetation` on it also sets the sway on the
## vegetation scattered by LandDressing.
class_name WindField
extends Node

## Degrees on the ground: 0 blows toward +X, 90 toward +Z.
@export var direction_degrees := 20.0
## Mean strength multiplier: 1 is a breeze, 2 a storm.
@export var strength := 1.0
## How much the strength swings around the mean (fraction of it).
@export var breathing := 0.35
## Seconds of one breathing cycle.
@export var breathing_period := 17.0
@export var vegetation := true

## 0 is a calm day, 1 a full storm: the DayNightCycle raises it with the rain.
var storm := 0.0

var _time := 0.0
var _dressed := false
var _leaves: LeafDrift
var _leaves_checked := false


func _ready() -> void:
	_publish(0.0)


func _process(delta: float) -> void:
	_time += delta
	_publish(_time)
	if vegetation and not _dressed:
		var world := get_parent()
		if world != null and world.get("dressing") != null:
			_dressed = true
			WindVegetation.apply(world.get("dressing"))
	if not _leaves_checked:
		_add_leaves()


## Leaves in the air, on the lands whose light presets ask for them.
func _add_leaves() -> void:
	var world := get_parent()
	if world == null or world.get("lighting") == null:
		return
	_leaves_checked = true
	var spec: Dictionary = world.get("lighting").atmosphere.get("leaves", {})
	if spec.is_empty():
		return
	_leaves = LeafDrift.create(spec)
	_leaves.blow(direction(), strength)
	world.add_child(_leaves)


## Unit direction of the wind on the ground plane (x, z).
func direction() -> Vector2:
	return Vector2.from_angle(deg_to_rad(direction_degrees))


## Seconds the wind has been blowing, for `strength_at`.
func time() -> float:
	return _time


## Strength multiplier at a time: mean plus two slow, out-of-step swells.
static func strength_at(time: float, mean: float, swing: float, period: float) -> float:
	var t := TAU * time / maxf(period, 0.001)
	var wobble := 0.65 * sin(t) + 0.35 * sin(t * 2.7 + 1.3)
	return maxf(0.0, mean * (1.0 + swing * wobble))


func _publish(time: float) -> void:
	var d := direction()
	var current := strength_at(time, strength, breathing, breathing_period) * (1.0 + 0.8 * storm)
	var gust := clampf(current - strength * 0.7, 0.0, 1.0)
	RenderingServer.global_shader_parameter_set(&"wind_field", Vector4(d.x, d.y, current, gust))
