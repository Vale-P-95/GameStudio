## The one that moves the sea of the harbour with the tide. While the hours stand still each light
## has its own water: the great ebb at noon, full water at dusk (data/harbour_tide.json). Until
## Valerio approves it, it stays off in the game and the sea stands where it always stood.
class_name TideKeeper
extends Node

## The tide begins or ceases to move the sea.
signal switched(on: bool)

## Whether the tide moves the sea.
var active := false:
	set(value):
		var turned := value != active
		active = value
		_move()
		if turned:
			switched.emit(active)

var _sea: HarbourSea
## Where the sea stands without a tide (m).
var _still := 0.0
var _light := ""


func set_up(sea: HarbourSea, light: String) -> void:
	_sea = sea
	_still = sea.level
	_light = light
	_move()


## The light is now `preset`.
func follow(preset: String) -> void:
	_light = preset
	_move()


func _move() -> void:
	if _sea != null:
		_sea.level = HarbourTide.level_for(_light) if active else _still
